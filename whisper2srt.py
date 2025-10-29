import json
import argparse
import sys

"""
Following is the script formatting subtitles from json

---
! Preparation:

 export YOUR_SECRET=_____________

curl -X POST \
  -H "Authorization: Token $YOUR_SECRET" \
  -H 'content-type: application/json' \
  -d '{"url":"https://rupostgres.org/058%20Self-managing.m4a"}' \
  "https://api.deepgram.com/v1/listen?model=whisper-large&punctuate=true&smart_format=true&diarize=true" > result.json

bash

cat result.json | jq -r '.' > formatted.json
---

Strategy:
- get a dict and then a list
- start building new file:
    - i counter
    - speaker
    - punctuation
    - sentence length
-return the string, it will write into a file

* string:
f'{counter}\n{begin} --> {end}\n{text}'

* array gotten from the json:
2d
[[word, begin, end, speaker]]

* determining speaker
using name they say
"""


def main(input_file=None, output_file=None):
    """
    Main function to convert Deepgram JSON to SRT subtitles

    Args:
        input_file: Path to input JSON file (default: '060/formatted.json')
        output_file: Path to output SRT file (default: print to stdout)
    """
    # Use default if not provided
    if input_file is None:
        input_file = '060/formatted.json'

    try:
        with open(input_file, 'r') as file:
            words_dict = json.load(file)
            words_list = process_json(words_dict)
            subs_list = divide_processed(words_list)
            formatted_subs = '\n\n'.join(subs_list)

        # Write to file or return
        if output_file:
            with open(output_file, 'w') as f:
                f.write(formatted_subs)
            print(f'Subtitles written to {output_file}', file=sys.stderr)
        else:
            return formatted_subs

    except FileNotFoundError:
        print(f'ERROR: file not found: {input_file}', file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f'ERROR: issue decoding json: {e}', file=sys.stderr)
        sys.exit(1)
    except KeyError as e:
        print(f'ERROR: missing expected key in JSON: {e}', file=sys.stderr)
        sys.exit(1)


def process_json(json_data):
    """
    Process Deepgram JSON response into a list of word entries

    Args:
        json_data: Dictionary containing Deepgram API response

    Returns:
        List of word entries: [[word, start_time, end_time, speaker_id], ...]
    """
    words_list = []
    word_entries = json_data['results']['channels'][0]['alternatives'][0]['words']

    for word_entry in word_entries:
        words_list.append([
            word_entry['punctuated_word'],
            word_entry['start'],
            word_entry['end'],
            word_entry['speaker']
        ])

    return words_list


