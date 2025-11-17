# 🤖 AI Content Repurposing Agent

An intelligent AI agent that extracts content from multiple sources (blogs, PDFs, YouTube videos, or plain text) and automatically repurposes it into multiple formats: summaries, LinkedIn posts, Twitter threads, and YouTube scripts. All outputs are automatically saved to structured XML files for easy integration and archival.

## 🎯 Project Goal

Build an AI Agent that can:
- 🔍 **Scan/extract content** from various sources (blogs, PDFs, YouTube transcripts)
- 🧠 **Understand the main idea** of the content
- ✍️ **Repurpose content** into new formats (LinkedIn posts, tweets, YouTube scripts, summaries)

## ✅ Goal Achievement Status

| Requirement | Status | Details |
|------------|--------|---------|
| AI Agent Code | ✅ Complete | Python script using LangChain + Groq |
| Content Extraction | ✅ Complete | Supports blogs, PDFs, YouTube, plain text |
| Content Repurposing | ✅ Complete | Generates 4 formats: Summary, LinkedIn, Twitter, YouTube |
| XML Export | ✅ Complete | Automatically saves structured XML files with metadata |
| Documentation | ✅ Complete | This README + inline code comments |
| Demo Video | 📹 Ready | Code is tested and ready for demo |

## 🛠️ Tools & Libraries Used

### Core Technologies
- **Python 3.x** - Programming language
- **LangChain** - AI framework for building LLM applications
- **Groq API** - Fast LLM inference (using Llama 3.3 70B model)
- **python-dotenv** - Environment variable management

### Content Extraction Libraries
- **requests** - HTTP library for fetching web content
- **BeautifulSoup4** - HTML parsing for blog extraction
- **PyPDF2** - PDF text extraction
- **youtube-transcript-api** - YouTube transcript fetching

## 📋 Step-by-Step Workflow

### 1. **Content Extraction Phase**
```
Input Source → Extract Text → Process & Clean
```

The agent supports 4 source types:
- **Blog URLs**: Fetches HTML, extracts paragraphs using BeautifulSoup
- **PDF Files**: Reads PDF pages and extracts text using PyPDF2
- **YouTube Videos**: Fetches transcripts using youtube-transcript-api
- **Plain Text**: Direct text input or .txt file reading

### 2. **Content Processing Phase**
```
Extracted Text → LangChain Pipeline → Groq LLM → Structured Output
```

The agent:
1. Loads content (max 15,000 characters for efficiency)
2. Builds a LangChain chain with ChatGroq (Llama 3.3 70B)
3. Uses a structured prompt template to guide repurposing
4. Processes content through the LLM

### 3. **Content Repurposing Phase**
```
LLM Output → Format Parsing → 4 Content Formats
```

Generates:
- **Summary**: 150-200 words with 3-7 bullet insights
- **LinkedIn Post**: Hook + 3-5 paragraphs + CTA question
- **Tweet Thread**: 5-8 tweets, numbered format, <240 chars each
- **YouTube Script**: 60-90 second script with timing markers

### 4. **XML Export Phase**
```
Parsed Output → XML Structure → File Save
```

