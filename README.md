# 🕵️ AWS Q CLI Noir Detective Audio Production

A professional audiobook production pipeline that transforms a technical investigation into a cinematic noir detective story. This project investigates mysterious AWS Q CLI history files and presents the findings as a 7-minute professional audiobook with atmospheric rain, jazz piano, and AI-generated narration.

## 🎬 Final Production

**[aws_noir_detective_narration_matthew_MASTER_timeline.mp3](./aws_noir_detective_narration_matthew_MASTER_timeline.mp3)** - The complete 7-minute noir detective audiobook featuring:

- Ruth's dramatic title narration
- Matthew's smooth storytelling of the investigation
- Real rain sounds from Wikimedia Commons
- Authentic jazz piano from Wikimedia Commons  
- Professional single-timeline audio engineering
- Perfect fade-out at exactly 7:00
- Embedded album art and metadata
- Broadcast-quality 320kbps MP3

**Total production cost: ~$0.13** (AWS Polly voice synthesis only)

## 🎙️ Audio Production Pipeline

### Phase 1: Content Generation
```bash
# Generate Matthew's main narration (6+ minutes)
./generate_aws_noir_narration.py

# Generate Ruth's title narration (~5 seconds)
./generate_ruth_title_narration.py
```

### Phase 2: Audio Asset Download
```bash
# Download high-quality audio from Wikimedia Commons
./download_wikimedia_audio.py
```

### Phase 3: Master Timeline Production
```bash
# Create the final professional composition
./create_master_timeline_noir.py
```

## 📁 Project Structure

### 🎵 Audio Assets
- `aws_noir_detective_narration_matthew.mp3` - Matthew's complete story narration (2.3MB)
- `ruth_title_narration.mp3` - Ruth's title narration, 5.23 seconds (31KB)
- `light_rainfall.ogg` - High-quality rain from Wikimedia Commons (631KB)
- `jazz_piano_ii_v_i.ogg` - Jazz piano II-V-I progression (307KB)
- `The_digital_detective_an_agentic_mystery.png` - Album art (2.6MB)

### 🛠️ Production Scripts
- `generate_aws_noir_narration.py` - AWS Polly narration generator for main story
- `generate_ruth_title_narration.py` - AWS Polly generator for title narration
- `download_wikimedia_audio.py` - Wikimedia Commons API audio downloader
- `create_master_timeline_noir.py` - **Master production script** with single-timeline mixing

