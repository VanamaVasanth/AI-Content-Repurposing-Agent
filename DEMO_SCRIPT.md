# 🎥 Demo Video Script

## Quick Demo Guide (1-2 minutes)

### Pre-Demo Setup
1. Open terminal/command prompt
2. Navigate to project directory: `cd Agent`
3. Ensure `.env` file has your Groq API key
4. Have a YouTube URL ready (or blog/PDF)

---

## Demo Script

### **Scene 1: Introduction (10 seconds)**
```
"Hi! I'm going to show you my AI Content Repurposing Agent. 
This agent can take any content - like a YouTube video, blog post, or PDF - 
and automatically turn it into multiple formats: LinkedIn posts, Twitter threads, 
YouTube scripts, and summaries."
```

### **Scene 2: Show the Code (15 seconds)**
```
"Here's the Python script. It uses LangChain and Groq AI to process content. 
The agent supports 4 source types: blogs, PDFs, YouTube videos, and plain text."
```

**Show**: Open `agent.py` briefly, highlight key functions

### **Scene 3: Run the Agent (30 seconds)**
```
"Let me run it with a YouTube video. I'll use this Selenium tutorial video."
```

**Command to run**:
```bash
python agent.py --source-type youtube --input "https://www.youtube.com/watch?v=2DD-ynCIZ4w"
```

**While it runs, explain**:
```
"The agent is now:
1. Extracting the YouTube transcript
2. Processing it with Groq AI (Llama 3.3 model)
3. Generating 4 different content formats"
```

### **Scene 4: Show Output (40 seconds)**
```
"Here's what it generated! From one YouTube video, we now have:

1. A summary with key insights
2. A LinkedIn post with a hook and call-to-action
3. A Twitter thread with 6 tweets
4. A YouTube script ready to use

All automatically generated in seconds!"
```

**Show**: Scroll through the output, highlight each section

### **Scene 5: Conclusion (10 seconds)**
```
"This demonstrates how AI can automate content repurposing, 
saving hours of manual work. The agent understands the content 
and adapts it for different platforms automatically."
```

---

## Alternative Demo: Multiple Sources (Optional)

### Show Blog Processing
```bash
python agent.py --source-type blog --input "https://example.com/article"
```

### Show PDF Processing
```bash
python agent.py --source-type pdf --input "document.pdf"
```

### Show Text Processing
```bash
python agent.py --source-type text --input "Your content here..."
```

---

## Tips for Recording

1. **Screen Recording**: Use OBS, Loom, or QuickTime
2. **Terminal**: Use a clean terminal with readable font
3. **Zoom**: Zoom in on the output to show details
4. **Pace**: Don't rush - let viewers see the output
5. **Highlight**: Use cursor to point at key sections

---

## Expected Output Format

The agent will output something like:

```
### SUMMARY
[150-200 word summary with bullet points]

### LINKEDIN_POST
[Hook + paragraphs + CTA]

### TWEET_THREAD
(1/6) [Tweet 1]
(2/6) [Tweet 2]
...

### YOUTUBE_SCRIPT
[60-90 second script with timing]
```

---

## Troubleshooting

If something goes wrong:
- Check `.env` file has API key
- Verify internet connection (for YouTube/blog)
- Ensure dependencies are installed: `pip install -r requirements.txt`

