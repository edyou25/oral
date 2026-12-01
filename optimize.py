#!/usr/bin/env python3
import argparse
import os
from pathlib import Path

from optimizer.lesson_text import prepare_lesson, read_lesson, update_lesson, write_lesson
from optimizer.openai_api import generate_dialogue, read_api_key


def optimize(source, model, api_key):
    sections, api_input, original_turns = prepare_lesson(source)
    generated = generate_dialogue(api_input, model, api_key)
    return update_lesson(source, sections, original_turns, generated)


def main():
    parser = argparse.ArgumentParser(description="Optimize English dialogue in a UTF-8 text file.")
    parser.add_argument("input", type=Path, help="Lesson file to update in place")
    parser.add_argument("--model", default=os.getenv("OPENAI_MODEL") or "gpt-6.2-astra")
    args = parser.parse_args()

    try:
        api_key = read_api_key()
        result = optimize(read_lesson(args.input), args.model, api_key)
        write_lesson(args.input, result)
    except ImportError:
        parser.exit(1, "Install the OpenAI SDK with python3 -m pip install openai\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    print(args.input)


if __name__ == "__main__":
    main()
