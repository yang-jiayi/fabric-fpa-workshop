# -*- coding: utf-8 -*-
"""手順のJSON、写真、できたHTMLの中身を調べる。Fabricにはつながない。

usage: python docs/step-guide/check.py                    （build.py の後に動かす。要るもの：Python 3.12、pillow）
       python docs/step-guide/check.py --missing          写真のない手順だけを一覧にする
       python docs/step-guide/check.py --steps <…> --shots <…> --out <…>     書きかけのもの（build.py と同じ指定）
  形        JSONの項目、写真があるか、枠と切り抜きが写真の中にあるか（guide.load）
  混ざり    参加者用に、ID、アドレス、URL、人の名前、進行役だけの話、進行役だけの文、予想の答えが混ざっていないか。隠した所が、本当に塗られているか
  数字      文の中の数字が、リポジトリのどこかにあるか。「Fabric Planningの向き・不向き」の文が、READMEか設計書の文と、図の説明が、READMEの説明と同じか
  つながり  移動先があるか。外のページを読まないか。4つの問いの工程に、手順が当たっているか
  見た目    色が README.md の図と同じか、フォントと動きが決めた所だけか、全部の写真に題があるか
最後の「目で見る所」は、機械では決められないもの。写真と見比べる。
"""
import argparse, base64, csv, html, io, json, os, re, subprocess, sys, zipfile

import art, build, fixed, guide
from guide import HERE, ROOT, many

A = argparse.ArgumentParser(); A.add_argument("--steps"); A.add_argument("--shots"); A.add_argument("--out", default=HERE); A.add_argument("--missing", action="store_true"); A = A.parse_args(); BAD, LOOK = [], []
def bad(kind, where, what): BAD.append((kind, where, what))
def look(kind, where, what): LOOK.append((kind, where, what))


PAGES, problems = build.collect(A.steps, A.shots); lost = guide.missing(PAGES)
if A.missing:
    for i, k, t, f in lost: print("%s の %d「%s」 %s" % (i, k, t, f))
    print("写真のない手順 %d" % len(lost)); sys.exit(0)
