import re
from pathlib import Path
from tempfile import NamedTemporaryFile


HEADINGS = re.compile(r"^[ \t]*(【(?:Scene|Roles|Original|Manual Optimize|GPT Optimized|Notes)】)[ \t]*$", re.MULTILINE)


def read_lesson(path):
    return path.read_text(encoding="utf-8-sig")


def prepare_lesson(source):
    headings = list(HEADINGS.finditer(source))
    sections = {
        heading[1]: (heading, headings[index + 1].start() if index + 1 < len(headings) else len(source))
        for index, heading in enumerate(headings)
    }
    if len(headings) != 6 or len(sections) != 6:
        raise ValueError("Provide a lesson file with each of the six section headings.")

    original, end = sections["【Original】"]
    dialogue = source[original.end():end].strip()
    context = [
        source[start.start():end].strip()
        for title, (start, end) in sections.items()
        if title in {"【Scene】", "【Roles】"}
    ]
    api_input = "\n\n".join([*context, "【Original】\n" + dialogue])

    if not dialogue:
        raise ValueError("The original dialogue is empty.")

    original_turns = sum(bool(line.strip()) for line in dialogue.splitlines())
    return sections, api_input, original_turns


def update_lesson(source, sections, original_turns, generated):
    generated = generated.strip()
    generated_headings = list(HEADINGS.finditer(generated))
    if (
        [heading[1] for heading in generated_headings] != ["【GPT Optimized】", "【Notes】"]
        or generated_headings[0].start() != 0
    ):
        raise ValueError("The API did not return both the optimized dialogue and notes.")

    optimized_heading, notes_heading = generated_headings
    dialogue_text = generated[optimized_heading.end():notes_heading.start()]
    turns = [line.strip() for line in dialogue_text.splitlines() if line.strip()]
    if (
        len(turns) != original_turns
        or any(re.match(r"^(?:【|\x60\x60\x60|[AB]\s*[:：])", line) for line in turns)
    ):
        raise ValueError("The API did not return one plain dialogue line per original turn.")

    notes = [line.strip() for line in generated[notes_heading.end():].splitlines() if line.strip()]
    examples = notes[::2]
    explanations = notes[1::2]
    if (
        len(notes) not in {4, 6}
        or any(not any(example in turn for turn in turns) for example in examples)
        or any(not re.search(r"[一-鿿]", explanation) for explanation in explanations)
    ):
        raise ValueError("The API did not return English examples paired with Chinese explanations.")

    replacements = {
        "【GPT Optimized】": "\n".join(turns),
        "【Notes】": "\n\n".join("\n".join(pair) for pair in zip(examples, explanations)),
    }
    for title in reversed(sections):
        if title in replacements:
            start, end = sections[title]
            separator = "\n\n" if end < len(source) else "\n"
            source = source[:start.end()] + "\n" + replacements[title] + separator + source[end:]
    return source


def write_lesson(path, result):
    file = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    )
    temporary = Path(file.name)
    try:
        with file:
            file.write(result)
        temporary.chmod(path.stat().st_mode & 0o777)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