The agent automatically:
- Parses the LLM output into structured sections
- Creates an XML file with metadata (timestamp, source type, source input)
- Saves all content formats in a well-structured XML format
- Generates timestamped filenames (or uses custom filename if specified)

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Groq API key ([Get one here](https://console.groq.com/))

### Step 1: Clone/Download the Project
```bash
cd Agent
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key_here
```

**Important**: No spaces around the `=` sign!

### Step 4: Verify Installation
```bash
python agent.py --source-type text --input "Hello, this is a test"
```

## 📖 Usage Examples

### Example 1: Process a YouTube Video (Auto-save to XML)
```bash
python agent.py --source-type youtube --input "https://www.youtube.com/watch?v=2DD-ynCIZ4w"
```
Creates: `content_repurposed_YYYYMMDD_HHMMSS.xml`

### Example 2: Process with Custom XML Filename
```bash
python agent.py --source-type youtube --input "URL" --output my_content.xml
```

### Example 3: Process a Blog Article
```bash
python agent.py --source-type blog --input "https://example.com/article"
```

### Example 4: Process a PDF File
```bash
python agent.py --source-type pdf --input "path/to/document.pdf"
```

### Example 5: Process Plain Text
```bash
python agent.py --source-type text --input "Your text content here"
```

Or with a text file:
```bash
python agent.py --source-type text --input "transcript.txt"
```

### Example 6: Console Output Only (No XML)
```bash
python agent.py --source-type youtube --input "URL" --no-xml
```

## XML Output Format

The agent automatically saves all outputs to structured XML files. Each XML file contains:

- **Metadata Section**:
  - `GeneratedAt`: ISO timestamp of generation
  - `SourceType`: Type of source (blog, pdf, youtube, text)
  - `SourceInput`: Original input (URL, file path, or text)

- **Content Sections**:
  - `Summary`: Parsed summary content
  - `LinkedInPost`: Parsed LinkedIn post
  - `TweetThread`: Parsed tweet thread
  - `YouTubeScript`: Parsed YouTube script

**Example XML Structure**:
```xml
<?xml version='1.0' encoding='utf-8'?>
<ContentRepurposing timestamp="..." source_type="youtube" source_input="...">
  <Metadata>
    <GeneratedAt>2025-11-17T00:11:07</GeneratedAt>
    <SourceType>youtube</SourceType>
    <SourceInput>https://www.youtube.com/watch?v=...</SourceInput>
  </Metadata>
  <Content>
    <Summary>...</Summary>
    <LinkedInPost>...</LinkedInPost>
    <TweetThread>...</TweetThread>
    <YouTubeScript>...</YouTubeScript>
  </Content>
</ContentRepurposing>
```

## 🏗️ Architecture & Code Structure

### Main Components

1. **Content Extractors** (`extract_from_*` functions)
   - `extract_from_blog()` - Web scraping with BeautifulSoup
   - `extract_from_pdf()` - PDF text extraction
   - `extract_from_youtube()` - YouTube transcript API
   - `load_text_input()` - Plain text/file reading

2. **AI Pipeline** (`build_chain()`)
   - Initializes ChatGroq LLM (Llama 3.3 70B)
   - Creates prompt template with structured instructions
   - Returns LangChain chain for processing

3. **Content Router** (`load_content()`)
   - Routes input to appropriate extractor based on source type
   - Handles errors and validation

4. **Output Parser** (`parse_output()`)
   - Parses LLM output into structured sections using regex
   - Extracts Summary, LinkedIn Post, Tweet Thread, and YouTube Script

5. **XML Exporter** (`save_to_xml()`)
   - Creates structured XML with metadata and content sections
   - Handles timestamped filenames and custom output paths

6. **Main Program** (`main()`)
   - Command-line argument parsing
   - Orchestrates extraction → processing → parsing → XML export
   - Supports `--output` for custom filenames and `--no-xml` flag

### Key Design Decisions

- **Max Characters (15,000)**: Limits input size for cost efficiency and faster processing
- **Error Handling**: Comprehensive try-catch blocks with user-friendly error messages
- **Retry Logic**: YouTube transcript fetching includes retry mechanism
- **Environment Variables**: Secure API key management via `.env` file
- **XML Export**: Automatic structured output saving with metadata for easy integration
- **Flexible Output**: Supports custom filenames or auto-generated timestamped files

## 🎬 Demo Video Script

### Suggested Demo Flow (1-2 minutes)

1. **Introduction (10s)**
   - "This is my AI Content Repurposing Agent built with Python and LangChain"

2. **Show Input (20s)**
   - Run: `python agent.py --source-type youtube --input "https://www.youtube.com/watch?v=VIDEO_ID"`
   - Show the command and explain the source type

3. **Show Processing (30s)**
   - Show the agent fetching transcript
   - Explain: "It extracts the content, processes it with Groq AI, and generates multiple formats"

4. **Show Output (40s)**
   - Display the generated:
     - Summary with bullet points
     - LinkedIn post
     - Tweet thread
     - YouTube script
   - Highlight how one video became 4 different content pieces
   - Show the generated XML file with structured format

5. **Conclusion (10s)**
   - "This demonstrates how AI can automate content repurposing across platforms"

## 🐛 Challenges Faced & Solutions

### Challenge 1: YouTube API Version Compatibility
**Problem**: The `youtube-transcript-api` library changed its API in version 1.2.3, breaking the original code.

**Solution**: 
- Updated to use the new `list()` → `find_transcript()` → `fetch()` pattern
- Added fallback logic for different transcript types (manually created vs. generated)
- Implemented robust error handling for missing transcripts

### Challenge 2: Groq Model Deprecation
**Problem**: Initial model `llama-3.1-70b-versatile` was decommissioned.

**Solution**: 
- Updated to `llama-3.3-70b-versatile` (latest stable version)
- Added model validation in the code

### Challenge 3: Environment Variable Management
**Problem**: Hardcoding API keys is insecure and not portable.

**Solution**: 
- Implemented `.env` file support with `python-dotenv`
- Added validation to ensure API key is loaded before processing
- Created `.env.example` template

### Challenge 4: Output Formatting and Storage
**Problem**: Need structured way to save and organize generated content.

**Solution**: 
- Implemented XML export with structured format
- Added metadata tracking (timestamp, source type, source input)
- Created parsing function to extract sections from LLM output
- Added flexible output options (auto-generated or custom filenames)

## 🚀 Future Improvements

1. **Multi-format Output**: Add JSON, Markdown, CSV export options (XML already implemented)
2. **Batch Processing**: Process multiple sources at once
3. **Custom Templates**: Allow users to define custom output formats
4. **Web Interface**: Build a simple Flask/FastAPI web UI
5. **Content Quality Scoring**: Add metrics to evaluate repurposed content
6. **Multi-language Support**: Support content in multiple languages
7. **Image Extraction**: Extract and repurpose images from sources
8. **Scheduled Processing**: Add cron job support for automated repurposing
9. **Google Sheets Integration**: Direct upload to Google Sheets (optional)
10. **Database Storage**: Store outputs in database for search and retrieval

## 📊 Performance Metrics

- **Processing Speed**: ~5-15 seconds per video/article (depending on content length)
- **Cost Efficiency**: Groq API is free tier friendly with fast inference
- **Accuracy**: High-quality repurposing with structured output format
- **Supported Content Length**: Up to 15,000 characters per source

## 🔒 Security & Best Practices

- ✅ API keys stored in `.env` (not committed to git)
- ✅ Input validation for URLs and file paths
- ✅ Error handling prevents crashes
- ✅ Timeout limits for web requests
- ✅ Character limits prevent excessive API costs

## 📝 License

This project is open source and available for educational purposes.

## 👤 Author

Built as part of an AI automation and content intelligence project.

---

## 🎯 Project Deliverables Checklist

- [x] ✅ AI Agent Code (Python script)
- [x] ✅ Content Extraction (Blogs, PDFs, YouTube, Text)
- [x] ✅ Content Repurposing (4 formats)
- [x] ✅ XML Export (Structured output with metadata)
- [x] ✅ Documentation (This README)
- [ ] 📹 Demo Video (Ready to record - code is tested)
- [x] ✅ Tools & Libraries Documentation
- [x] ✅ Step-by-Step Workflow
- [x] ✅ Challenges & Solutions
- [x] ✅ Future Improvements

**Status**: 🎉 **Goal Achieved!** The AI agent is fully functional and ready for demo video recording.

