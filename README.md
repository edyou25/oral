# Daily English Speaking Practice

## Preview locally

Run `python3 -m http.server --bind 127.0.0.1` from the project folder and open <http://localhost:8000>.

## Add a lesson

Copy an existing file to `lessons/YYYY-MM-DD.txt` and add its date to `lessons/index.txt`. Keep the five section headings. List speaker A first under `【角色】` and write one turn per line in each dialogue, starting with A and alternating speakers. Each note has an English example followed by a Chinese explanation.

## Optimize a dialogue

Put your OpenAI API key on a single line in the Git-ignored `.openai-api-key` file. Then run:

```bash
conda create -n oral -c conda-forge python=3.12 openai
conda run -n oral python optimize_chat.py lessons/2026-11-22.txt
```

The script writes `lessons/2026-11-22.optimized.txt`. Use `--output` to choose a different file.
