#!/usr/bin/env python3
"""Scan a text for signs of AI writing (English and Arabic). Standard library only.

  python scan.py FILE                     scan .txt, .md or .docx
  python scan.py NEW --compare ORIGINAL   also list facts lost or added by an edit
  python scan.py FILE --json              machine-readable output

The result is a list of places to read. It is not a verdict on who wrote the text.
"""
import argparse
import json
import re
import statistics
import sys
import zipfile
from collections import Counter
from xml.etree import ElementTree

STRONG, MEDIUM, WEAK = "strong", "medium", "weak"

RULES = [
    ("chatbot code", STRONG, r"contentReference|oaicite|oai_citation|turn\d+(?:search|image|news|file)\d+|attributableIndex|\[cite: ?[\d, ]+\]|\((?:start|end)_span\)|grok[_-]card|grok_render\w*|【\d+†[^】]*】|\[(?:attached_file|web):\d+\]|ppl-ai-file-upload|:::writing"),
    ("chatbot link", STRONG, r"utm_source=(?:chatgpt|openai|copilot|perplexity)[\w.]*"),
    ("unfilled blank", STRONG, r"\b20\d\d-XX-XX\b|\bINSERT_[A-Z_]+|\[(?:your|insert|add) [^\]]{2,50}\]|\[(?:أدخل|اسمك|أضف)[^\]]*\]"),
    ("chat reply", STRONG, r"\bI hope this helps\b|\bas an AI (?:language )?model\b|\bas a large language model\b|\bmy last (?:training|knowledge) update\b|\bwould you like me to\b|\bhere(?:'|’)?s? (?:is )?(?:a|the|your) (?:revised|polished|improved) version\b|كنموذج لغوي|هل ترغب في ان|امل ان يكون هذا مفيد|بالتاكيد!"),
    ("inflated importance", MEDIUM, r"\bpivotal (?:moment|role)\b|\btestament to\b|\b(?:crucial|vital|key|significant) role\b|\bevolving landscape\b|\bsetting the stage\b|\bpaves? the way\b|\bindelible mark\b|حجر الزاويه|نقله نوعيه|دورا? محوري|علامه فارقه"),
    ("stock opening", MEDIUM, r"\bin today(?:'|’)s (?:\w+[- ]){0,3}(?:world|landscape|era)\b|\bin recent years\b|التطورات المتسارعه|في عالمنا المعاصر|يشهد العالم اليوم"),
    ("empty ending", MEDIUM, r", (?:highlighting|underscoring|emphasi[sz]ing|reflecting|showcasing|fostering|ensuring)\b|مما يعكس|مما يسهم|الامر الذي يؤكد"),
    ("vague authority", MEDIUM, r"\b(?:experts|observers|critics|scholars) (?:argue|believe|suggest|note)\b|\bstudies (?:show|suggest|have shown)\b|يري الخبراء|تشير الدراسات"),
    ("negative parallelism", MEDIUM, r"\bnot (?:just|only|merely|simply)\b|\bit(?:'|’)s not\b[^.\n]{1,60}\bit(?:'|’)s\b|\bis more than an?\b|ليس مجرد|لا يقتصر علي"),
    ("formula ending", MEDIUM, r"\bdespite (?:its|these|this)\b|\blooking ahead\b|\bin conclusion\b|\bin summary\b|\bwhat comes next\b|في الختام|نحو مستقبل افضل"),
    ("stacked caution", MEDIUM, r"\bshould be (?:treated|understood|read|interpreted) as\b|\bdoes not (?:by itself )?establish\b|\bbased on available information\b"),
    ("announced importance", MEDIUM, r"\bthis matters\b|\bwhy (?:\w+ ){1,3}matters\b|\badds another layer\b|\bit is (?:important|worth) (?:to note|noting)\b|من الجدير بالذكر|تجدر الاشاره"),
    ("avoids is/has", WEAK, r"\b(?:serves?|stands?|functions?) as\b|\bboasts?\b"),
    ("style word", WEAK, r"\b(?:additionally|crucial|pivotal|intricate|intricacies|enhanc\w+|foster(?:s|ed|ing)?|underscor\w+|showcas\w+|highlight(?:s|ed|ing)?|comprehensive|notably|robust|landscape|interplay|meticulous\w*|garner\w*|tapestry|delv\w+|vibrant|seamless\w*|genuinely|quietly|dependable|truly)\b|\brather than\b|\bplenty of\b"),
    ("filler (Arabic)", WEAK, r"(?<!\w)بشكل \w+|(?<!\w)قام\w* ب\w+|(?<!\w)تم \w+|في هذا السياق"),
    ("Markdown", WEAK, r"^#{1,6} \S.*|\*\*[^*\n]+\*\*"),
]

