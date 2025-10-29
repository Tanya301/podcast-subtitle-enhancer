# Podcast Subtitle Enhancer

This repository contains the code used for subtitle generation for the [PostgresFM podcast](https://postgres.fm/).

The process is demonstrated using the 60th episode of the podcast.

## Features

- **Automated Transcription**: Convert audio to text using Deepgram (Whisper model)
- **Intelligent Subtitle Formatting**: Split transcripts into subtitles based on:
  - Speaker changes
  - Character count (optimized for readability)
  - Sentence-ending punctuation
- **AI-Powered Enhancement**: Use OpenAI GPT to fix typos and incorrectly recognized terms
- **Standard SRT Format**: Output YouTube-friendly subtitle files
- **Configurable**: Command-line arguments and environment variables for flexibility

## Installation

### Prerequisites

- Python 3.7+
- Deepgram API key (for transcription)
- OpenAI API key (for enhancement)

### Setup

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   export OPENAI_API_KEY=your_openai_api_key
   export DEEPGRAM_API_KEY=your_deepgram_api_key  # For step 1
   ```

## Usage

### Step 1: Generate Initial Transcript from Audio

Use Deepgram (Whisper) to auto-generate the initial transcript:

```bash
export DEEPGRAM_API_KEY=your_deepgram_api_key

curl -X POST \
  -H "Authorization: Token $DEEPGRAM_API_KEY" \
  -H 'content-type: application/json' \
  -d '{"url":"https://rupostgres.org/060%20Decoupled%20storage%20and%20compute.m4a"}' \
  "https://api.deepgram.com/v1/listen?model=whisper-large&punctuate=true&smart_format=true&diarize=true" > result.json

# Format JSON for easier reading
cat result.json | jq -r '.' > 060/formatted.json
```

### Step 2: Format Subtitles from Transcript

Convert the word-level transcript into properly formatted SRT subtitles:

```bash
# Basic usage (uses defaults)
python whisper2srt.py

# Specify input and output files
python whisper2srt.py -i 060/formatted.json -o 060/out1.txt

# View help
python whisper2srt.py --help
```

**Options:**
- `-i, --input`: Input JSON file path (default: `060/formatted.json`)
- `-o, --output`: Output SRT file path (default: print to stdout)

**The script intelligently formats subtitles based on:**
- Speaker identification (detects Nikolay and Michael)
- Character count (line breaks at 25 chars, new subtitle at 60 chars)
- Sentence-ending punctuation (`.!?`)

### Step 3: Enhance Subtitles Using GPT

Improve subtitle accuracy using OpenAI's GPT API with a domain-specific glossary:

```bash
# Basic usage (uses defaults)
export OPENAI_API_KEY=your_openai_api_key
python subs_gpt_no_key.py

# Full customization
python subs_gpt_no_key.py \
  -i 060/out1.txt \
  -o 060/subtitles_final.txt \
  -p prompt.txt \
  -m gpt-4 \
  -c 50

# View help
python subs_gpt_no_key.py --help
```

**Options:**
- `-i, --input`: Input SRT file path (default: `060/out1.txt`)
- `-o, --output`: Output file path (default: print to stdout)
- `-p, --prompt`: Prompt file path (default: `prompt.txt`)
- `-m, --model`: GPT model (`gpt-4` or `gpt-3.5-turbo`, default: `gpt-4`)
- `-c, --chunk-size`: Subtitles per API call (default: 50)

**The enhancement process:**
- Fixes typos and misrecognized technical terms
- Uses a PostgreSQL/database-specific glossary (240 terms)
- Preserves meaning and subtitle formatting
- Processes in batches to optimize API usage

## Configuration

### Environment Variables

- `OPENAI_API_KEY`: Required for GPT enhancement
- `DEEPGRAM_API_KEY`: Required for audio transcription

### Configuration File

Copy `config.example.py` to `config.py` to customize:
- API endpoints
- Default file paths
- Subtitle formatting thresholds
- GPT model and chunk size
- Logging options

## File Structure

```
├── whisper2srt.py           # Convert Deepgram JSON to SRT format
├── subs_gpt_no_key.py       # Enhance subtitles with GPT
├── prompt.txt               # GPT prompt with glossary (240 terms)
├── requirements.txt         # Python dependencies
├── config.example.py        # Configuration template
├── README.md                # This file
└── 060/                     # Example output directory
    ├── formatted.json       # Deepgram transcript
    ├── out1.txt             # Initial SRT subtitles
    └── subtitles_final.txt  # Enhanced subtitles
```

## Refactoring Improvements

This codebase has been significantly refactored for better quality:

### Bug Fixes
- ✅ Fixed reversed speaker assignment logic
- ✅ Fixed SRT timestamp formatting to standard `HH:MM:SS,mmm`
- ✅ Replaced bare `except` with specific exception handling

### Code Quality
- ✅ Improved variable naming (e.g., `instance` → `word_entry`)
- ✅ Extracted magic numbers into named constants
- ✅ Simplified list operations (list comprehensions)
- ✅ Added comprehensive docstrings

### Features
- ✅ Command-line argument support
- ✅ Environment variable support for API keys
- ✅ Progress tracking during GPT processing
- ✅ Better error messages and handling
- ✅ Configuration file template

### Maintainability
- ✅ Created `requirements.txt`
- ✅ Improved code organization
- ✅ Enhanced documentation

## Notes

- The subtitles from this automated process are not perfect and may require manual correction
- However, this pipeline significantly reduces the time and effort needed to create accurate subtitles
- The glossary in `prompt.txt` is specifically tuned for PostgreSQL/database terminology

## License

This code is used for the PostgresFM podcast subtitle generation.
