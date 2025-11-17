import os
import requests
import argparse
import time
import xml.etree.ElementTree as ET
import re
from datetime import datetime

from bs4 import BeautifulSoup
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)
from PyPDF2 import PdfReader
from dotenv import load_dotenv
load_dotenv()

# Validate API key is loaded
if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate


# ---------------------------------------------------------------------
# 1. BLOG EXTRACTION
# ---------------------------------------------------------------------
def extract_from_blog(url: str, max_chars: int = 15000) -> str:
    """Fetch and extract text from a blog URL."""
    print(f"[INFO] Fetching blog content from {url} ...")

    if not url.startswith(("http://", "https://")):
        raise ValueError(f"Invalid URL: {url}")

    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
    except Exception as e:
        raise RuntimeError(
            f"Failed to fetch URL. Check if it's a valid blog link.\nError: {e}"
        ) from e

    soup = BeautifulSoup(resp.text, "html.parser")
    paragraphs = [p.get_text(strip=True) for p in soup.find_all("p")]
    text = "\n\n".join([p for p in paragraphs if p])

    return text[:max_chars]


# ---------------------------------------------------------------------
# 2. PDF EXTRACTION
# ---------------------------------------------------------------------
def extract_from_pdf(path: str, max_chars: int = 15000) -> str:
    print(f"[INFO] Reading PDF: {path}")

    if not os.path.exists(path):
        raise FileNotFoundError(f"PDF not found: {path}")

    reader = PdfReader(path)
    pages_text = []

    for page in reader.pages:
        pages_text.append(page.extract_text() or "")

    return "\n\n".join(pages_text)[:max_chars]


# ---------------------------------------------------------------------
# 3. YOUTUBE TRANSCRIPT EXTRACTION (SAFE VERSION)
# ---------------------------------------------------------------------
def extract_video_id(url: str) -> str:
    """Extract YouTube video id even if playlist is present."""
    if "youtu.be/" in url:
        return url.split("/")[-1]

    if "watch?v=" in url:
        return url.split("v=")[1].split("&")[0]

    return ""


def extract_from_youtube(url: str, max_chars: int = 15000) -> str:
    video_id = extract_video_id(url)
    if not video_id:
        raise ValueError(f"Could not extract video ID from:\n{url}")

    print(f"[INFO] Fetching YouTube transcript for video id = {video_id} ...")

    retry_count = 0
    max_retries = 2
    transcript = None
    
    while retry_count <= max_retries:
        try:
            # Use the list() method which is more reliable across versions
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)
            
            # Try to find English transcript (manually created first, then generated)
            try:
                transcript = transcript_list.find_manually_created_transcript(['en']).fetch()
            except:
                try:
                    transcript = transcript_list.find_generated_transcript(['en']).fetch()
                except:
                    # Fallback: find any available transcript
                    transcript = transcript_list.find_transcript(['en']).fetch()
            break
            
        except NoTranscriptFound:
            try:
                # Fallback: try any available language
                api = YouTubeTranscriptApi()
                transcript_list = api.list(video_id)
                # Try to find any transcript (manually created or generated)
                try:
                    transcript = transcript_list.find_manually_created_transcript(['en']).fetch()
                except:
                    transcript = transcript_list.find_generated_transcript(['en']).fetch()
                break
            except Exception:
                raise RuntimeError(
                    "No transcript found for this video.\n"
                    "Use --source-type text and provide your transcript manually."
                )
        except TranscriptsDisabled:
            raise RuntimeError(
                "Transcripts are disabled for this video.\n"
                "Use --source-type text instead."
            )
        except VideoUnavailable:
            raise RuntimeError("Video unavailable or deleted.")
        except Exception as e:
            if isinstance(e, ET.ParseError):
                raise RuntimeError(
                    "YouTube returned an empty/invalid transcript response.\n"
                    "This usually means the video has no captions.\n\n"
                )
            retry_count += 1
            if retry_count <= max_retries:
                print(f"[INFO] Retry {retry_count}/{max_retries}...")
                time.sleep(2)
            else:
                raise RuntimeError(f"Unexpected YouTube error: {e}")

    if transcript is None:
        raise RuntimeError("Failed to retrieve transcript.")
    
    # Handle different transcript formats
    # New API: FetchedTranscript object (iterable with snippet.text)
    # Old API: List of dicts with 'text' key
    try:
        if hasattr(transcript, '__iter__') and not isinstance(transcript, str):
            # Check if it's the new API format (FetchedTranscript with snippets)
            first_item = next(iter(transcript))
            if hasattr(first_item, 'text'):
                # New API format
                text = " ".join(snippet.text for snippet in transcript)
            elif isinstance(first_item, dict) and 'text' in first_item:
                # Old API format (list of dicts)
                text = " ".join(chunk['text'] for chunk in transcript)
            else:
                text = " ".join(str(item) for item in transcript)
        else:
            text = str(transcript)
    except StopIteration:
        raise RuntimeError("Transcript is empty.")
    
    return text[:max_chars]



# ---------------------------------------------------------------------
# 4. LOAD TEXT OR FILE FOR --source-type text
# ---------------------------------------------------------------------
def load_text_input(source_input: str) -> str:
    """Load plain text or .txt file."""
    if os.path.exists(source_input):
        with open(source_input, "r", encoding="utf-8") as f:
            return f.read()
    return source_input


