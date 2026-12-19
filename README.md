# Daily Speaking Practice

Run `python3 -m http.server --bind 127.0.0.1` in the project directory and open [the lessons](http://127.0.0.1:8000/).

The latest lesson opens in English. Choose 🇬🇧 English or 🇭🇰 Cantonese to switch the vocabulary, dialogue and notes together. The scene, roles and explanations stay in Chinese. Cantonese shows Jyutping above each character by default. Clear **Show Jyutping** to hide the readings.

Use the date arrows to move between lessons without switching languages. Share a date with [`#2026-12-15`](https://edyou25.github.io/oral/#2026-12-15) for English or [`?lang=yue#2026-12-15`](https://edyou25.github.io/oral/?lang=yue#2026-12-15) for Cantonese. The older `#1` link still opens the first lesson.

## Listen and repeat

Tap a vocabulary item, dialogue line or example in Notes to listen. Tap it again to stop. **Play dialogue** plays both parts in order. The page preloads MP3s for just the current date and language. Changing either stops playback. Once loaded, the clips can replay without a network connection.

| Language | Speaker A | Speaker B |
| --- | --- | --- |
| English (UK) | Hollie | Oliver |
| Cantonese (Hong Kong) | HiuMaan | WanLung |

The [voice preview](https://edyou25.github.io/oral/voices/) also lets you compare the samples. Choices on that page only affect the preview.

## Add a lesson

Copy the [December 18 lesson](lessons/2026-12-18.txt) to `lessons/YYYY-MM-DD.txt`. Add the date to [lessons/index.txt](lessons/index.txt) in chronological order, one date per line.

Write the scene and two roles once. Include two sets of Vocabulary, Demo and Notes, English first and Cantonese second. Keep empty headings. Both `【Note】` and `【Notes】` are supported.

```text
【Scene】
约朋友去跑步。

【Roles】
你。问朋友今天有没有空。
朋友。提议中午一起跑步。

【Vocabulary】
go for a run — 去跑步

【Demo】
Are you free today?
How about a run at noon?

【Notes】
How about a run at noon?
用 How about ...? 提议一起去跑步。

【Vocabulary】
得唔得閒 | dak1 m4 dak1 haan4 — 有没有空

【Demo】
你今日得唔得閒呀？ | nei5 gam1 jat6 dak1 m4 dak1 haan4 aa3
不如中午一齊去跑步吖？ | bat1 jyu4 zung1 ng5 jat1 cai4 heoi3 paau2 bou6 aa1

【Notes】
不如中午一齊去跑步吖？ | bat1 jyu4 zung1 ng5 jat1 cai4 heoi3 paau2 bou6 aa1
「不如」用来提建议，「一齊」就是“一起”。
```

Write each vocabulary entry as `term — Chinese meaning`. Put one turn per line in the dialogue. The page alternates A and B automatically. Each note has two lines, an example in the practice language followed by its Chinese explanation.

Append ` | ` and [Jyutping](https://lshk.org/jyutping-scheme/) to Cantonese terms, dialogue turns and note examples. Place the Chinese meaning after the reading. Use one space-separated syllable per Han character and a final tone digit from 1 to 6. Skip punctuation, numerals written as digits and English names. When a reading is absent, malformed or misaligned, the original text still appears.

## Generate audio after editing lessons

Only the generator needs Python dependencies. It uses [edge-tts](https://github.com/rany2/edge-tts) to send the spoken terms, turns and note examples to Microsoft Edge's online speech service. The scene, roles, translations, explanations and Jyutping stay out of speech requests. Playback on the site uses static files.

Run these commands from the repository root with Python 3.11 or later.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements-audio.txt
.venv/bin/python tools/generate_audio.py
python3 tools/generate_audio.py --check
```

The generator reuses clips with the same voice, speed and spoken text. If a request fails, run the command again to resume. Commit the new MP3s and `audio/index.json` with your lesson changes. The offline `--check` command verifies that the index matches the lessons and every required clip exists.
