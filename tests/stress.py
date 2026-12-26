"""Stress test: python tests/stress.py scripts/scan.py [--quiet]. Needs python-docx. All input text is invented."""
import importlib.util, io, json, os, random, subprocess, sys, tempfile, time, zipfile
import docx
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import qn
P = os.path.abspath(sys.argv[1])
sp = importlib.util.spec_from_file_location("scan_under_test", P); s = importlib.util.module_from_spec(sp); sp.loader.exec_module(s)
T = tempfile.mkdtemp(); R = []
def case(cat, name, fn, want=True):
    try: got = fn()
    except SystemExit as e: got = "SystemExit: %s" % e
    except Exception as e: got = "%s: %s" % (type(e).__name__, str(e)[:80])
    R.append((cat, name, got == want, got, want))
def hit(sign, t): return any(f["sign"] == sign for f in s.scan(t)["findings"])
RULE = {
"chatbot code": (["see :contentReference[oaicite:0]{index=0}", "citeturn0search3", "【12†source】", "[cite: 2, 6]"],
  ["turn 2 of 3 searches", "【12】", "[cite this article]", "see [web] 3"]),
"chatbot link": (["https://x.org/?utm_source=chatgpt.com", "https://x.org/?a=1&utm_source=openai", "utm_source=copilot.com"],
  ["https://x.org/?utm_source=newsletter", "the utm_source tag", "https://chatgpt.com"]),
"unfilled blank": (["2026-XX-XX", "INSERT_SOURCE_URL", "[Your Name]", "[insert citation here]", "[أدخل الاسم]", "[أضف المصدر]", "[اسمك هنا]"],
  ["2026-01-05", "call insert_row in the script", "[12]", "[in press]", "[الجدول 2]"]),
"chat reply": (["I hope this helps!", "As an AI language model, I", "Would you like me to expand section 2?", "Here's a polished version", "Here is the revised version:", "آمل أن يكون هذا مفيدًا", "هل ترغب في أن أضيف مثالًا؟"],
  ["We hope the results help", "The nurse asked, 'Would you like me to call your son?'", "Here is the revised version of our manuscript", "هل ترغب في أن تشارك في هذه الدراسة؟", "The AI model was trained"]),
"inflated importance": (["a pivotal moment", "a testament to care", "plays a crucial role", "يعد حجر الزاوية", "نقلة نوعية"],
  ["the role of key workers", "the test was pivotal", "حجر البناء", "نقلة المريض"]),
"stock opening": (["In today's fast-paced world", "In recent years, care", "In today’s digital landscape", "في عالمنا المعاصر"],
  ["In 2019, care", "today's shift", "the world today", "في عالم الحيوان"]),
"empty ending": (["rates rose, highlighting the need", "scores fell, underscoring risk", "مما يعكس أهمية"],
  ["highlighting tools were used", "a mirror reflecting light", "مما ذكر"]),
"vague authority": (["Experts argue that", "Studies have shown that", "يرى الخبراء أن", "تشير الدراسات إلى"],
  ["The experts were nurses", "The study showed", "يرى الباحث أن", "تشير الدراسة"]),
"negative parallelism": (["not just a tool", "It's not a drug, it's a habit", "ليس مجرد أداة", "لا يقتصر على المريض بل يشمل الأسرة"],
  ["not significant", "It is not clear", "ليس دالا", "it's not known yet"]),
"formula ending": (["Despite these challenges", "In conclusion, care", "في الختام، يمكن", "Looking ahead, we"],
  ["despite pain", "the conclusion was", "المرحلة الختامية", "looking at"]),
"stacked caution": (["should be treated as preliminary", "does not by itself establish cause", "based on available information"],
  ["patients should be treated", "established cause", "based on the interview"]),
"announced importance": (["Why this approach matters", "It is worth noting that", "من الجدير بالذكر أن", "تجدر الإشارة إلى"],
  ["subject matters", "It is important", "الجدير بالثقة", "الإشارة الحمراء"]),
"avoids is/has": (["serves as a guide", "boasts a pool", "stands as proof"], ["She served as a nurse", "a function of age", "as it stands"]),
"style word": (["Additionally, we", "a vibrant culture", "we delve into", "a vibrant ward", "fosters trust"],
  ["children in foster care", "Robust standard errors were used", "Delvaux (2019) found", "we add"]),
"filler (Arabic)": (["بشكل كبير", "قام الباحث بجمع", "تم جمع البيانات", "وتم جمع البيانات", "وقامت بتحليل"][:2] + ["تم جمع البيانات", "وتم جمع البيانات", "وقام بتحليل"],
  ["مقام الطبيب", "تمريض البالغين", "شكل الجرح"]),
"Markdown": (["## Results", "a **bold** word"], ["#hashtag", "0.45** 0.32** 0.10", "2 ** 3 ** 4", "* item"]),
}
RULE["filler (Arabic)"][0][1] = "قام بجمع البيانات"