def divide_processed(word_entries):
    """
    Divide a list of words into subtitles based on:
    - Speaker changes
    - Character count (line breaks at 25 chars, new subtitle at 60 chars)
    - Punctuation (sentence endings)
    - Long pauses (TODO)

    Args:
        word_entries: List of [word, start_time, end_time, speaker_id]

    Returns:
        List of SRT-formatted subtitle strings
    """
    # Constants for subtitle formatting
    LINE_BREAK_THRESHOLD = 25
    NEW_SUBTITLE_THRESHOLD = 60
    SENTENCE_ENDING_PUNCTUATION = '.!?'

    def format_time(timecode):
        """
        Format time for SRT standard: HH:MM:SS,mmm
        Example: 0.06 -> 00:00:00,060
                 1550.68 -> 00:25:50,680
        """
        time_int = int(timecode)
        hours = time_int // 3600
        minutes = (time_int % 3600) // 60
        seconds = time_int % 60

        # Extract milliseconds (3 digits)
        time_str = str(timecode)
        if '.' in time_str:
            decimal_part = time_str.split('.')[1]
            # Pad or truncate to 3 digits
            milliseconds = (decimal_part + '000')[:3]
        else:
            milliseconds = '000'

        return f'{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds}'

    def format_subtitle(counter, start_time, end_time, text):
        """Format a single subtitle entry in SRT format"""
        return f'{counter}\n{format_time(start_time)} --> {format_time(end_time)}\n{text}'

    speakers = assign_speakers(word_entries)
    subtitle_counter = 1
    current_subtitle = []  # [text, start_time, end_time]
    subtitles = []
    previous_speaker_id = -1

    for word, start_time, end_time, speaker_id in word_entries:
        # Initialize first subtitle
        if not current_subtitle:
            speaker_name = speakers[speaker_id]
            current_subtitle = [f'{speaker_name}: {word}', start_time, end_time]
            previous_speaker_id = speaker_id
            continue

        # Check for speaker change
        if previous_speaker_id != speaker_id:
            subtitles.append(format_subtitle(
                subtitle_counter,
                current_subtitle[1],
                current_subtitle[2],
                current_subtitle[0]
            ))
            subtitle_counter += 1
            speaker_name = speakers[speaker_id]
            current_subtitle = [f'{speaker_name}: {word}', start_time, end_time]
            previous_speaker_id = speaker_id

        # Check for sentence ending punctuation
        elif current_subtitle[0][-1] in SENTENCE_ENDING_PUNCTUATION:
            subtitles.append(format_subtitle(
                subtitle_counter,
                current_subtitle[1],
                current_subtitle[2],
                current_subtitle[0]
            ))
            subtitle_counter += 1
            current_subtitle = [word, start_time, end_time]

        # Check for line break threshold (first line)
        elif len(current_subtitle[0]) >= LINE_BREAK_THRESHOLD and '\n' not in current_subtitle[0]:
            current_subtitle[0] += '\n' + word
            current_subtitle[2] = end_time

        # Check for new subtitle threshold (second line full)
        elif len(current_subtitle[0]) >= NEW_SUBTITLE_THRESHOLD:
            subtitles.append(format_subtitle(
                subtitle_counter,
                current_subtitle[1],
                current_subtitle[2],
                current_subtitle[0]
            ))
            subtitle_counter += 1
            current_subtitle = [word, start_time, end_time]

        # Just add the word to current subtitle
        else:
            current_subtitle[0] += ' ' + word
            current_subtitle[2] = end_time

    return subtitles


def assign_speakers(word_entries, word_limit=1000):
    """
    Assign speaker names to speaker IDs based on name mentions in transcript

    Args:
        word_entries: List of [word, start_time, end_time, speaker_id]
        word_limit: Maximum number of words to analyze (default: 1000)

    Returns:
        Dictionary mapping speaker_id to speaker name
    """
    # Initialize counters for known speakers (podcast-specific)
    SPEAKER_IDS = [0, 1, 2]
    KNOWN_SPEAKERS = ['Nikolay', 'Michael']

    speaker_counts = {
        speaker_id: {name: 0 for name in KNOWN_SPEAKERS}
        for speaker_id in SPEAKER_IDS
    }

    # Count name mentions for each speaker ID
    words_analyzed = 0
    for word, _, _, speaker_id in word_entries:
        if words_analyzed >= word_limit:
            break

        word_lower = word.lower()
        if 'nikola' in word_lower:
            speaker_counts[speaker_id]['Nikolay'] += 1
        elif 'michael' in word_lower:
            speaker_counts[speaker_id]['Michael'] += 1

        words_analyzed += 1

    # Assign speaker identity based on which name was mentioned more
    speaker_identity = {}
    for speaker_id, counts in speaker_counts.items():
        if counts['Nikolay'] > counts['Michael']:
            speaker_identity[speaker_id] = 'Nikolay'
        else:
            speaker_identity[speaker_id] = 'Michael'

    return speaker_identity


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Convert Deepgram JSON transcript to SRT subtitle format'
    )
    parser.add_argument(
        '-i', '--input',
        help='Input JSON file path (default: 060/formatted.json)',
        default=None
    )
    parser.add_argument(
        '-o', '--output',
        help='Output SRT file path (default: print to stdout)',
        default=None
    )

    args = parser.parse_args()

    result = main(input_file=args.input, output_file=args.output)
    if result:  # Only print if not written to file
        print(result)


