# 每日口语练习

在项目目录运行 `python3 -m http.server --bind 127.0.0.1`，打开 <http://127.0.0.1:8000/>。

首页默认打开最新一课的英语练习。点 🇬🇧 英语或 🇭🇰 粤语，词汇、对话和笔记会一起切换，两种语言都配中文讲解。粤语默认逐字显示粤拼，取消勾选「显示粤拼」即可只看原文。

点日期两侧的箭头翻页，已选语言保持不变。用日期分享指定课程，补入更早的练习也不会改变链接。例如 `#2026-12-16` 打开当天的英语练习，`?lang=yue#2026-12-16` 打开粤语练习。原有的 `#1` 仍可打开第一课。

## 添加课程

复制 [12 月 18 日的课程](lessons/2026-12-18.txt) 为 `lessons/YYYY-MM-DD.txt`，再把日期按从早到晚的顺序写入 [lessons/index.txt](lessons/index.txt)，每天一行。

场景和两个角色只写一次。接着写两组 Vocabulary、Demo 和 Notes，先英语，后粤语。暂时没有内容的部分也保留标题。`【Note】` 和 `【Notes】` 都可以。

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

词汇按 `词语 — 中文释义` 填写。对话只写练习语言的台词，每次发言占一行，页面自动交替标出 A、B。笔记每两行一组，先写英语或粤语例句，下一行写中文说明。

粤语词汇、台词和笔记例句在原文后加 ` | ` 和[香港语言学学会粤拼](https://lshk.org/jyutping-scheme/)，词汇的中文释义放在粤拼后面。每个汉字对应一个音节，音节之间用空格分隔，跳过标点、阿拉伯数字和英文名。音节末尾用 1–6 标声调，依次为高平、高升、中平、低降、低升、低平。缺少粤拼、声调格式有误或字数和音节数不一致时，该行只显示原文。