for sign, (pos, neg) in RULE.items():
    for t in pos: case("rule+", sign + " | " + t, lambda: hit(sign, t))
    for t in neg: case("rule-", sign + " | " + t, lambda: hit(sign, t), False)
# wrapped / spacing
for t in ["The wards changed a great deal and in recent\nyears, care", "The senior nurse on each shift plays a crucial\nrole here", "Use the table above for the ward round. I hope this\nhelps", "جمعنا البيانات من المستشفى خلال شهرين كاملين وفي\nالختام يمكن", "In recent\u00a0years", "a crucial  role", "a cru\u200bcial role"]:
    case("wrap/space", repr(t), lambda: bool([f for f in s.scan(t)["findings"] if f["sign"] != "Markdown"]))
case("wrap/space", "finding counted once", lambda: len(s.scan("In recent years, care\nwas good")["findings"]), 1)
case("wrap/space", "blank line is no wrap", lambda: len(s.scan("In recent\n\nyears")["findings"]), 0)
case("wrap/space", "line number", lambda: s.scan("a\nb\nIn conclusion")["findings"][0]["line"], 3)
case("wrap/space", "table cells are not joined", lambda: len(s.scan("Key\nRole of nurse\nDuties")["findings"]), 0)
# stats
case("stats", "et al. is not a sentence end", lambda: s.scan("Ali and Omar et al. (2024) found a link here.")["sentences"], 1)
case("stats", "decimal", lambda: s.scan("The mean was 3.5 days here.")["sentences"], 1)
case("stats", "Arabic question", lambda: s.scan("هل نام المريض جيدا؟ نعم نام المريض جيدا.")["sentences"], 2)
for c, w in [("\u200b", 1), ("\u2060", 1), ("\ue200", 1), ("\ufeff", 1), ("\uf0b7", 0), ("\u200c", 0), ("\u200f", 0)]:
    case("hidden", "a U+%04X b" % ord(c), lambda: s.scan("a" + c + "b")["hidden_characters"], w)
# CLI + files
def w(name, data):
    p = os.path.join(T, name); open(p, "wb").write(data if isinstance(data, bytes) else data.encode("utf-8")); return p
