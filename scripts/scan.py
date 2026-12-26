#!/usr/bin/env python3
"""Scan a text for signs of AI writing (English and Arabic). Standard library only.

  python scan.py FILE                     scan .txt, .md or .docx
  python scan.py NEW --compare ORIGINAL   also list facts lost, added or changed by an edit
  python scan.py FILE --json              machine-readable output

The result is a list of places to read. It is not a verdict on who wrote the text.
"""
import argparse
import json
import re
import statistics
import sys
import unicodedata
import zipfile
import zlib
from collections import Counter
from difflib import SequenceMatcher
from xml.etree import ElementTree

STRONG, MEDIUM, WEAK = "strong", "medium", "weak"

CODES = r"contentReference|oaicite|oai_citation|turn\d+(?:search|image|news|file)\d+|attributableIndex|\[cite: ?[\d, ]+\]|\((?:start|end)_span\)|grok[_-]card|grok_render\w*|【\d+†[^】]{0,80}】|\[(?:attached_file|web):\d+\]|ppl-ai-file-upload|:::writing"

RULES = [
    ("chatbot code", STRONG, CODES),
    ("chatbot link", STRONG, r"utm_source=(?:chatgpt|openai|copilot|perplexity)[\w.]*"),
    ("unfilled blank", STRONG, r"\b20\d\d-XX-XX\b|(?-i:\bINSERT_[A-Z_]+)|\[your (?:name|title|email|institution|affiliation|university|department)\b[^\]\n]{0,40}\]|\[(?:insert|add) [^\]\n]{2,50}\]|\[(?:(?:ادخل|اضف|اكتب|ضع|اسمك)(?!\w)[^\]\n]{0,50}|اسم (?:الجامعه|الكليه|الباحث|الطالب|المولف|المؤلف))\]"),
    ("chat reply", STRONG, r"\bI hope this helps\b|\bas an AI (?:language )?model\b|\bas a large language model\b|\bmy last (?:(?:training|knowledge) )?update\b|\bwould you like me to (?:add|adjust|change|continue|create|draft|expand|explain|format|generate|include|make|provide|refine|revise|rewrite|shorten|summari[sz]e|translate|turn|write)\b|\bhere(?:'|’)?s? (?:is )?(?:a|the|your) (?:revised|polished|improved) version\b(?! of (?:our|my|the) (?:manuscript|paper|article|thesis))|(?:كنموذج|بصفتي نموذجا?) (?:لغوي|ذكاء)|هل (?:ترغب في|تريد|تود) ان (?:اضيف|اعدل|اعيد|اقدم|اقوم|اكتب|الخص|اختصر|اوسع|اوضح|احول|اترجم|اساعد)|امل ان [يت]كون [^.\n]{0,30}مفيد|(?:بالتاكيد|بالطبع|بكل سرور)[!،,] ?(?:اليك|فيما يلي|يمكنني|ساقوم)"),
    ("inflated importance", MEDIUM, r"\bpivotal (?:moment|role)\b|\btestament to\b|\bevolving landscape\b|\bsetting the stage\b|\bpaves? the way\b|\bindelible mark\b|\bcornerstone of\b|حجر الزاويه|نقله نوعيه|(?<!\w)دور(?:ا|ه|ها|هم)? (?:ال)?(?:محوري|حاسم|جوهري)|علامه فارقه (?:في (?:تاريخ|مسيره|مجال|عالم)|علي طريق)"),
    ("inflated importance", WEAK, r"\b(?:crucial|vital|key|significant) role\b"),
    ("stock opening", MEDIUM, r"\bin today(?:'|’)s (?:\w+[- ]){0,3}(?:world|landscape|era)\b|(?:التطورات|التحولات|التغيرات) (?:\w+ )?المتسارعه|في (?:عالمنا|عصرنا) (?:المعاصر|الرقمي|الحالي|الحديث)|في (?:عالم|عصر) اليوم|يشهد العالم اليوم"),
    ("stock opening", WEAK, r"\bin recent years\b"),
    ("empty ending", MEDIUM, r", (?:highlighting|underscoring|emphasi[sz]ing|reflecting|showcasing|fostering|ensuring)\b|(?:مما|الامر الذي|وهو ما) (?:يعكس|يؤكد|يسهم|يساهم|يعزز|يبرز) (?:في )?(?:تعزيز|تحسين|تحقيق|اهميه|ضروره|مدي|دور|الدور|الحاجه|مكانه|التزام)"),
    ("vague authority", MEDIUM, r"\b(?:experts|observers|critics|scholars) (?:argue|believe|suggest|note)\b|(?<!\w)[وف]?يري (?:(?:العديد|كثير|الكثير) من )?(?:ال)?(?:خبراء|باحثين|باحثون|مختصون|مختصين)|(?:تشير|اشارت|تظهر|اظهرت|تؤكد|اكدت|اثبتت) (?:(?:العديد|كثير|الكثير) من )?(?:ال)?(?:دراسات|ابحاث)(?!\w)(?![^.\n]{0,160}[(\[][^)\]\n]{0,80}\d)"),
    ("vague authority", WEAK, r"\bstudies (?:show|suggest|have shown)\b(?![^.\n]{0,300}(?:\[\d|\([^)\d]{0,120}(?:19|20)\d\d))"),
    ("negative parallelism", MEDIUM, r"\bnot (?:just|merely|simply)\b|\bit(?:'|’)s not\b[^.\n]{1,60}\bit(?:'|’)s\b|\bis more than an?\b|(?:ليس|ليست|لم [يت]عد(?: \w+)?) مجرد|(?:لا|لم) [يت]قتصر (?:\w+ ){0,3}علي [^.\n]{1,80}(?:(?<!\w)بل(?!\w)|فحسب|وانما)"),
    ("negative parallelism", WEAK, r"\bnot only\b"),
    ("formula ending", MEDIUM, r"\bdespite these (?:challenges|limitations|obstacles|difficulties)\b|\blooking ahead\b|\bwhat comes next\b|\bfuture (?:looks|is|remains) (?:bright|promising)\b|(?:في الختام|ختاما)،? (?:يمكن|نستطيع|لا بد|يتضح|يظل|يبقي)|يبقي الامل معقود|نحو (?:مستقبل|غد) (?:افضل|مشرق|اكثر اشراقا)"),
    ("formula ending", WEAK, r"\bin conclusion\b|\bin summary\b"),
    ("stacked caution", MEDIUM, r"\bshould be (?:treated|understood|read|interpreted) as\b|\bdoes not (?:by itself )?establish\b|\bbased on available information\b"),
    ("announced importance", MEDIUM, r"\bthis matters\b|\bwhy (?:\w+ ){1,3}matters\b|\badds another layer\b|\bit is (?:important|worth) (?:to note|noting)\b"),
    ("announced importance", WEAK, r"جدير بالذكر|تجدر الاشاره|مما لا شك فيه|لا يخفي علي احد"),
    ("avoids is/has", WEAK, r"\b(?:serves?|stands?|functions?) as\b|\bboasts?\b"),
    ("style word", WEAK, r"\b(?:additionally|crucial|pivotal|intricate|intricacies|foster(?:s|ed|ing)?(?! (?:care|child|famil|home|parent))|underscor\w+|showcas\w+|highlight(?:s|ed|ing)?|notably|robust(?! (?:standard errors?|regression|variance|estimat))|landscape|interplay|meticulous\w*|garner(?:s|ed|ing)?(?! et al)|tapestry|delv(?:es?|ed|ing)|vibrant|seamless\w*|genuinely|quietly|dependable|truly)\b|\bplenty of\b"),
    ("corrective hinge", WEAK, r"\brather than\b"),
    ("filler (Arabic)", WEAK, r"(?<!\w)[وف]?بشكل (?!(?:عام|خاص)(?!\w))\w+|(?<!\w)[وف]?(?:قام|قامت|قاموا|قمت|قمنا|يقوم|تقوم|يقومون|نقوم) (?:\w+ ){0,2}ب(?:اجراء|اعداد|تحليل|تطوير|تقديم|توزيع|جمع|دراسه|عمل|تنفيذ|تقييم|مراجعه|تطبيق|استخدام|كتابه|تصميم|انشاء)(?!\w)|(?<!\w)[وف]?(?:تم|تمت|يتم|سيتم) \w+|في هذا السياق"),
    ("Markdown", WEAK, r"^#{1,6} \S.*|(?<!\*)\*\*(?=[^\s*])[^*\n]*[^\s*]\*\*(?!\*)"),
]