for w, m in problems: bad("形", w, m)
for i, k, t, f in lost: bad("写真", "%s の %d" % (i, k), "写真がありません　%s" % (f or t))
rd = lambda f: open(f, encoding="utf-8", errors="ignore").read()
HTML = {e: rd(os.path.join(A.out, f)) for e, (f, _) in build.EDITIONS.items()}; bare = {e: re.sub(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", "data:", s) for e, s in HTML.items()}
words = {e: html.unescape(re.sub(r"<[^>]+>", "", s[s.index("<body"):s.index("<script>")])) for e, s in bare.items()}
for e, s in HTML.items():
    if s != build.build(e, PAGES): bad("形", build.EDITIONS[e][0], "今のJSONと写真から作ったものと違います。build.py を動かしてください")

# ---------------------------------------------------------------- 混ざり
files = guide.files()
src = {f: rd(os.path.join(ROOT, *f.split("/"))) for f in files if f.endswith((".md", ".py", ".sql", ".json", ".tmdl", ".csv", ".ipynb")) and not f.startswith("docs/step-guide/")}
part = bare["participant"]; flat = re.sub(r"\s+", "", words["participant"])
for n, p in (("ID", r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"), ("アドレス", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), ("URL", r"https?://(?!www\.w3\.org/)[^\s\"'<>)]+|onmicrosoft|app\.(?:fabric|powerbi)|\.kusto\.|datawarehouse\.fabric|dfs\.fabric")):
    for e, s in bare.items():
        if e == "facilitator":   # 画面のアドレスは、addresses.json にあるものだけ
            for u in set(fixed.addresses().values()): s = s.replace('href="%s"' % fixed.esc(u), "")
        for w in set(re.findall(p, s)): bad("混ざり", "%s %s" % (build.EDITIONS[e][1], n), w)
fab, bp, pd = src["fabric/tools/fabapi.py"], src["fabric/planning/build_plan.py"], src["fabric/subsidiaries/build/plan_def.py"]
secret = {w.strip() for s in (fab, bp, pd) for w in re.findall(r'(?:TENANT|WORKSPACE|semanticModelWorkspaceName|workspaceName|connectionName)"?\s*[=:]\s*"\s*([^"]{4,})"', s) if "〈" not in w}   # 〈 〉 は、まだ値を入れていない印
people = [p["person_name"] for p in csv.DictReader(src["data/tables/dim_person.csv"].splitlines())]; authors = set(subprocess.run(["git", "log", "--format=%an%n%ae"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.split())
for kind, ws in (("環境の名前", secret), ("架空の人の名前", people), ("作った人の名前", authors - set(re.findall(r"\w+", build.AUTHOR)))):
    for w in ws:
        for e in bare:
            if w.lower() in bare[e].lower() and (e == "participant" or kind != "環境の名前"): bad("混ざり", "%s %s" % (build.EDITIONS[e][1], kind), w)
for w in ("リハーサル", "予備の画面", "時間が押し", "進行ガイド", "始めの状態に戻す", "元に戻すノートブック", "nb_sample_setup"):
    if w in flat: bad("混ざり", "参加者用 進行役だけの話", w)
squeeze = lambda s: re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", build.inline(s))))
shared = "\n".join(squeeze(x) for p in PAGES if p.get("edition") != "facilitator" for x in [p.get("title"), p.get("goal"), p.get("before"), p.get("result")] + [s.get(k) for s in p["steps"] if s.get("edition") != "facilitator" for k in ("do", "check", "note")] if x)   # 両方の版に、もともとある文
for p in PAGES:   # 進行役だけの文が、参加者用に残っていないか
    only = p.get("edition") == "facilitator"; notes = [(p["id"], p.get("facilitator"))] + ([(p["id"], p["title"]), (p["id"], p.get("goal"))] if only else [])
    for i, s in enumerate(p["steps"], 1):
        notes.append(("%s の %d" % (p["id"], i), s.get("facilitator")))
        if only or s.get("edition") == "facilitator": notes += [("%s の %d" % (p["id"], i), s.get(k)) for k in ("do", "check", "note")]
    for w, s in notes:
        if s and len(s) > 5 and squeeze(s) in flat and squeeze(s) not in shared: bad("混ざり", w, "進行役だけの文が、参加者用にあります: %s" % s[:50])
    if only and re.search(r'(?:id="|#)%s["-]' % re.escape(p["id"]), part): bad("混ざり", p["id"], "進行役だけのページへのつながりが、参加者用にあります")
kansai = json.loads(src["data/scene.json"]); answers = {"{:,}".format(kansai["kansai"][k]["profit"]) for k in kansai["kansai"]} | {"{:,}".format(kansai["step"][k]["total"]) for k in ("案1", "案2")}
for n in answers:
    if n in flat: bad("混ざり", "参加者用 予想の答え", n)
imgs = {}   # 塗った所が、参加者用の写真の中で、1色になっているか
for sid, uri in re.findall(r'<li class="step" id="([\w-]+)".*?</li>', HTML["participant"], re.S) and [(m[1], m[2]) for m in re.finditer(r'<li class="step" id="([\w-]+)"(?:(?!</li>).)*?<img src="data:image/webp;base64,([A-Za-z0-9+/=]+)"', HTML["participant"], re.S)]: imgs[sid] = uri
n_hide = 0
from PIL import Image, ImageStat
for p in PAGES:
    if p.get("edition") == "facilitator": continue
    for i, s in enumerate([s for s in p["steps"] if s.get("edition") != "facilitator"], 1):
        h = s.get("shot") or {}; c = h.get("crop") or [0, 0, 0, 0]
        for b in (h.get("mask") or []) + (h.get("answer") or []):
            if "%s-%d" % (p["id"], i) not in imgs: continue
            im = Image.open(io.BytesIO(base64.b64decode(imgs["%s-%d" % (p["id"], i)]))).convert("L"); x0, y0, x1, y1 = max(b[0] - c[0] + 4, 0), max(b[1] - c[1] + 4, 0), min(b[0] + b[2] - c[0] - 4, im.width), min(b[1] + b[3] - c[1] - 4, im.height); n_hide += 1
            if x1 - x0 > 2 and y1 - y0 > 2 and ImageStat.Stat(im.crop((x0, y0, x1, y1))).stddev[0] > 3: bad("混ざり", "%s の %d" % (p["id"], i), "隠したはずの所が、塗られていません: %s" % b)

# ---------------------------------------------------------------- 数字と、時刻
for f in files:
    if f.endswith((".docx", ".pptx")): z = zipfile.ZipFile(os.path.join(ROOT, *f.split("/"))); src[f] = "\n".join(re.sub(r"<[^>]+>", "", re.sub(r"</(?:w|a):p>", "\n", z.read(n).decode("utf-8"))) for n in z.namelist() if re.search(r"(document|slides/slide\d+)\.xml$", n))
ALL = "\n".join(src.values()).replace("−", "-").replace("**", ""); n_num = 0
CARD = {str(x).split("（")[0].replace("−", "-") for n in guide.CARDS for _, r in guide.card(n)["rows"] for x in r}
EXPLAINED = {e: html.unescape("".join(p["html"] for p in fixed.pages(e, [p for p in PAGES if build.keep(p, e)]) if p["id"] in ("words", "terms"))) for e in build.EDITIONS}; UNSAID = {}   # 版ごとに、その版で読む人が意味を引けるか
NAMES = set(re.findall(r"`([^`]+)`", json.dumps(PAGES, ensure_ascii=False, default=str)))   # 表や列の名前。画面の英語ではないので、意味は要らない
def number_ok(n):
    v = n.replace(",", ""); return any(re.search(r"(?<![\d.])%s(?![\d])" % re.escape(x), ALL) for x in {n, v, "{:,}".format(int(v)) if v.isdigit() else n}) or n in CARD or v in CARD or re.sub(r"\.0$", "", v) in CARD
for p in PAGES:
    texts = [("", k, p.get(k)) for k in ("goal", "before", "result", "facilitator")] + [(" の %d" % i, k, s.get(k)) for i, s in enumerate(p["steps"], 1) for k in ("do", "check", "note", "facilitator")] + [(" の %d" % i, "copy", "　".join(many(s.get("copy")))) for i, s in enumerate(p["steps"], 1)]
    texts += [(" の表", "rows", "　".join(str(x) for r in t.get("rows") or [] for x in r)) for t in (p.get("tables") or []) + [t for s in p["steps"] for t in s.get("tables") or []]]
    own = {" の %d" % i for i, s in enumerate(p["steps"], 1) if s.get("edition") == "facilitator"}
    for w, k, s in texts:
        if not s: continue
        readers = [e for e in build.EDITIONS if e == "facilitator" or not (p.get("edition") == "facilitator" or k == "facilitator" or w in own)]
        if "だれ" in s: bad("言葉", p["id"] + w, "「だれ」は「誰」と書きます: " + s[:60])
        if re.search(r"(?<!\d)\d{1,2}:\d\d(?!\d)", s): bad("時刻", p["id"] + w, "時刻は書きません: " + s[:60])
        for m in re.finditer(r"(?<![A-Za-z\d_.,])\d[\d,]*(?:\.\d+)?", s):
            n = m[0].rstrip(","); v = n.replace(",", "")
            if float(v) <= 31 and "." not in v: continue   # 日、月、数え方
            n_num += 1
            if not number_ok(n): look("数字", p["id"] + w, "リポジトリにない数字 %s … %s" % (n, s[max(0, m.start() - 14):m.end() + 12]))
        for u in re.findall(r"「([^」]{2,40})」", s):
            if re.search(r"[A-Za-z]", u) and u.replace("−", "-") not in ALL: look("画面の言葉", p["id"] + w, "READMEや資料にない言葉「%s」" % u)
            if re.fullmatch(r"[A-Za-z' ?.…]{3,}", u) and u not in NAMES and u not in ("Ctrl", "Shift", "InPrivate"):
                for e in readers:
                    if u not in EXPLAINED[e]: UNSAID.setdefault((u, e), p["id"] + w)

for k, t in fixed.FIT.items():
    if t not in src["README.md"] and t not in src["docs/workshop-design.md"]: bad("数字", "fit の「%s」" % k, "READMEにも設計書にもない文です: " + t[:60])
for n, a in re.findall(r'art\.picture\("(\w+)", "([^"]+)"\)', rd(os.path.join(HERE, "fixed.py"))):
    if not re.search(r'docs/readme/%s\.svg"[^>]*alt="%s"' % (n, re.escape(a)), src["README.md"]): bad("数字", "図 " + n, "READMEの図の説明と違います: " + a[:60])
for (u, e), w in UNSAID.items(): look("画面の言葉", w, "%sの「画面の言葉」に、意味がありません「%s」" % (build.EDITIONS[e][1], u))

# ---------------------------------------------------------------- つながり、枠、問いの工程
for e, s in bare.items():
    ids = set(re.findall(r' id="([\w-]+)"', s))
    for a in set(re.findall(r'href="#([\w-]+)"', s)) - ids: bad("つながり", build.EDITIONS[e][1], "移動先がありません: #" + a)
    for m in re.findall(r'(?:src|xlink:href|action|poster|srcset)="(?!data:|#)([^"]+)"|url\((?!#|data:)([^)]*)\)|(@import[^;]*)|(\bfetch\(|XMLHttpRequest|import\()', s): bad("つながり", build.EDITIONS[e][1], "外を読みます: " + "".join(m))
    if len(ids) != len(re.findall(r' id="([\w-]+)"', s)): bad("つながり", build.EDITIONS[e][1], "同じidが2つあります")
have = {p["id"] for p in PAGES}
for q, rows in fixed.PROCESS.items():
    for n, to, why in filter(None, rows):
        for i in to:
            if i not in have: bad("問い", q + n, "手順がありません: " + i)
        if not to and not why: bad("問い", q + n, "当たる手順も、わけもありません")
GUIDE = rd(os.path.join(ROOT, "docs", "build-guide", "index.html"))
for c, (k, t) in fixed.AFTER.items():   # 構築手順の、章の名前と手順の番号
    for n, a, z in re.findall(r"「(\d+　[^」]+)」（手順(\d+)から(\d+)）", t):
        got = {int(x) for x in re.findall(r'<section[^>]*data-chapter="%s"[^>]*>(?:(?!</section>).)*?<span class="step">手順(\d+)</span>' % re.escape(n), GUIDE, re.S)}
        if got != set(range(int(a), int(z) + 1)): bad("つながり", c, "構築手順の「%s」は、手順 %s です" % (n, sorted(got)))
    for ns, a in re.findall(r"([^。]+)のシートは、写真での作り方がありません。設定は、別の資料「環境の構築手順」の付録（「([^」]+)」）", t):   # 付録に、そのシートの設定があるか
        body = "".join(re.findall(r'<section[^>]*data-part="app"[^>]*aria-label="%s[^"]*"[^>]*>(.*?)</section>' % re.escape(a), GUIDE, re.S))
        for n in ns.split("、"):
            if n not in body: bad("つながり", c, "構築手順の付録「%s」に、%s がありません" % (a, n))
for a in set(re.findall(r"「環境の構築手順」の付録「([^」]+)」", words["participant"])):   # 固定のページが指す付録
    if not re.search(r'<section[^>]*data-part="app"[^>]*aria-label="%s"' % re.escape(a), GUIDE): bad("つながり", "固定のページ", "構築手順に、付録「%s」がありません" % a)
for p in PAGES:
    for i, s in enumerate(p["steps"], 1):
        h = s.get("shot") or {}; w = "%s の %d" % (p["id"], i)
        if h.get("size") and not h.get("box"): look("枠", w, "枠がありません　%s" % h["file"])
        if h.get("size") and (h.get("crop") or [0, 0, h["size"][0]])[2] > 1300: look("大きさ", w, "写真の幅が %d。文字が小さくなります（1366の画面では、およそ%d%%）" % ((h.get("crop") or [0, 0, h["size"][0]])[2], 100 * 760 / (h.get("crop") or [0, 0, h["size"][0]])[2]))
        if not s.get("short"): look("見出し", w, "short がありません")
        if s.get("short") and s["short"] in [x.get("short") for x in p["steps"][:i - 1]]: look("見出し", w, "同じ short が2つあります: " + s["short"])

# ---------------------------------------------------------------- 見た目
css, ART = rd(os.path.join(HERE, "style.css")), src["docs/readme/build_art.py"]; full = lambda c: (c if len(c) == 7 else "#" + "".join(2 * x for x in c[1:])).lower()
names, values = re.search(r"^(MINT, .+?) = (.+)$", ART, re.M).groups(); PALETTE = dict(zip(names.split(", "), re.findall(r"#[0-9A-F]{6}", values)))   # READMEの図の色
for k in ("MINT", "MINT2", "PALE", "GOLD", "SKY", "LIME", "INK", "TEAL"):
    if not re.search(r"--%s: %s;" % (k.lower(), PALETTE[k]), css): bad("見た目", "--" + k.lower(), "README.md の図の色（%s）と違います" % PALETTE[k])
QUIET = {"#ffffff", "#242424", "#4d6660", "#c3d3ce", "#dde8e4", "#f3f8f6", "#e9f0ee", "#edf3f1", "#c0ecdd", "#fff5d9", "#f0fadf", "#e3f5fe", "#ffe9a8", "#a7c2bb", "#9db8b1", "#8fa8a1", "#4e8f81", "#0b1f1b"}   # 図にない、背景と文字の薄い色
known = {full(c) for c in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", ART)} | QUIET
for w, t in (("style.css", css), ("art.py", rd(os.path.join(HERE, "art.py")))):
    for c in {full(c) for c in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", t)} | {"#%02x%02x%02x" % tuple(map(int, m)) for m in re.findall(r"rgba\((\d+), (\d+), (\d+),", t)}:
        if c not in known: bad("見た目", w, "README.md の図にも、決めた薄い色にもない色 " + c)
for f in set(re.findall(r'font-family:\s*([^;}]+)', css)):
    if not f.strip().startswith('"Yu Gothic UI"'): bad("見た目", "フォント", f)
MOVES = {".ribbon::before", ".ribbon::after", ".big", ".beat", ".turn", ".up", ".run", ".spark path"}   # 動くのは、始めのページと、ページの見出しだけ
for q, r in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", css, flags=re.S)):
    if re.search(r"animation:(?! none)", r) and q.strip() not in MOVES: bad("見た目", "動き", q.strip())
    if re.search(r"\btransition|backdrop-filter|text-shadow", r): bad("見た目", "飾り", q.strip())
for m in ("@media (prefers-reduced-motion: reduce) {", "@media print {"):
    if not re.search(re.escape(m) + r"\s*\*, ::before, ::after \{ animation: none !important; \}", css): bad("見た目", "動き", m + " で止まりません")
for p in PAGES:
    for i, s in enumerate(p["steps"], 1):
        if not art.screen((s.get("shot") or {}).get("file", "")): bad("見た目", "%s の %d" % (p["id"], i), "写真の題がありません。art.py の SCREENS に足してください　%s" % (s.get("shot") or {}).get("file"))

print("ページ %d、手順 %d、写真 %d、塗って隠した所 %d、照らした数字 %d" % (len(PAGES), sum(len(p["steps"]) for p in PAGES), sum(bool((s.get("shot") or {}).get("size")) for p in PAGES for s in p["steps"]), n_hide, n_num))
for b in LOOK: print("目で見る所　%s　%s: %s" % b)
for b in BAD: print("直す　%s　%s: %s" % b)
print("目で見る所 %d、見つかった問題 %d" % (len(LOOK), len(BAD))); sys.exit(1 if BAD else 0)
