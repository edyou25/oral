# 每日口语练习

在项目目录运行 `python3 -m http.server --bind 127.0.0.1`，打开 <http://127.0.0.1:8000/>。

首页显示最新一课。点 🇨🇳 中文或 🇭🇰 粵語，词汇、对话和笔记会一起切换。点日期两侧的箭头翻页，已选语言保持不变。链接末尾加 `#1` 可直接打开第一课。

## 添加课程

复制 [12 月 18 日的课程](lessons/2026-12-18.txt) 为 `lessons/YYYY-MM-DD.txt`，再把日期按从早到晚的顺序写入 [lessons/index.txt](lessons/index.txt)，每天一行。

场景和两个角色只写一次。接着写两组 Vocabulary、Demo 和 Notes，先中文，后粤语。暂时没有内容的部分也保留标题。`【Note】` 和 `【Notes】` 都可以。

```text
【Scene】
约朋友去跑步。

【Roles】
你。问朋友今天有没有空。
朋友。提议中午一起跑步。

【Vocabulary】
go for a run — 去跑步

【Demo】
Are you free today? — 你今天有空吗？
How about a run at noon? — 中午一起去跑步怎么样？

【Notes】
How about a run at noon?
用 How about ...? 提议一起做一件事。

【Vocabulary】
go for a run — 去跑步

【Demo】
Are you free today? — 你今日得唔得閒呀？
How about a run at noon? — 不如中午一齊去跑步吖？

【Notes】
How about a run at noon?
用 How about ...? 約朋友一齊做嘢。
```

对话每行一句，从 A 开始，页面自动交替标出 A、B。可以直接写台词，也可以用 `英文 — 台词` 保留英文对照。笔记每两行一组，先写英文例句，再写对应语言的说明。