TASHKEEL = re.compile("[\u0610-\u061a\u0640\u064b-\u065f\u0670\u06d6-\u06ed\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]")
LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ی": "ي", "ک": "ك"})


MAX_BYTES = 50_000_000  # a larger text, or a small .docx that unpacks to more, is refused


def part_xml(z, name):
    data = z.read(name)
    if b"<!DOCTYPE" in data[:2000] or b"<!ENTITY" in data:
        raise zipfile.BadZipFile("unexpected document type")
    return ElementTree.fromstring(data)


def docx_text(z):
    """Body, headers, footers and notes, as the text stands with tracked changes accepted."""
    skip = {"del", "moveFrom", "Fallback", "instrText", "delText"}
    lines, links = [], []

    def walk(node, out):
        for child in node:
            tag = child.tag.rsplit("}", 1)[-1]
            if tag in skip:
                continue
            if tag == "p":
                own = []
                walk(child, own)
                lines.append("".join(own))
            elif tag == "t":
                out.append(child.text or "")
            elif tag == "tab" and node.tag.endswith("}r"):
                out.append("\t")
            elif tag in ("br", "cr"):
                out.append("\n")
            elif tag == "noBreakHyphen":
                out.append("-")
            else:
                walk(child, out)

    names = z.namelist()
    if sum(i.file_size for i in z.infolist() if i.filename.endswith((".xml", ".rels"))) > MAX_BYTES:
        raise zipfile.BadZipFile("too large")
    parts = ["word/document.xml"] + sorted(
        n for n in names if re.fullmatch(r"word/(?:header|footer|footnotes|endnotes)\d*\.xml", n))
    for part in parts:
        walk(part_xml(z, part), [])
        rels = part.replace("word/", "word/_rels/") + ".rels"
        if rels in names:
            links += [r.get("Target", "") for r in part_xml(z, rels)
                      if r.get("TargetMode") == "External"]
    text = "\n".join(lines)
    # Link addresses are not visible text; keep only those the scan can use.
    links = [u for u in dict.fromkeys(links) if u not in text and re.search(r"utm_source=|/10\.\d{4}", u)]
    return "\n".join([text] + links)