def cli(*a, timeout=60):
    return subprocess.run([sys.executable, P, *a], capture_output=True, timeout=timeout, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
def ok(*a):
    r = cli(*a, "--json"); 
    if r.returncode: return "exit %d: %s" % (r.returncode, r.stderr.decode()[-90:].strip())
    json.loads(r.stdout); return True
def clean_error(*a):
    r = cli(*a); e = r.stderr.decode()
    return True if r.returncode and "Traceback" not in e and e.strip() else "exit %d %s" % (r.returncode, e[-80:].strip())
def finds(p, sign): 
    r = cli(p, "--json")
    return any(f["sign"] == sign for f in json.loads(r.stdout)["findings"]) if not r.returncode else "exit %d %s" % (r.returncode, r.stderr.decode()[-70:].strip())
for n, d in [("empty.txt", ""), ("space.txt", "  \n\n "), ("one.txt", "Care"), ("bom.txt", b"\xef\xbb\xbf## Care"), ("nul.txt", "a\0b"), ("quote.txt", 'say "x" \\ \t \u2028 end'), ("ctrl.txt", "a\x07\x1bb")]:
    case("files", n + " --json valid", lambda: ok(w(n, d)))
case("files", "empty plain output", lambda: cli(w("empty.txt", "")).returncode, 0)
case("files", "BOM + heading on line 1", lambda: finds(w("bom.txt", b"\xef\xbb\xbf## Care"), "Markdown"))
case("files", "CRLF heading", lambda: s.scan(s.read(w("crlf.txt", b"x\r\n## Care\r\n")))["findings"], [{"sign": "Markdown", "strength": "weak", "line": 2, "text": "## Care"}])
case("files", "old-Mac CR", lambda: s.read(w("cr.txt", b"a\rb")), "a\nb")
AR = "في الختام يمكن القول"
for enc in ("utf-16", "utf-16-le", "utf-16-be", "cp1256"):
    case("encoding", enc + " Arabic", lambda: finds(w("e_%s.txt" % enc, AR.encode(enc)), "formula ending"))
    case("encoding", enc + " English", lambda: finds(w("f_%s.txt" % enc, "In conclusion, it’s done".encode(enc)), "formula ending"))
case("encoding", "cp1252 café", lambda: s.read(w("g.txt", "café “x”".encode("cp1252"))), "café “x”")
for n, d in [("a.pdf", b"%PDF-1.7\n\xe2\xe3\xcf\xd3 junk"), ("a.doc", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 600), ("bad.docx", b"not a zip"), ("trunc.docx", b"PK\x03\x04" + b"\0" * 40), ("empty.docx", b"")]:
    case("bad file", n, lambda: clean_error(w(n, d)))
case("bad file", "missing file", lambda: clean_error(T + "/none.txt"))
case("bad file", "folder", lambda: clean_error(T))
case("bad file", "missing --compare", lambda: clean_error(w("one.txt", "Care"), "--compare", T + "/none.txt"))
def zipf(name, files):
    p = os.path.join(T, name)
    with zipfile.ZipFile(p, "w") as z:
        for k, v in files.items(): z.writestr(k, v)
    return p
case("bad file", "zip without document.xml", lambda: clean_error(zipf("odd.docx", {"x": "y"})))
case("bad file", "broken XML in docx", lambda: clean_error(zipf("xml.docx", {"word/document.xml": "<a><b>"})))
# real docx
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
def make(name, fn):
    d = docx.Document(); fn(d); p = os.path.join(T, name); d.save(p); return p
def add(p, x): p._p.append(parse_xml(x))
def table(d): d.add_table(1, 2).rows[0].cells[1].text = "In conclusion, 42 nurses"
def ins(d):
    p = d.add_paragraph("We saw "); add(p, f'<w:ins {W} w:id="1" w:author="a"><w:r><w:t>55 patients</w:t></w:r></w:ins>')
    add(p, f'<w:del {W} w:id="2" w:author="a"><w:r><w:delText>44 patients</w:delText></w:r></w:del>')
def move(d):
    p = d.add_paragraph(); add(p, f'<w:moveFrom {W} w:id="3" w:author="a"><w:r><w:t>moved 77</w:t></w:r></w:moveFrom>')
    q = d.add_paragraph(); add(q, f'<w:moveTo {W} w:id="4" w:author="a"><w:r><w:t>moved 77</w:t></w:r></w:moveTo>')
def link(d, url, text="the source"):
    p = d.add_paragraph("See "); rid = d.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    add(p, f'<w:hyperlink {W} xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:id="{rid}"><w:r><w:t>{text}</w:t></w:r></w:hyperlink>')
def head(d): d.sections[0].header.paragraphs[0].text = "[Your Name]"; d.add_paragraph("x")
def foot(d): d.sections[0].footer.paragraphs[0].text = "I hope this helps"; d.add_paragraph("x")
def box(d):
    p = d.add_paragraph("outer")
    add(p, f'<w:r {W} xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"><mc:AlternateContent><mc:Choice Requires="wps"><w:txbxContent><w:p><w:r><w:t>boxed 88</w:t></w:r></w:p></w:txbxContent></mc:Choice><mc:Fallback><w:txbxContent><w:p><w:r><w:t>boxed 88</w:t></w:r></w:p></w:txbxContent></mc:Fallback></mc:AlternateContent></w:r>')
def tab(d): d.add_paragraph().add_run("Age\t25\nSex")
def notes(name, kind):
    p = make("base_" + kind + ".docx", lambda d: d.add_paragraph("Body text"))
    out = os.path.join(T, name)
    with zipfile.ZipFile(p) as a, zipfile.ZipFile(out, "w") as b:
        for i in a.namelist(): b.writestr(i, a.read(i))
        b.writestr(f"word/{kind}s.xml", f'<w:{kind}s {W}><w:{kind} w:id="2"><w:p><w:r><w:t>As an AI language model, ISBN 978-0-306-40615-8</w:t></w:r></w:p></w:{kind}></w:{kind}s>')
    return out
rd = lambda p: s.read(p)
case("docx", "table cell text", lambda: hit("formula ending", rd(make("t.docx", table))))
case("docx", "insertion kept", lambda: "55 patients" in rd(make("i.docx", ins)))
case("docx", "deletion dropped", lambda: "44" in rd(make("i.docx", ins)), False)
case("docx", "moved text once", lambda: rd(make("m.docx", move)).count("77"), 1)
case("docx", "hyperlink text", lambda: "the source" in rd(make("h.docx", lambda d: link(d, "https://x.org/"))))
case("docx", "chatbot tag inside hyperlink address", lambda: hit("chatbot link", rd(make("h2.docx", lambda d: link(d, "https://x.org/?utm_source=chatgpt.com")))))
case("docx", "DOI inside hyperlink address", lambda: s.dois(rd(make("h3.docx", lambda d: link(d, "https://doi.org/10.1000/abc")))), ["10.1000/abc"])
case("docx", "visible DOI link not doubled", lambda: s.dois(rd(make("h4.docx", lambda d: link(d, "https://doi.org/10.1000/abc", "https://doi.org/10.1000/abc")))), ["10.1000/abc"])
case("docx", "ordinary link adds no words", lambda: len(rd(make("h.docx", lambda d: link(d, "https://x.org/"))).split()), 3)
case("docx", "header", lambda: hit("unfilled blank", rd(make("hd.docx", head))))
case("docx", "footer", lambda: hit("chat reply", rd(make("ft.docx", foot))))
case("docx", "footnote", lambda: hit("chat reply", rd(notes("fn.docx", "footnote"))))
case("docx", "endnote bad ISBN", lambda: len(s.bad_isbns(rd(notes("en.docx", "endnote")))), 1)
case("docx", "text box once", lambda: rd(make("b.docx", box)).count("88"), 1)
case("docx", "tab separates words", lambda: "Age25" in rd(make("tb.docx", tab)), False)
case("docx", "line break separates words", lambda: "25Sex" in rd(make("tb.docx", tab)), False)
case("docx", "phrase split over runs", lambda: hit("chat reply", rd(make("r.docx", lambda d: [d.add_paragraph().add_run("I hope th").font, d.paragraphs[0].add_run("is helps").font]))))
case("docx", "Arabic", lambda: hit("formula ending", rd(make("ar.docx", lambda d: d.add_paragraph("في الخِتام يمكن القول")))))
case("docx", "empty document", lambda: ok(make("e.docx", lambda d: None)))
case("docx", ".DOCX extension", lambda: ok(make("U.DOCX", table)))
case("docx", "strict OOXML", lambda: "strict 9" in rd(zipf("st.docx", {"word/document.xml": '<w:document xmlns:w="http://purl.oclc.org/ooxml/wordprocessingml/main"><w:body><w:p><w:r><w:t>strict 9</w:t></w:r></w:p></w:body></w:document>'})))
case("docx", "docx vs txt compare", lambda: ok(make("t.docx", table), "--compare", w("o.txt", "In conclusion, 42 nurses")))
# compare. (old, new, equal?)
D = [("45 nurses","45 nurses",1),("45 nurses","54 nurses",0),("p = .04","p = .004",0),("p < .05","p < .01",0),("r = .31","r = 0.31",1),
("r = -0.45","r = 0.45",0),("β = −0.45","β = 0.45",0),("β = −0.45","β = -0.45",1),("(-2.1, 3.4)","(2.1, 3.4)",0),("M = 3.5","M = 5.3",0),
("40%","40 %",1),("40%","40",0),("40.5%","45.0%",0),("١٢٣ ممرضة","123 ممرضة",1),("١٢٣ ممرضة","١٣٢ ممرضة",0),("٢٥٪","25%",1),("٢٥٪","25",0),("٣٫٥","3.5",1),("۱۲ نفر","12 نفر",1),
("١٬٢٠٠","1200",1),("1,200 beds","1200 beds",1),("1,200 beds","1,300 beds",0),("1,234,567","1234567",1),("18-25 years","18–25 years",1),("18–25 years","18–52 years",0),("aged 18–25","aged 18 to 25",1),
("doi 10.1000/abc.1","https://doi.org/10.1000/abc.1.",1),("10.1000/ABC","10.1000/abc",1),("10.1000/abc","10.1000/abd",0),("10.1016/S0140-6736(20)30183-5","10.1016/S0140-6736(20)30183-6",0),
("(Ali, 2024)","(Ali, 2023)",0),("(Ali, 2024)","(Omar, 2024)",0),("(Ali, 2024a)","(Ali, 2024b)",0),("Ali (2024) found","Omar (2024) found",0),("Ali (2024) found","As Ali (2024) reported",1),
("Ali et al. (2024) found","Omar et al. (2024) found",0),("Ali and Omar (2024)","Sami and Omar (2024)",0),("وجد علي (2024)","وجد عمر (2024)",0),("(علي، ٢٠٢٤)","(علي، 2024)",1),("(علي، 2024)","(عمر، 2024)",0),
("(Ali, n.d.)","(text)",0),("(Ali, 2024, p. 12)","(Ali, 2024, p. 21)",0),("shown [1, 3–5]","shown [1, 3–6]",0),("shown [12]","shown",0),("(n = 2000)","(n = 2010)",0),
("found (Ali, 2024; Omar, 2023)","found (Ali, 2024)",0),("5 mg","50 mg",0),("5 mg twice","5 mg",1),("COVID-19","COVID-19 ",1),("In 2019, 7","In 2019, 7",1),("45 and 45","45",0),("10.5","10,5",0)]
for o, n, e in D: case("compare", f"{o!r} -> {n!r}", lambda: {k: v for k, v in s.compare(n, o).items() if k != "check"} == {"lost": [], "added": []}, bool(e))
case("compare", "citation not also listed as number", lambda: s.compare("x", "x (Ali, 2024)")["lost"], ["citation (Ali, 2024)"])
case("compare", "(n = 2000) is not a citation", lambda: s.compare("x", "x (n = 2000)")["lost"], ["number 2000"])
for t, d in [("(10.1000/abc).", "10.1000/abc"), ("10.1016/S0140-6736(20)30183-5", "10.1016/S0140-6736(20)30183-5"), ("10.1016/0140-6736(95)", "10.1016/0140-6736(95)"), ("انظر 10.1000/abc، ثم", "10.1000/abc"), ("**10.1000/abc**", "10.1000/abc"), ("https://doi.org/10.1000/abc?utm_source=chatgpt.com", "10.1000/abc"), ("[x](https://doi.org/10.1000/abc)", "10.1000/abc")]:
    case("doi", t, lambda: s.dois(t), [d])
for t, bad in [("ISBN 0-306-40615-2",0),("ISBN 0-306-40615-3",1),("ISBN 0-8044-2957-X",0),("ISBN 080442957x",0),("ISBN-13: 978-0-306-40615-7",0),("ISBN-10: 0306406152",0),("ISBN 9780306406158",1),("isbn 9780306406158",1),
 ("ISBN 978–0–306–40615–7",0),("ISBN 978–0–306–40615–8",1),("ISBN 978-0-306-40615-7 2020",0),("ISBN 0-306-40615-2 2020",0),("ISBN (print): 9780306406158",1),("ISBN ٩٧٨٠٣٠٦٤٠٦١٥٨",1),("ISBN 978-0-306-4061",1),("ISBN 1234567890128",1),("ISBN 978 0 306 40615 7",0),("no isbn 9780306406158x"[3:],1)]:
    case("isbn", t, lambda: len(s.bad_isbns(t)), bad)
# random edits
rnd = random.Random(int(os.environ.get("SEED", 7))); miss = 0; false = 0
for i in range(500):
    n = [rnd.choice([f"{rnd.randint(2,9999)}", f"{rnd.randint(1,99)}.{rnd.randint(1,99)}", f".{rnd.randint(100,999)}", f"{rnd.randint(1,99)}%", f"-{rnd.randint(1,9)}.{rnd.randint(1,9)}"]) for _ in range(8)]
    old = " ".join(f"group {chr(97+j)} had {x} here," for j, x in enumerate(n)); k = rnd.randrange(8); m = list(n); m[k] = n[k] + "7" if n[k][-1] != "%" else "7" + n[k]
    new = " ".join(f"group {chr(97+j)} had {x} here," for j, x in enumerate(m)); c = s.compare(new, old)
    miss += not (c["lost"] and c["added"]); false += s.compare(old, old) != {"lost": [], "added": [], "check": []}
case("fuzz", "500 random number edits, missed", lambda: miss, 0); case("fuzz", "500 identical pairs, false alarms", lambda: false, 0)
# speed
def timed(f, limit=10):
    t = time.time(); 
    try: r = cli(*f, "--json", timeout=limit)
    except subprocess.TimeoutExpired: return "over %ds" % limit
    TIMES.append((os.path.basename(f[0]), round(time.time() - t, 2))); return r.returncode == 0
TIMES = []
base = "In 2024 the nurses (Ali, 2024) saw 45 patients, highlighting a crucial role. "; ab = "تم جمع البيانات من ٤٥ ممرضة (علي، ٢٠٢٤) في المستشفى. "
BIG = {"lines_2MB": (base + "\n") * 25000, "one_line_2MB": base * 25000, "arabic_one_line": ab * 20000, "no_spaces_1MB": "a" * 10**6, "digits_1MB": "1" * 10**6, "short_lines": "a b\n" * 300000,
 "paren_years_300k": "(" + "2024 " * 60000, "open_paren_300k": "(" * 300000, "arabic_blank_300k": "[اسمك " * 50000, "dagger_300k": "【1†" * 100000, "today_1MB": "in today's " * 90000, "stars_1MB": "** a " * 200000, "bracket_nums": "[1" + ", 1" * 300000, "isbn_1MB": "ISBN 1 " * 140000, "commas": "1," * 500000, "brackets_your": "[your " * 150000, "itsnot": "it's not " * 100000}
for n, t in BIG.items():
    p = w(n + ".txt", t); case("speed", n, lambda: timed([p])); case("speed", n + " --compare", lambda: timed([p, "--compare", p]))
cats = {}
for c, *_ , in R: cats.setdefault(c, [0, 0])
for c, n, k, g, x in R:
    cats[c][0] += 1; cats[c][1] += k
    if not k and "--quiet" not in sys.argv: print(f"FAIL [{c}] {n}\n     got {str(g)[:170]!r} want {str(x)[:100]!r}")
print({c: "%d/%d" % (v[1], v[0]) for c, v in cats.items()}); print("TOTAL", len(R), "passed", sum(r[2] for r in R)); print("slowest", sorted(TIMES, key=lambda x: -x[1])[:5])
