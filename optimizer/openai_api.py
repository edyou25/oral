import os
from pathlib import Path


KEY_FILE = Path(__file__).resolve().parent.parent / ".openai-api-key"
INSTRUCTIONS = """Rewrite the original dialogue for spoken English practice.
Make it idiomatic, clear, and easy to say aloud. Use the scene, roles, and vocabulary as
context when provided. Preserve the original facts, intent, speaker order,
and number of turns. Return two sections using exactly these headings:
【GPT Revision】
One rewritten turn per line, without speaker labels or Markdown.
【Notes】
Two or three short notes. For each, copy a useful English phrase verbatim
from the revised dialogue. On the next line, use one short Chinese sentence
to show how the phrase expresses a specific constraint, preference, or goal
from 【Original】, such as a time, season, or priority. Use details the speaker
actually mentioned. Separate notes with a blank line."""



def read_api_key():
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key and KEY_FILE.is_file():
        api_key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not api_key:
        raise ValueError(f"Put your API key in {KEY_FILE} or set OPENAI_API_KEY.")
    return api_key


def generate_dialogue(api_input, model, api_key):
    from openai import OpenAI, RateLimitError

    try:
        response = OpenAI(api_key=api_key, timeout=60).responses.create(
            model=model, instructions=INSTRUCTIONS, input=api_input, store=False
        )
    except RateLimitError as error:
        if error.code in {"credit_balance_exhausted", "insufficient_quota"} or (
            "no credits remaining" in error.message.lower()
        ):
            request_id = f" Request ID: {error.request_id}." if error.request_id else ""
            raise ValueError(
                "OpenAI API quota or credits are unavailable for this key. "
                "Check Credit grants for the linked API organization at "
                "https://platform.openai.com/settings/organization/billing/ "
                "and use a project key from that organization." + request_id
            ) from error
        raise ValueError("OpenAI API rate limit reached. Try again shortly.") from error
    if response.status != "completed":
        raise ValueError("The API did not return both the optimized dialogue and notes.")
    return response.output_text
