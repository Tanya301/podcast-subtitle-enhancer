import requests
import json
import os
import argparse
import sys

"""
Following is the script for enhancing the existing subtitles with Chat GPT
"""


def main(input_file=None, output_file=None, prompt_file=None, model='gpt-4', chunk_size=50):
    """
    Main function to enhance subtitles using GPT API

    Args:
        input_file: Path to input SRT file (default: '060/out1.txt')
        output_file: Path to output file (default: print to stdout)
        prompt_file: Path to prompt file (default: 'prompt.txt')
        model: GPT model to use (default: 'gpt-4')
        chunk_size: Number of subtitles per API call (default: 50)
    """
    # Use defaults if not provided
    if input_file is None:
        input_file = '060/out1.txt'
    if prompt_file is None:
        prompt_file = 'prompt.txt'

    try:
        # Read and divide the long text into a list of subtitles
        with open(input_file, 'r') as file:
            sub_list = file.read().split('\n\n')

        # Divide the list into chunks
        chunked_list = chunk_list(sub_list, chunk_size=chunk_size)

        # Improve the subs
        improved_chunks = improve_subs(chunked_list, prompt_file=prompt_file, model=model)

        result = '\n\n'.join(improved_chunks)

        # Write to file or return
        if output_file:
            with open(output_file, 'w') as f:
                f.write(result)
            print(f'Enhanced subtitles written to {output_file}', file=sys.stderr)
        else:
            return result

    except FileNotFoundError as e:
        print(f'ERROR: file not found: {e}', file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f'ERROR: {e}', file=sys.stderr)
        sys.exit(1)


def chunk_list(subs, chunk_size=50):
    """
    Divide subs into chunks for fewer API calls

    Args:
        subs: List of subtitle strings
        chunk_size: Number of subtitles per chunk (default: 50)

    Returns:
        List of strings, where each string contains chunk_size subtitles joined with '\n\n'
    """
    return [
        '\n\n'.join(subs[i:i + chunk_size])
        for i in range(0, len(subs), chunk_size)
    ]


def improve_subs(chunks, prompt_file='prompt.txt', model='gpt-4'):
    """
    Call GPT API to improve subtitles

    Args:
        chunks: List of subtitle chunks to improve
        prompt_file: Path to file containing GPT prompt (default: 'prompt.txt')
        model: GPT model to use (default: 'gpt-4', can also use 'gpt-3.5-turbo')
    """
    # Get API key from environment variable
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        raise ValueError(
            'OPENAI_API_KEY environment variable not set. '
            'Please set it with: export OPENAI_API_KEY=your_api_key'
        )

    endpoint = 'https://api.openai.com/v1/chat/completions'
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }

    # Read the prompt from a separate file
    with open(prompt_file, 'r') as text:
        prompt = text.read()

    improved = []

    print(f'Processing {len(chunks)} chunks with {model}...', file=sys.stderr)

    for i, chunk in enumerate(chunks, 1):
        print(f'Processing chunk {i}/{len(chunks)}...', file=sys.stderr)

        data = {
            'model': model,
            'messages': [
                {"role": "user", "content": prompt + '\n' + chunk}
            ]
        }
        try:
            response = requests.post(endpoint, headers=headers, data=json.dumps(data))
            response.raise_for_status()  # Raise exception for HTTP errors
            response_json = response.json()
            # print(response_json)
            improved.append(response_json['choices'][0]['message']['content'])
        except requests.exceptions.RequestException as e:
            print(f'REQUEST ERROR: {e}')
            if 'response' in locals():
                print(f'Response status: {response.status_code}')
                print(f'Response text: {response.text}')
        except (KeyError, IndexError) as e:
            print(f'RESPONSE PARSING ERROR: {e}')
            if 'response_json' in locals():
                print(f'Response JSON: {response_json}')
        except json.JSONDecodeError as e:
            print(f'JSON DECODE ERROR: {e}')
            if 'response' in locals():
                print(f'Response text: {response.text}')

    return improved


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Enhance subtitles using OpenAI GPT API'
    )
    parser.add_argument(
        '-i', '--input',
        help='Input SRT file path (default: 060/out1.txt)',
        default=None
    )
    parser.add_argument(
        '-o', '--output',
        help='Output file path (default: print to stdout)',
        default=None
    )
    parser.add_argument(
        '-p', '--prompt',
        help='Prompt file path (default: prompt.txt)',
        default=None
    )
    parser.add_argument(
        '-m', '--model',
        help='GPT model to use (default: gpt-4)',
        choices=['gpt-4', 'gpt-3.5-turbo'],
        default='gpt-4'
    )
    parser.add_argument(
        '-c', '--chunk-size',
        help='Number of subtitles per API call (default: 50)',
        type=int,
        default=50
    )

    args = parser.parse_args()

    result = main(
        input_file=args.input,
        output_file=args.output,
        prompt_file=args.prompt,
        model=args.model,
        chunk_size=args.chunk_size
    )
    if result:  # Only print if not written to file
        print(result)