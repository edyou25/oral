#!/usr/bin/env python3
import argparse
import os
import re
from pathlib import Path


HEADINGS = re.compile(r"^[ \t]*(【(?:场景|角色|初始对话|优化对话|笔记)】)[ \t]*$", re.MULTILINE)
KEY_FILE = Path(__file__).resolve().with_name(".openai-api-key")
INSTRUCTIONS = """Rewrite the original dialogue for spoken English practice.
Make it idiomatic, clear, and easy to say aloud. Use the scene and roles as
context when provided. Preserve the original facts, intent, speaker order,
and number of turns. Output only the rewritten dialogue, one turn per line,
with no speaker labels, headings, or Markdown."""


def optimize(source, model, api_key):
    from openai import OpenAI

    headings = list(HEADINGS.finditer(source))
    sections = {
        heading[1]: (heading, headings[index + 1].start() if index + 1 < len(headings) else len(source))
        for index, heading in enumerate(headings)
    }
    if headings:
        if "【初始对话】" not in sections:
            raise ValueError("The lesson is missing 【初始对话】.")
        original, end = sections["【初始对话】"]
        dialogue = source[original.end():end].strip()
        context = [
            source[start.start():end].strip()
            for title, (start, end) in sections.items()
            if title in {"【场景】", "【角色】"}
        ]
        api_input = "\n\n".join([*context, "【初始对话】\n" + dialogue])
    else:
        dialogue = api_input = source.strip()

    if not dialogue:
        raise ValueError("The original dialogue is empty.")

    response = OpenAI(api_key=api_key, timeout=60).responses.create(
        model=model, instructions=INSTRUCTIONS, input=api_input, store=False
    )
    turns = [line.strip() for line in response.output_text.splitlines() if line.strip()]
    original_turns = sum(bool(line.strip()) for line in dialogue.splitlines())
    if (
        response.status != "completed"
        or len(turns) != original_turns
        or any(re.match(r"^(?:【|\x60\x60\x60|[AB]\s*[:：])", line) for line in turns)
    ):
        raise ValueError("The API did not return one plain dialogue line per original turn.")

    rewritten = "\n".join(turns) + "\n"
    if not headings:
        return rewritten

    if "【优化对话】" in sections:
        start, end = sections["【优化对话】"]
        return source[:start.end()] + "\n" + rewritten + ("\n" if source[end:] else "") + source[end:]

    notes = sections.get("【笔记】")
    insert_at = notes[0].start() if notes else len(source)
    prefix = source[:insert_at].rstrip()
    suffix = "\n" + source[insert_at:] if notes else ""
    return prefix + "\n\n【优化对话】\n" + rewritten + suffix


def main():
    parser = argparse.ArgumentParser(description="Optimize English dialogue in a UTF-8 text file.")
    parser.add_argument("input", type=Path, help="Lesson or dialogue file, one turn per line")
    parser.add_argument("-o", "--output", type=Path, help="New output file (default: INPUT.optimized.txt)")
    parser.add_argument("--model", default=os.getenv("OPENAI_MODEL") or "gpt-6.2-astra")
    args = parser.parse_args()
    output = args.output or args.input.with_suffix(".optimized.txt")

    try:
        if output.exists():
            raise FileExistsError(f"Output already exists: {output}")
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key and KEY_FILE.is_file():
            api_key = KEY_FILE.read_text(encoding="utf-8").strip()
        if not api_key:
            raise ValueError(f"Put your API key in {KEY_FILE} or set OPENAI_API_KEY.")
        result = optimize(args.input.read_text(encoding="utf-8-sig"), args.model, api_key)
        with output.open("x", encoding="utf-8") as file:
            file.write(result)
    except ImportError:
        parser.exit(1, "Install the OpenAI SDK with python3 -m pip install openai\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    print(output)


if __name__ == "__main__":
    main()
