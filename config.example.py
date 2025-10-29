"""
Configuration file example for podcast subtitle enhancement pipeline

Copy this file to config.py and customize the values as needed.
"""

# ============================================================================
# API Configuration
# ============================================================================

# OpenAI API Configuration
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY = None  # Set via environment variable: OPENAI_API_KEY

# Deepgram API Configuration
# Get your API key from: https://console.deepgram.com/
DEEPGRAM_API_KEY = None  # Set via environment variable: DEEPGRAM_API_KEY

# ============================================================================
# File Paths
# ============================================================================

# Default input/output directories
DEFAULT_INPUT_DIR = '060'
DEFAULT_OUTPUT_DIR = '060'

# Default file names
DEFAULT_JSON_INPUT = '060/formatted.json'
DEFAULT_SRT_OUTPUT = '060/out1.txt'
DEFAULT_ENHANCED_OUTPUT = '060/subtitles_final.txt'
DEFAULT_PROMPT_FILE = 'prompt.txt'

# ============================================================================
# Subtitle Formatting Configuration
# ============================================================================

# Character thresholds for subtitle breaks
LINE_BREAK_THRESHOLD = 25  # Characters before adding line break
NEW_SUBTITLE_THRESHOLD = 60  # Characters before creating new subtitle

# Sentence ending punctuation
SENTENCE_ENDING_PUNCTUATION = '.!?'

# Speaker identification
SPEAKER_IDS = [0, 1, 2]
KNOWN_SPEAKERS = ['Nikolay', 'Michael']
SPEAKER_DETECTION_WORD_LIMIT = 1000  # Words to analyze for speaker detection

# ============================================================================
# GPT Enhancement Configuration
# ============================================================================

# GPT model selection ('gpt-4' or 'gpt-3.5-turbo')
DEFAULT_GPT_MODEL = 'gpt-4'

# Number of subtitles to process per API call
DEFAULT_CHUNK_SIZE = 50

# ============================================================================
# Logging Configuration
# ============================================================================

# Enable/disable verbose logging
VERBOSE = True

# Log file path (None to disable file logging)
LOG_FILE = None