# ---------------------------------------------------------------------
# 5. LLM PIPELINE WITH GROQ + LANGCHAIN
# ---------------------------------------------------------------------
def build_chain():
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.4,
        max_tokens=None,
    )

    template = """
You are an AI content repurposing agent.

Content:
--------------------
{content}
--------------------

Your tasks:

1. Write a clear 150–200 word summary with 3–7 bullet insights.
2. Create a LinkedIn post:
   - strong hook
   - 3–5 short paragraphs
   - CTA question at the end
3. Create a Tweet thread:
   - 5–8 tweets
   - numbered (1/6), (2/6)...
   - < 240 characters each
4. Create a short YouTube script (60–90 seconds).

Format EXACTLY like this:

### SUMMARY
...
### LINKEDIN_POST
...
### TWEET_THREAD
...
### YOUTUBE_SCRIPT
...
"""

    prompt = ChatPromptTemplate.from_template(template)
    return prompt | llm


# ---------------------------------------------------------------------
# 6. PARSE OUTPUT INTO SECTIONS
# ---------------------------------------------------------------------
def parse_output(output_text: str) -> dict:
    """Parse the LLM output into structured sections."""
    sections = {
        "summary": "",
        "linkedin_post": "",
        "tweet_thread": "",
        "youtube_script": ""
    }
    
    # Split by section headers
    patterns = {
        "summary": r"###\s*SUMMARY\s*\n(.*?)(?=###|\Z)",
        "linkedin_post": r"###\s*LINKEDIN_POST\s*\n(.*?)(?=###|\Z)",
        "tweet_thread": r"###\s*TWEET_THREAD\s*\n(.*?)(?=###|\Z)",
        "youtube_script": r"###\s*YOUTUBE_SCRIPT\s*\n(.*?)(?=###|\Z)"
    }
    
    for key, pattern in patterns.items():
        match = re.search(pattern, output_text, re.DOTALL | re.IGNORECASE)
        if match:
            sections[key] = match.group(1).strip()
    
    return sections


# ---------------------------------------------------------------------
# 7. SAVE TO XML FILE
# ---------------------------------------------------------------------
def save_to_xml(output_data: dict, source_type: str, source_input: str, output_file: str = None) -> str:
    """Save the parsed output to an XML file."""
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"content_repurposed_{timestamp}.xml"
    
    # Create root element
    root = ET.Element("ContentRepurposing")
    root.set("timestamp", datetime.now().isoformat())
    root.set("source_type", source_type)
    root.set("source_input", source_input)
    
    # Add metadata
    metadata = ET.SubElement(root, "Metadata")
    ET.SubElement(metadata, "GeneratedAt").text = datetime.now().isoformat()
    ET.SubElement(metadata, "SourceType").text = source_type
    ET.SubElement(metadata, "SourceInput").text = source_input
    
    # Add content sections
    content = ET.SubElement(root, "Content")
    
    summary_elem = ET.SubElement(content, "Summary")
    summary_elem.text = output_data.get("summary", "")
    
    linkedin_elem = ET.SubElement(content, "LinkedInPost")
    linkedin_elem.text = output_data.get("linkedin_post", "")
    
    tweet_elem = ET.SubElement(content, "TweetThread")
    tweet_elem.text = output_data.get("tweet_thread", "")
    
    youtube_elem = ET.SubElement(content, "YouTubeScript")
    youtube_elem.text = output_data.get("youtube_script", "")
    
    # Create tree and write to file
    tree = ET.ElementTree(root)
    # ET.indent is available in Python 3.9+, use try/except for compatibility
    try:
        ET.indent(tree, space="  ")
    except AttributeError:
        # Python < 3.9 doesn't have indent, format manually if needed
        pass
    tree.write(output_file, encoding="utf-8", xml_declaration=True)
    
    return output_file


# ---------------------------------------------------------------------
# 8. ROUTE SOURCES
# ---------------------------------------------------------------------
def load_content(source_type: str, source_input: str) -> str:
    if source_type == "blog":
        return extract_from_blog(source_input)
    elif source_type == "pdf":
        return extract_from_pdf(source_input)
    elif source_type == "youtube":
        return extract_from_youtube(source_input)
    elif source_type == "text":
        return load_text_input(source_input)
    else:
        raise ValueError(f"Unknown source type: {source_type}")


# ---------------------------------------------------------------------
# 9. MAIN PROGRAM
# ---------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="AI Content Repurposing Agent")
    parser.add_argument("--source-type", required=True, 
                        choices=["blog", "pdf", "youtube", "text"],
                        help="Source type")
    parser.add_argument("--input", required=True, 
                        help="URL, file path, or text content")
    parser.add_argument("--output", type=str, default=None,
                        help="Output XML file path (optional, defaults to timestamped filename)")
    parser.add_argument("--no-xml", action="store_true",
                        help="Don't save to XML file, only print output")
    
    args = parser.parse_args()
    
    print(f"[INFO] Source type = {args.source_type}")
    
    content = load_content(args.source_type, args.input)
    print(f"[INFO] Loaded {len(content)} characters")
    
    chain = build_chain()
    result = chain.invoke({"content": content})
    
    # Print output to console
    print("\n" + "="*80)
    print("GENERATED CONTENT:")
    print("="*80 + "\n")
    print(result.content)
    
    # Parse and save to XML if not disabled
    if not args.no_xml:
        print("\n[INFO] Parsing output and saving to XML...")
        parsed_output = parse_output(result.content)
        xml_file = save_to_xml(parsed_output, args.source_type, args.input, args.output)
        print(f"[INFO] Output saved to: {xml_file}")


# ---------------------------------------------------------------------
if __name__ == "__main__":
    main()