TASHKEEL = re.compile("[\u064b-\u0652\u0640]")
LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})


def read(path):
    if path.lower().endswith(".docx"):
        w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        with zipfile.ZipFile(path) as z:
            root = ElementTree.fromstring(z.read("word/document.xml"))
        return "\n".join(
            "".join(t.text or "" for t in p.iter(w + "t")) for p in root.iter(w + "p"))
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def normal(line):
    return TASHKEEL.sub("", line).translate(LETTERS)


def sentence_lengths(text):
    parts = re.split(r"(?<=[.!?؟])\s+|\n+", text)
    return [n for n in (len(p.split()) for p in parts) if n >= 3]


def bad_isbns(text):
    bad = []
    for m in re.finditer(r"ISBN(?:-1[03])?:?\s*([\dXx][\dXx -]{8,16}[\dXx])", text):
        s = re.sub(r"[ -]", "", m.group(1)).upper()
        if len(s) == 13 and s.isdigit():
            ok = sum(int(c) * (1, 3)[i % 2] for i, c in enumerate(s)) % 10 == 0
        elif re.fullmatch(r"\d{9}[\dX]", s):
            ok = sum((10 if c == "X" else int(c)) * (10 - i) for i, c in enumerate(s)) % 11 == 0
        else:
            ok = False
        if not ok:
            bad.append(m.group(1))
    return bad


def dois(text):
    return [d.rstrip(".,;)") for d in re.findall(r"\b10\.\d{4,9}/[^\s\"<>\]]+", text)]


def scan(text):
    findings = []
    for number, line in enumerate(text.split("\n"), 1):
        clean = normal(line)
        for name, strength, pattern in RULES:
            flags = 0 if name == "Markdown" else re.I
            for m in re.finditer(pattern, clean, flags):
                findings.append({"sign": name, "strength": strength, "line": number,
                                 "text": m.group(0)[:80]})
    order = {STRONG: 0, MEDIUM: 1, WEAK: 2}
    findings.sort(key=lambda f: (order[f["strength"]], f["line"]))
    lengths = sentence_lengths(text)
    words = len(text.split())
    hidden = sum(ord(c) in (0x200B, 0x2060) or 0xE000 <= ord(c) <= 0xF8FF for c in text)
    return {
        "words": words,
        "sentences": len(lengths),
        "sentence_length_mean": round(statistics.mean(lengths), 1) if lengths else 0,
        "sentence_length_variation": round(statistics.pstdev(lengths) / statistics.mean(lengths), 2)
        if len(lengths) >= 10 else None,
        "em_dashes_per_1000_words": round(1000 * text.count("\u2014") / words, 1) if words else 0,
        "hidden_characters": hidden,
        "invalid_isbns": bad_isbns(text),
        "dois_to_verify": sorted(set(dois(text))),
        "findings": findings,
    }


def facts(text):
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫", "0123456789."))
    found = Counter("DOI " + d for d in dois(text))
    body = re.sub(r"\b10\.\d{4,9}/\S+", " ", text)
    found.update("citation " + re.sub(r"\s+", " ", c) for c in
                 re.findall(r"\([^()\n]*\b(?:19|20)\d\d[a-z]?[^()\n]*\)|\[\d+(?:[,\-\u2013 ]+\d+)*\]", body))
    found.update("number " + n for n in re.findall(r"(?<![\w.])\d+(?:[.,]\d+)*%?", body))
    return found


def compare(new, old):
    a, b = facts(old), facts(new)
    return {"lost": sorted((a - b).elements()), "added": sorted((b - a).elements())}


def main():
    p = argparse.ArgumentParser(description="Scan a text for signs of AI writing.")
    p.add_argument("file")
    p.add_argument("--compare", metavar="ORIGINAL")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    text = read(a.file)
    result = scan(text)
    if a.compare:
        result["compare"] = compare(text, read(a.compare))
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    for f in result["findings"]:
        print(f"{f['strength']:<7} line {f['line']:<4} {f['sign']:<22} {f['text']}")
    counts = Counter(f["strength"] for f in result["findings"])
    print(f"\nstrong {counts[STRONG]} | medium {counts[MEDIUM]} | weak {counts[WEAK]} | words {result['words']}")
    for key in ("sentence_length_mean", "sentence_length_variation", "em_dashes_per_1000_words",
                "hidden_characters", "invalid_isbns", "dois_to_verify"):
        print(f"{key}: {result[key]}")
    if a.compare:
        print("lost in edit:", result["compare"]["lost"] or "none")
        print("added in edit:", result["compare"]["added"] or "none")
    print("These are places to read, not proof of who wrote the text.")


if __name__ == "__main__":
    main()