### 📝 Source Content
- `noir_narration_bare.txt` - Clean narration text (source for Matthew's voice)
- `mysterious_history_files_blog.md` - Detective-style blog post about the investigation

### 📊 Investigation Documentation
- `findings_summary.md` - Summary of AWS Q CLI investigation findings
- `investigation_log.md` - Detailed investigation log
- `research_notes.md` - Technical research notes
- `transcript` - Original conversation transcript (1.7MB)
- `extracted_conversation.json` - Parsed conversation data (478KB)

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- FFmpeg installed and in PATH
- AWS credentials configured for Polly access
- Virtual environment recommended

### Setup
```bash
# Clone and enter directory
cd q_cli_investigation

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies (if requirements.txt exists)
pip install boto3 requests

# Verify FFmpeg is available
ffmpeg -version
```

### Full Production Pipeline
```bash
# 1. Generate Matthew's main narration
./generate_aws_noir_narration.py

# 2. Generate Ruth's title narration  
./generate_ruth_title_narration.py

# 3. Download Wikimedia Commons audio assets
./download_wikimedia_audio.py

# 4. Create the final master timeline production
./create_master_timeline_noir.py
```

### Quick Test (if assets already exist)
```bash
# Just run the master timeline script
./create_master_timeline_noir.py
```

## 🎭 Audio Timeline Structure

```
📊 Timeline (7:00 total):
• 0:00-0:03: Rain fade-in (0→50%)
• 0:02-0:12: Piano introduction with fade-in/out
• 0:05-0:10: Ruth's dramatic title over piano
• 0:12-0:17: 5-second gap (rain only at 25%)
• 0:17-6:53: Matthew's complete investigation narration
• 6:53-6:58: 5-second buffer after narration
• 6:57-7:00: 3-second smooth fade to zero
• 7:00: File ends (no extra silence)
```

## 🔧 Technical Features

### Single Master Timeline Approach
- All audio elements positioned on one timeline using `adelay`
- Volume automation with smooth curves
- Professional crossfades, no hard cuts
- Complete timing control and reliability

### Audio Processing
- **Rain**: Continuous track with volume automation (50% intro → 25% narration → fade out)
- **Piano**: Fades in during intro, stays steady during Ruth, fades out after
- **Ruth**: Positioned at 5 seconds with dramatic volume (1.4x)
- **Matthew**: Positioned at 17.2 seconds with 5-second buffer padding

### Professional Output
- 320kbps MP3 with loudness normalization
- Embedded album art and metadata
- Broadcast-quality audio engineering

## 🎨 Customization

### Modify Narration
1. Edit `noir_narration_bare.txt`
2. Run `./generate_aws_noir_narration.py`
3. Run `./create_master_timeline_noir.py`

### Change Voices
Edit the voice selection in the generation scripts:
- `generate_aws_noir_narration.py` - Change Matthew to another voice
- `generate_ruth_title_narration.py` - Change Ruth to another voice

### Adjust Timeline
Modify timing values in `create_master_timeline_noir.py`:
- `ruth_start` - When Ruth begins speaking
- `gap_duration` - Gap between Ruth and Matthew
- `matthew_buffer` - Silence after Matthew ends
- `fade_out_duration` - Length of final fade

### Replace Audio Assets
1. Replace files in the project directory
2. Update `downloaded_audio_info.json` if needed
3. Run `./create_master_timeline_noir.py`

## 📋 Dependencies

### Required Tools
- **FFmpeg** - Audio processing and mixing
- **Python 3.8+** - Script execution
- **AWS CLI configured** - For Polly access

### Python Packages
- `boto3` - AWS Polly integration
- `requests` - Wikimedia Commons API
- Standard library: `os`, `sys`, `subprocess`, `tempfile`, `json`

### AWS Services
- **AWS Polly** - Neural text-to-speech synthesis
- **S3** - Temporary storage for long narrations (auto-cleanup)

## 💰 Cost Breakdown

- **Matthew's narration**: ~$0.11 (7,148 characters)
- **Ruth's title**: ~$0.001 (68 characters)
- **Wikimedia Commons audio**: Free (Creative Commons licensed)
- **Total**: ~$0.13 per production

## 🎵 Audio Attribution

- **Rain sounds**: "Sound of light rainfall" from Wikimedia Commons (CC license)
- **Jazz piano**: "Jazz piano over II-V-I on C" from Wikimedia Commons (CC license)
- **Voices**: AWS Polly neural voices (Ruth & Matthew)
- **Album art**: Custom detective-themed artwork

## 🔍 Investigation Background

This project originated from investigating mysterious JSON files found in `~/.aws/amazonq/history/`. The investigation revealed:

- Files are LokiJS databases used by Amazon Q Developer VS Code extension
- They contain conversation history with `clientType: "vscode"`
- Amazon Q CLI uses separate SQLite storage
- The files represent secondary/compatibility storage

The technical investigation was transformed into an engaging noir detective story, demonstrating how dry technical content can become compelling narrative audio.

## 🛠️ Troubleshooting

### Common Issues

**FFmpeg not found**
```bash
# Install FFmpeg
# macOS: brew install ffmpeg
# Ubuntu: sudo apt install ffmpeg
# Windows: Download from https://ffmpeg.org/
```

**AWS credentials not configured**
```bash
aws configure
# Or set environment variables:
# AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_DEFAULT_REGION
```

**Audio files missing**
```bash
# Re-download Wikimedia Commons assets
./download_wikimedia_audio.py
```

**Narration files missing**
```bash
# Regenerate narration files
./generate_aws_noir_narration.py
./generate_ruth_title_narration.py
```

### Audio Quality Issues

- Ensure FFmpeg supports your audio formats
- Check that source files aren't corrupted
- Verify sufficient disk space for processing
- Use high-quality source audio (192kbps+)

## 🚀 Future Enhancements

- **Multi-language support** - Generate narrations in different languages
- **Voice cloning** - Use custom voice models
- **Interactive timeline** - Web interface for timeline editing
- **Batch processing** - Process multiple stories simultaneously
- **Advanced effects** - Reverb, EQ, compression
- **Video generation** - Add visualizations to create video content

## 📄 License

This project demonstrates audio production techniques and AWS service integration. The investigation content is based on publicly available AWS Q CLI source code analysis.

- **Code**: Available for educational and demonstration purposes
- **Audio assets**: Wikimedia Commons (Creative Commons licenses)
- **Generated content**: AWS Polly synthesis

---

**Created with Amazon Q CLI** - Transforming technical investigations into engaging audio experiences! 🕵️🎙️✨