def read(path):
    try:
        with open(path, "rb") as f:
            data = f.read(MAX_BYTES + 1)
    except OSError as e:
        sys.exit(f"Cannot read {path}: {e.strerror}")
    if len(data) > MAX_BYTES:
        sys.exit(f"{path} is too large.")
    if data.startswith(b"%PDF"):
        sys.exit(f"{path} is a PDF. Save its text as .txt or .docx first.")
    if data.startswith(b"\xd0\xcf\x11\xe0"):
        sys.exit(f"{path} is an old .doc or a password-protected file. Save it as .docx first.")
    if data.startswith(b"PK") or path.lower().endswith(".docx"):
        try:
            with zipfile.ZipFile(path) as z:
                return docx_text(z)
        except (zipfile.BadZipFile, KeyError, ElementTree.ParseError, EOFError, zlib.error):
            sys.exit(f"{path} is not a readable .docx file.")
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = data.decode("utf-16", "replace")
    elif max(half := [sum(b in (0, 6) for b in data[i:400:2]) for i in (0, 1)]) > len(data[:400]) * 0.35:
        text = data.decode("utf-16-be" if half[0] > half[1] else "utf-16-le", "replace")  # no BOM
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            print(f"Note: {path} is not UTF-8; read as Windows-1256.", file=sys.stderr)
            text = data.decode("cp1256", "replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def normal_map(line):
    """Normalised text, and for each of its characters the index in the original line."""
    out, where = [], []
    for i, char in enumerate(line):
        for c in TASHKEEL.sub("", unicodedata.normalize("NFKC", char)).translate(LETTERS):
            if c.isspace():
                c = " "
                if out and out[-1] == " ":
                    continue
            out.append(c)
            where.append(i)
    return "".join(out), where


def normal(line):
    return normal_map(line)[0]


def sentence_lengths(text):
    parts = re.split(r"(?<=[.!?؟])(?<!\bal\.)(?<!\bvs\.)(?<!\bDr\.)(?<!\be\.g\.)(?<!\bi\.e\.)\s+|\n+", text)
    return [n for n in (len(p.split()) for p in parts) if n >= 3]


def isbn_ok(s):
    if len(s) == 13:
        return s[:3] in ("978", "979") and sum(int(c) * (1, 3)[i % 2] for i, c in enumerate(s)) % 10 == 0
    return sum((10 if c == "X" else int(c)) * (10 - i) for i, c in enumerate(s)) % 11 == 0


def bad_isbns(text):
    bad = []
    text = re.sub("[\u2010-\u2015\u2212]", "-", text.translate(DIGITS))
    for m in re.finditer(r"ISBN(?:-?1[03])?(?: ?\([^)\n]{1,20}\))?:?\s*(\d(?:[ -]?[\dXx]){6,16})", text, re.I):
        run = m.group(1)
        s = re.sub(r"[ -]", "", run).upper()
        # The run may continue into a year or page number, so test the leading 13 or 10 characters.
        heads = [s[:n] for n in (13, 10) if re.fullmatch(r"\d{13}|\d{9}[\dX]", s[:n])]
        if not any(isbn_ok(h) for h in heads):
            bad.append(run)
    return bad


DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٫٬٪\u2212", "01234567890123456789.,%-")
DOI = re.compile(r"\b10\.\d{4,9}/[^\s\"<>\]،؛]+")


def dois(text):
    found = []
    for d in DOI.findall(text):
        d = re.split(r"[?&]utm_", d)[0]
        while d and (d[-1] in ".,;:*_'’”»" or d[-1] == ")" and d.count(")") > d.count("(")):
            d = d[:-1]
        found.append(d)
    return found


def scan(text):
    findings = []
    originals = [unicodedata.normalize("NFC", line) for line in text.split("\n")]
    mapped = [normal_map(line) for line in originals]
    lines = [clean for clean, _ in mapped]
    for number, clean in enumerate(lines, 1):
        original, where = originals[number - 1], mapped[number - 1][1] + [len(originals[number - 1])]
        for name, strength, pattern in RULES:
            flags = 0 if name == "Markdown" else re.I
            for m in re.finditer(pattern, clean, flags):
                findings.append({"sign": name, "strength": strength, "line": number,
                                 "text": original[where[m.start()]:where[m.end()]].strip()[:80]})
        # Phrases broken by a line wrap: search the seam with the next line.
        after = lines[number] if number < len(lines) else ""
        if len(clean.strip()) >= 40 and after.strip():  # shorter lines are headings or cells
            head = clean.rstrip()[-120:]
            seam = head + " " + after.lstrip()[:120]
            for name, strength, pattern in RULES[:-1]:
                for m in re.finditer(pattern, seam, re.I):
                    if m.start() < len(head) and m.end() > len(head) + 1:
                        findings.append({"sign": name, "strength": strength, "line": number,
                                         "text": m.group(0)[:80]})
    order = {STRONG: 0, MEDIUM: 1, WEAK: 2}
    findings.sort(key=lambda f: (order[f["strength"]], f["line"]))
    lengths = sentence_lengths(text)
    words = len(text.split())
    hidden = sum(ord(c) in (0x200B, 0x2060, 0xFEFF) or 0xE000 <= ord(c) <= 0xEFFF for c in text)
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


YEAR = r"(?:(?:19|20)\d\d[a-z]?|n\.d\.|in press|د\.ت\.?)"
NAME = r"(?:[A-Z][^\W\d_]*(?:['’\-][^\W\d_]+)*|[\u0621-\u064a]+)"
CITATION = re.compile(
    # Ali (2024), Ali and Omar (2024), Ali et al. (2024), علي وآخرون (2024)
    r"(?:\b" + NAME + r"(?:,? (?:and|&) " + NAME + r")?(?:,? et al\.?| وآخرون)?(?:'s|’s)? ?)?\(" + YEAR + r"\)"
    # (Ali, 2024; Omar, 2023, p. 4)
    r"|\([^()\n=<>]{0,600}\b" + YEAR + r"(?=\s*[);,:،؛])[^()\n=<>]{0,600}\)"
    # [1], [1, 3-5]
    r"|\[\d+(?:[,\-\u2013 ]+\d+)*\]")
NUMBER = re.compile(r"(?:(?<![^\s(\[=<>:,;/~≈±])-)?(?<![A-Za-z0-9_.])(?:\d+(?:[.,]\d+)*|\.\d+)(?:[ \u00a0]?%)?")


UNIT = (r"%|percent\b|(?:mcg|µg|μg|mg|kg|g|ml|mmol|l|iu)(?:/(?:dl|l|kg|ml|min|h))?\b|mmhg\b|cm\b|mm\b|°\s?[cf]\b"
        r"|(?:unit|second|minute|hour|day|week|month|year)s?\b"
        r"|(?:ملغم|ملغ|مغ|مكغ|ملمول|كغ|غم|مل|لتر)(?:/\w+)?|ملم زئبق|سم\b|ملم\b|(?:ساعات|ساعه|ساعة|دقيقة|دقائق|يوما|يومًا|يوم|أيام|أسبوعا|أسبوعًا|أسبوع|أسابيع|شهرا|شهرًا|شهر|أشهر|سنة|سنوات|عاما|عامًا|عام|أعوام)(?!\w)")
MARKED = re.compile(r"(?P<cmp>[<>=≤≥]\s*)?-?(?<![A-Za-z0-9_.])(?P<n>\d+(?:[.,]\d+)*|\.\d+)(?:[ -]?(?P<unit>" + UNIT + r"))?", re.I)
AR = r"(?<!\w)[وف]?"
NEGATION = (r"\b(?:not|no|never|neither|nor|none|without|cannot|den(?:y|ies|ied))\b(?! (?:only|just|merely|simply)\b)|n['’]t\b|"
            + AR + r"(?:لا|لم|لن|ليس|ليست|غير|دون|بدون|عدم|الا)(?!\w)(?! (?:مجرد|يقتصر|تقتصر))")
HEDGE = (r"\b(?:may|might|could|possibl[ey]|perhaps|probably|(?<!less )(?<!more )likely|suggest(?:s|ed)?|appears?|seems?|approximately)\b|"
         + AR + r"(?:قد (?!تم\b)[يتن]\w+|ربما|يحتمل|يمكن|لعل|يبدو|[يت]شير)(?!\w)")
LINK = r"\b(?:associat|correlat|linked|related)\w*|" + AR + r"(?:ارتبط|[يت]رتبط|ارتباط|علاقه)\w*"
CAUSE = (r"\b(?:caus(?:e|es|ed|ing)|(?:leads?|led) to|result(?:s|ed) in|due to|affect(?:s|ed)?|improve[sd]?|reduce[sd]?)\b|"
         + AR + r"(?:[يت]?سبب\w*|بسبب|[يت]ؤدي|ادت?|[يت]ؤثر)(?!\w)")
UP = r"\b(?:rose|increas\w+|higher|more|over|above|greater|older)\b|" + AR + r"(?:ارتف\w+|زاد\w*|زياده|اعلي|اكثر)(?!\w)"
DOWN = (r"\b(?:fell|decreas\w+|declin\w+|lower|less|fewer|under|below|younger)\b|"
        + AR + r"(?:انخف\w+|اقل|ادني)(?!\w)")


def number_form(n):
    n = re.sub(r"[ \u00a0]", "", n)
    n = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", n)  # 1,200 = 1200
    return re.sub(r"^(-?)\.", r"\g<1>0.", n)       # .05 = 0.05


def fact_list(text):
    """DOIs, citations and numbers in reading order."""
    text = text.translate(DIGITS)
    found = [(m.start(), "DOI " + d.lower()) for m in DOI.finditer(text) for d in dois(m.group(0))]
    body = DOI.sub(lambda m: (")" * (m.group(0).count(")") > m.group(0).count("("))).rjust(len(m.group(0))), text)
    found += [(m.start(), "citation " + re.sub(r"\s+", " ", m.group(0))) for m in CITATION.finditer(body)]
    body = CITATION.sub(lambda m: " " * len(m.group(0)), body)
    # Digits inside chatbot codes are not facts.
    body = re.sub(CODES + r"|\{index=\d+\}|\[oaicite:\d+\]", lambda m: " " * len(m.group(0)), body, flags=re.I)
    found += [(m.start(), "number " + number_form(m.group(0))) for m in NUMBER.finditer(body)]
    return [f for _, f in sorted(found)], body


def facts(text):
    return Counter(fact_list(text)[0])


def quotations(text):
    text = text.translate(str.maketrans("“”", '""'))
    found = re.findall(r'"([^"\n]+)"|«([^»\n]+)»', text)
    return Counter(re.sub(r"\s+", " ", a or b).strip(" .,،") for a, b in found if len((a or b).split()) >= 3)


def marks(body):
    """The comparison sign and unit seen with each number."""
    seen = {"cmp": {}, "unit": {}}
    for m in MARKED.finditer(body):
        n, unit = number_form(m.group("n")), (m.group("unit") or "").lower().replace("percent", "%")
        for key, value in (("cmp", (m.group("cmp") or "").strip()),
                           ("unit", unit if len(unit) < 3 else unit.rstrip("s"))):
            if value:
                seen[key].setdefault(n, Counter())[value] += 1
    return seen


def compare(new, old):
    """Facts lost or added, and places where the meaning may have shifted."""
    (old_list, old_body), (new_list, new_body) = fact_list(old), fact_list(new)
    a, b = Counter(old_list), Counter(new_list)
    old_marks, new_marks = marks(old_body), marks(new_body)
    check = []
    for key, label in (("cmp", "comparison sign"), ("unit", "unit")):
        for n in sorted(old_marks[key].keys() & new_marks[key].keys()):
            gone, came = old_marks[key][n] - new_marks[key][n], new_marks[key][n] - old_marks[key][n]
            if gone and came:
                check.append(f"{label} of {n} changed: {', '.join(gone)} -> {', '.join(came)}")
    once = {f for f in a if a[f] == b[f] == 1}
    before, after = [f for f in old_list if f in once], [f for f in new_list if f in once]
    if len(before) > 2000:  # too long to compare the order quickly
        before = after = []
        check.append("long text: the order of facts was not compared")
    kept = {f for m in SequenceMatcher(None, before, after, autojunk=False).get_matching_blocks()
            for f in before[m.a:m.a + m.size]}
    moved = [f for f in before if f not in kept]
    if moved:
        check.append("order changed, check each still belongs to the same group or claim: " + "; ".join(moved[:6]))
    for q in quotations(old) - quotations(new):
        check.append("quotation changed or lost: " + q[:80])

    def count(pattern, text):
        text = re.sub(r"\d May\b|\bMay \d", " ", text)
        return len(re.findall(pattern, normal(text), re.I))

    diff = {k: count(p, new) - count(p, old) for k, p in
            (("neg", NEGATION), ("hedge", HEDGE), ("link", LINK), ("cause", CAUSE), ("up", UP), ("down", DOWN))}
    if diff["neg"]:
        check.append(f"negative words (not, no, لا, لم): {diff['neg']:+d}")
    if diff["hedge"] < 0:
        check.append(f"cautious words (may, suggest, قد, ربما): {diff['hedge']:+d}")
    if diff["link"] < 0:
        check.append(f"association words: {diff['link']:+d}")
    if diff["cause"] > 0:
        check.append(f"cause words: {diff['cause']:+d}")
    if diff["up"] * diff["down"] < 0:
        check.append(f"direction may be reversed: up words {diff['up']:+d}, down words {diff['down']:+d}")
    return {"lost": sorted((a - b).elements()), "added": sorted((b - a).elements()), "check": check}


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
        for item in result["compare"]["check"]:
            print("check meaning:", item)
        print("An empty list is not proof that the meaning is unchanged. Read both versions.")
    print("These are places to read, not proof of who wrote the text. One medium sign is common in human writing.")
    if counts[STRONG]:
        print("Strong items: check first that they are not quoted speech or a questionnaire item.")


if __name__ == "__main__":
    main()
