# أبو عدس AI Remover

An agent skill that finds and fixes signs of AI writing in **English and Arabic**, checks references, and edits a draft back to its writer's own voice.

مهارة تكشف علامات الكتابة بالذكاء الاصطناعي في النصوص **العربية والإنجليزية**، وتفحص المراجع، وتعيد صياغة المسودة بأسلوب كاتبها.

## What it does | ماذا تفعل

| Mode | English | العربية |
|---|---|---|
| Check | Reports each sign with its quote and strength | تقرير بكل علامة مع الاقتباس وقوتها |
| Edit | Rewrites in your voice; numbers and citations stay | إعادة صياغة بأسلوبك مع بقاء الأرقام والتوثيق |
| References | Checks that each source exists and supports the claim | التحقق من وجود المصدر ومن دعمه للجملة |

## Install

**Claude app:** upload a zip of this folder, where your account lets you add skills.

**Claude Code:**

```bash
git clone https://github.com/aboads2013-svg/abuadas-ai-remover.git ~/.claude/skills/abuadas-ai-remover
```

Then ask: `استخدم أبو عدس وافحص هذا النص` or `Use abuadas-ai-remover to check this text`.

## Use the scanner alone

Python 3.8 or later, no packages needed. Reads `.txt`, `.md` and `.docx`.

```bash
python3 scripts/scan.py draft.docx
python3 scripts/scan.py edited.docx --compare draft.docx
python3 tests/test_scan.py
```

`--compare` lists numbers, DOIs and citations that an edit lost or added, and places where the meaning may have shifted (units, `<` and `>`, negation, "may", cause words, quotations). It cannot see everything: swapped group names and new claims without numbers need a human reader. Files above about 1 MB are slow to compare.

## Limits

- It does not prove who wrote a text, and gives no "percentage of AI".
- It does not promise that a text will pass an AI detector.
- Do not use a report as the only reason to penalise a student.
- The Arabic list is a working list, not one measured in a study.
- In 695 nursing abstracts from before ChatGPT, the scanner gave no strong match and 11 medium matches. One medium match is normal in human writing.
- Follow your journal's or university's rules on disclosing AI use.

لا تثبت المهارة من كتب النص، ولا تعطي نسبة مئوية، ولا تضمن تجاوز أدوات الكشف، ولا يصح الاعتماد على تقريرها وحده لمعاقبة طالب.

## Files

- `SKILL.md`: instructions
- `references/`: English signs, Arabic signs, academic text, evidence
- `scripts/scan.py`: scanner
- `tests/`: unit tests, and a stress test that needs `python-docx`
- `CHANGELOG.md`: changes

## Sources and license

The signs draw on Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (text under CC BY-SA 4.0), rewritten in our own words, and on the studies listed in `references/evidence.md`. Wikipedia and the study authors do not endorse this project.

Code and text: MIT License.
