# -*- coding: utf-8 -*-
"""index.html に書いたことが、リポジトリの中身と合うかを調べる。IDやアドレスのような、入れてはいけない文字が残っていないかも調べる。

usage: python docs/build-guide/check.py [探す言葉を1行に1つ書いたファイル]        （build.py の後に動かす。Fabricにはつながない）
  数字      build.py が元のファイルと照らした数字（class="v"）のほかに、照らしていない数字が残っていないか
  名前      <code> の中の名前、ファイル、コマンドが、リポジトリにあるか
  参照先    「README の2章」の章があるか。画面どうしの移動先があるか
  外への線  開くだけで外のページを読まないか
  入れない  ID、メールアドレス、環境のURL、人の名前、ワークスペースの名前がないか
  見た目    色が、READMEの図（docs/readme/build_art.py）にあるものだけか。フォントが、Yu Gothic UIか
  AI用      agent-guide.md の順番、コマンド、できるもの、時間、合うはずの出力が、手順書とスクリプトと同じか。README.md のプロンプトが指す章と、用意するものが、agent-guide.md と同じか
  サインイン steps.py の signin が、狙いどおりに動くか（部品を偽物に差しかえる。本物のサインインも、通信もしない）
"""
import ast, builtins, contextlib, csv, html.parser, io, json, os, re, subprocess, sys, tempfile, types, uuid, zipfile
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BAD = []
rd = lambda *p: open(os.path.join(ROOT, *p), encoding="utf-8", errors="ignore").read()
files = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
if not files: files = sorted(os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for d, _, fs in os.walk(ROOT) for f in fs if not {".git", ".venv", "__pycache__"} & set(os.path.relpath(d, ROOT).split(os.sep)))   # Gitの外（ZIPを広げたときなど）
SRC = {f: rd(*f.split("/")) for f in files if not f.startswith("docs/build-guide/") and f.endswith((".md", ".py", ".sql", ".json", ".tmdl", ".csv", ".pbism", ".pbir", ".platform", ".ipynb"))}
for f in files:
    if f.endswith((".docx", ".pptx")): z = zipfile.ZipFile(os.path.join(ROOT, *f.split("/"))); SRC[f] = "\n".join(re.sub(r"<[^>]+>", "", re.sub(r"</(?:w|a):p>", "\n", z.read(n).decode("utf-8"))) for n in z.namelist() if re.search(r"(document|slides/slide\d+)\.xml$", n))
RUN = rd("docs", "build-guide", "README.md"); plain = lambda s: re.sub(r"[`*]", "", s).replace("−", "-"); ALL = plain("\n".join(SRC.values()) + RUN[RUN.index("### 4.1 "):RUN.index("## 5. ")]); SRC["docs/build-guide/README.md"] = RUN   # 数字と名前を照らすのは、4章（道具の動かし方、時間の目安、つまずいたとき）だけ
TOOLS = "\n".join(rd("docs", "build-guide", f) for f in ("steps.py", "notebook_cells.py"))
PAGE = rd("docs", "build-guide", "index.html"); BODY = PAGE[PAGE.index('<main id="stage">'):PAGE.index('<nav id="bar"')]


def bad(kind, where, what): BAD.append((kind, where, what))


class Reader(html.parser.HTMLParser):
    """画面ごとに、(種類, 文字, 移動先) を並べる。種類は v（照らした数字）、pre（コマンド）、code（名前）、text"""
    def __init__(s): super().__init__(); s.open, s.out, s.id = [], {}, None
    def handle_starttag(s, t, a):
        a = dict(a)
        if t in ("br", "img", "use", "path", "rect", "line", "circle", "col", "stop"): return
        s.open.append((t, (a.get("class") or "").split(), a.get("href")))
        if t == "section": s.id = a["id"]; s.out[s.id] = []
        if t in ("p", "li", "td", "th", "h2", "h3", "text", "figcaption", "pre", "div"): s.out.setdefault(s.id, []).append(("text", "\n", None)) if s.id else None
    def handle_endtag(s, t):
        i = max((i for i, o in enumerate(s.open) if o[0] == t), default=None)
        if i is not None: del s.open[i:]
    def handle_data(s, d):
        if not s.id or not d.strip(): return
        tags, cls = [o[0] for o in s.open], [c for o in s.open for c in o[1]]
        if {"copy", "back", "pg", "step", "crumb", "no"} & set(cls): return   # ボタン、ページと手順と章の番号
        s.out[s.id].append(("v" if "v" in cls else "out" if "out" in cls else "pre" if "pre" in tags else "code" if "code" in tags else "text", d, next((o[2] for o in reversed(s.open) if o[0] == "a"), None)))


r = Reader(); r.feed(BODY); SLIDES = r.out

# AIエージェント用の手順（agent-guide.md）も、1枚の画面として、下の検査に通す。コマンドは、手順書と同じ短い形に直しておく
AG = "agent-guide.md"; GUIDE = rd("docs", "build-guide", AG); PY = ".venv/Scripts/python.exe"; SIZE = int((re.search(r"約(\d+)KBです", GUIDE) or (0, 0))[1])   # 文書の始めに書いてある、この文書の大きさ（KB）
def short(c):
    c = c.strip().replace(PY + " -X utf8 ", "python ").replace(PY + " -m pip ", "pip ")
    return re.sub(r"^(check|measure)\.py(?= )", r"fabric/subsidiaries/build/\1.py", re.sub(r"^steps\.py(?= )", "python docs/build-guide/steps.py", c))
_no = "|".join(map(re.escape, re.findall(r"^#+ (\d+\.\d+) ", GUIDE, re.M))); SLIDES[AG] = []   # この文書の中の節の番号
for i, b in enumerate(re.split(r"^ *```(?:text)?\n", GUIDE, flags=re.M)):   # 偶数番は文、奇数番はコマンド
    if i % 2: SLIDES[AG] += [("pre", short(l), None) for l in b.splitlines() if l.strip()]
    else: SLIDES[AG] += [("code", short(x), None) if j % 2 else ("text", re.sub(r"\]\([^)]*\)|^#+ [\d.]+|^ *\d+\. |(?<![\d.])(?:%s)(?![\d.])" % _no, "", x, flags=re.M), None) for j, x in enumerate(b.split("`"))]

# ---------------------------------------------------------------- 数字
OWN = re.compile(r"手順\d+(?:から|〜|と)?(?:\d+)?|15の手順|質問[12](?!\d)|モデル[12](?!\d)|予備[1-4](?:、[1-4])*|案[12](?!\d)|（[1-3]）|^\d　|\d+(?:[.、]\d+)*章|の[1-3](?:に|、|$)|\d+回目|\d(?:つ|種類|段|行ずつ|回ずつ|枚ずつ|社分|画面|ページ|人が|回続けて|組)(?=\D|$)")   # この手順書の中の番号と、文の中の数え方
KNOWN = {"32 CU": "F32という名前の意味（32 CU）", "3.12": "この手順書で使うPython", "847 CU": "docs/workshop-design.md の「847 + 10 × 168」", "168 CU": "同じ所", "37 CU": "公式の課金の説明にある、見るだけの人の30日分", "（1433）": "SQL Serverのポート", "20KBまで": "GitHub Copilotが、1回に読む大きさ", "5個だけ": "plan_def.py が、ワークスペースの名前を書くファイル（「AI用」で数える）", "%dKB" % SIZE: "agent-guide.md の大きさ（「AI用」で見る）", "%.1fMB" % (len(PAGE.encode("utf-8")) / 1e6): "index.html の大きさ"}
seen = 0
for sid, xs in SLIDES.items():
    line = "".join("\x00" if k in ("v", "code", "pre", "out") else "" if h and re.fullmatch(r"#s\d+", h) and h[2:] == d.strip() else d for k, d, h in xs).replace("−", "-")
    for part in line.split("\n"):
        t = OWN.sub("\x01", re.sub("|".join(map(re.escape, KNOWN)), "\x01", part))
        for m in re.finditer(r"(?<![A-Za-z0-9_./\-])(\d[\d,]*(?:\.\d+)?)(\s?[^\W\d_]{0,2}|%)", t):
            seen += 1; n, u = m[1].rstrip(","), m[2].strip(); near = t[max(0, m.start() - 12):m.end() + 10].strip()
            if not any((n + x) in ALL for x in ((u, u[:1]) if u else ("",))): bad("数字", sid, "%s%s … %s" % (n, u, near.replace("\x00", "＿").replace("\x01", "＿")))

# ---------------------------------------------------------------- 名前、ファイル、コマンド
STEPS = {n for s, k in ((TOOLS, "OWN"), (SRC["fabric/subsidiaries/build/deploy.py"], "STEPS")) for n in re.findall(r'"(\w+)":', re.search(r"^%s = \{.*\}$" % k, s, re.M)[0])}
have = lambda name: any(f == name or f.endswith("/" + name) or f.startswith(name) or ("/" + name) in "/" + f for f in files) or os.path.exists(os.path.join(HERE, name)) or os.path.exists(os.path.join(ROOT, *name.split("/")))
funcs = {m: set(re.findall(r"^def (\w+)\(", SRC["fabric/subsidiaries/build/%s.py" % m], re.M)) for m in ("check", "measure")}; n_code = 0
PIP = {"azure-identity": "azure.identity", "pillow": "PIL"}
OUTSIDE = {".venv", "%LOCALAPPDATA%", ".IdentityService", "\\345\\244…", "python -m venv .venv", PY, "python", "py", "python --version", "py -3.12 -m venv .venv", "-X utf8", "git status", "git add", "git commit", "git push", "issuer", "401", "403", "AuthenticationRequiredError", "AADSTS", "AADSTS50020", "ItemDisplayNameAlreadyInUse", "CapacityNotActive", "IM002 … Data source name not found"}   # リポジトリの外のもの（Python、Git、Entra ID、Fabric、ODBC）の言葉
SAID = "計画シート を「%s」に戻しました" % re.search(r'"s2": "([^"]+)"', SRC["fabric/planning/reset.py"])[1]   # 次の3つは、スクリプトが文字をつないで出す文
LINES = (ALL + TOOLS).split("\n") + [SAID, "nb_sample_setup {} Completed", " ".join(re.findall(r'"(\w+)": "https://\S+/\.default"', SRC["fabric/tools/fabapi.py"])) + " OK"]
def said(c): w = [x for x in re.findall(r"[^\s…:,()\[\]]+", c) if not x.isdigit()]; return any(all(x in l for x in w) for l in LINES)   # 途中を「…」で省いた出力は、同じ行に、全部の語があるかを見る。数字は「AI用」で見る
for sid, xs in SLIDES.items():
    for k, d, h in xs:
        if k == "out" and any(w not in ALL for w in re.findall(r"[a-z]+(?: [a-z]+)*", d)): bad("名前", sid, "どのスクリプトも出さない文字: " + d)
        if k not in ("code", "pre"): continue
        n_code += 1
        if sid == AG and (d in OUTSIDE or d.startswith("#")): continue   # # で始まるのは、手順書の画面の印。「参照先」で見る
        if k == "pre" and d.startswith(("import ", "IDS = ")):   # ノートブックに貼る短い処理
            compile(d, sid, "exec")
            for x in re.findall(r"\bfa\.(\w+)", d):
                if not re.search(r"^%s = |^def %s\(" % (x, x), SRC["fabric/tools/fabapi.py"], re.M): bad("コマンド", sid, "fabapi.py に、%s がない" % x)
            for w in re.findall(r"/tmp/([\w-]+)|/(\w+\.csv)|(\w+),(\w+)\n|(\w+)@example", d):
                for x in filter(None, w):
                    if x not in ALL: bad("名前", sid, x)
            continue
        for c in d.split("\n") if k == "pre" else [d]:
            c = c.strip(); m = re.match(r"python (\S+\.py)((?: [\w-]+)*)", c)
            if not c: continue
            if not m: m = re.match(r"(fabric/\S+\.py)((?: [\w-]+)*)$", re.sub(r"^deploy\.py ", "fabric/subsidiaries/build/deploy.py ", c))
            if m:
                if not have(m[1]): bad("コマンド", sid, "ファイルがない: " + c)
                src = TOOLS if "build-guide" in m[1] else SRC.get(m[1], "")
                names = {"steps": STEPS, "deploy": STEPS, "check": funcs["check"], "measure": funcs["measure"] | {"button"}}.get(os.path.basename(m[1])[:-3])
                for a in m[2].split():
                    if a.strip("-") not in src or names and a not in names: bad("コマンド", sid, "%s に、%s という指定がない" % (m[1], a))
            elif c.startswith("pip install"):
                for p in c.split()[2:]:
                    if not re.search(r"(?:import|from) [\w, .]*\b%s" % re.escape(PIP.get(p, p)), "\n".join(SRC.values()) + TOOLS): bad("コマンド", sid, "どのスクリプトも使っていない部品: " + p)
            elif "〈" in c or c.startswith(("git clone", "$env:PYTHONUTF8")): pass
            elif re.match(r"(run|check|measure)[.(]", c):
                for a in re.findall(r'run\(([^)]*)\)', c):
                    for x in re.findall(r'"([^"]+)"', a):
                        if x not in STEPS: bad("コマンド", sid, "steps.py に、%s という手順がない" % x)
                for mod, fn in re.findall(r"(check|measure)\.(\w+)\(", c):
                    if fn not in funcs[mod]: bad("コマンド", sid, "%s.py に、%s という関数がない" % (mod, fn))
            elif c.startswith("python -c "):   # 1行のスクリプト。文法と、fabapi.py にある名前だけを使っているかを見る
                code = re.fullmatch(r'python -c "(.*)"', c)[1]; compile(code, "a-pc", "exec")
                for x in re.findall(r"\bf\.(\w+)", code):
                    if not re.search(r"^%s = |^def %s\(|, %s = |^%s, " % ((x,) * 4), SRC["fabric/tools/fabapi.py"], re.M): bad("コマンド", sid, "fabapi.py に、%s がない" % x)
            elif re.fullmatch(r"(mart|onto|dbo)\.\w+", c):
                a, b = c.split(".")
                if '"%s", "%s"' % (a, b) not in ALL and "dbo.%s" % b not in ALL: bad("名前", sid, "表がない: " + c)
            elif re.fullmatch(r"(\w+Error)(: .*)?", c):
                e, _, w = c.partition(": ")
                if not hasattr(builtins, e) or w.strip("' …") not in ALL: bad("名前", sid, c)
            elif re.fullmatch(r"[\w./-]+/|[\w./-]+\.(?:py|md|sql|csv|json|txt)", c):
                if not have(c) and c not in ALL and c not in TOOLS and re.sub(r"\d\d", "%02d", c) not in TOOLS: bad("名前", sid, "ファイルがない: " + c)
            elif plain(c) not in ALL and c not in TOOLS and re.sub(r"\s+", "", c.replace("…", "")) not in re.sub(r"\s+", "", ALL + TOOLS) and not (sid == AG and said(c)): bad("名前", sid, c[:110])

# ---------------------------------------------------------------- 参照先
heads = {f: set(re.findall(r"^#+ (\d+(?:\.\d+)?)[. ]", s, re.M)) for f, s in SRC.items() if f.endswith(".md")}; n_ref = 0
title_of = lambda s: [re.sub(r"[`*]", "", h).strip() for h in re.findall(r"^#+ (.+)$", s, re.M)]; slug = lambda h: re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-")   # slug は、GitHubが見出しに付ける印
for sid, xs in SLIDES.items():
    seq = "".join("\x02%s\x03" % d if k == "code" else d for k, d, h in xs)
    for f, rest in re.findall(r"\x02([\w./-]+\.md)\x03 ?の([\d.、〜章]+)", seq):
        for a in re.findall(r"\d+(?:\.\d+)?", rest):
            n_ref += 1
            if a not in heads.get(f, ()): bad("参照先", sid, "%s に、%s がない" % (f, a))
    for f, h in re.findall(r"\x02([\w./-]+\.md)\x03 ?の「([^」]+)」", seq):
        n_ref += 1
        if h not in title_of(SRC.get(f, "")): bad("参照先", sid, "%s に、「%s」という見出しがない" % (f, h))
ids = set(re.findall(r'<section class="[^"]*" id="([\w-]+)"', BODY)); used = set(re.findall(r'href="#([\w-]+)"', PAGE)) - {i for i in re.findall(r'<symbol id="([\w-]+)"', PAGE)} | set(re.findall(r"`#([\w-]+)`", GUIDE))
for u in used - ids: bad("参照先", "-", "移動先がない: #" + u)
app = re.findall(r'<section class="[^"]*" id="([\w-]+)" data-part="app"', BODY); main_part = BODY[:BODY.index('data-part="app"')]
for a in app:
    if 'href="#%s"' % a not in main_part: bad("参照先", a, "本編から移動できない付録")

# ---------------------------------------------------------------- 外への線、入れないもの
bare = re.sub(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", "data:", PAGE)
for m in re.findall(r'(?:src|xlink:href|action|poster|srcset)="(?!data:|#)([^"]*)"|url\((?!["\x27]?(?:#|data:))([^)]*)\)|(@import[^;]*)|(\bfetch\(|XMLHttpRequest|import\()', bare): bad("外への線", "-", "".join(m))
links = set(re.findall(r'https?://[^\s"\'<>)]+', bare))
for u in links:
    if not u.startswith(("https://learn.microsoft.com/en-us/", "https://www.microsoft.com/en-us/legal/", "http://www.w3.org/")): bad("入れない", "-", u)
own = "\n".join([bare] + [rd("docs", "build-guide", f) for f in os.listdir(HERE) if f.endswith((".py", ".js", ".css", ".md"))])
for w in set(re.findall(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", own, re.I)): bad("入れない", "ID", w)
for w in set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", own)):
    if not w.endswith("@example.com") and "Copilot" not in w: bad("入れない", "メールアドレス", w)
fab, bp = SRC["fabric/tools/fabapi.py"], SRC["fabric/planning/build_plan.py"]
secret = {w for s in (fab, bp, SRC["fabric/subsidiaries/build/plan_def.py"]) for w in re.findall(r'(?:TENANT|WORKSPACE|semanticModelWorkspaceName|workspaceName|connectionName)"?\s*[=:]\s*"\s*([^"]{4,})"', s) if "〈" not in w}   # 〈 〉 は、まだ値を入れていない印
import parts
people = [p["person_name"] for p in csv.DictReader(SRC["data/tables/dim_person.csv"].splitlines())]; authors = subprocess.run(["git", "log", "--format=%an%n%ae"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.split()
extra = [w.strip() for w in open(sys.argv[1], encoding="utf-8") if w.strip()] if len(sys.argv) > 1 else []
for kind, words in (("環境の名前", secret), ("架空の人の名前", people), ("作った人の名前", set(authors) - set(re.findall(r"\w+", parts.AUTHOR))), ("探す言葉", extra)):
    for w in words:
        if w.lower() in own.lower(): bad("入れない", kind, w)

# ---------------------------------------------------------------- 見た目
ART = {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b", SRC["docs/readme/build_art.py"])}; style = PAGE[PAGE.index("<style>"):PAGE.index("</style>")].replace("%23", "#"); art = re.sub(r"<symbol.*?</symbol>", "", BODY, flags=re.S)
hexes = {x.lower() for x in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", style + "".join(re.findall(r'(?:fill|stroke|style)="[^"]*"', art)))} | {"#%02x%02x%02x" % tuple(map(int, x)) for x in re.findall(r"rgb\((\d+) (\d+) (\d+)", style)}
for c in sorted(hexes):
    n = c[1:] if len(c) == 7 else "".join(2 * x for x in c[1:]); rgb = [int(n[i:i + 2], 16) for i in (0, 2, 4)]
    if "#" + n not in ART and max(rgb) - min(rgb) > 6: bad("見た目", "READMEの図にない色", c)   # 白、黒、グレーは使ってよい
for f in set(re.findall(r'font-family:\s*([^;}"]+|"[^"]+")', style)):
    if not f.strip().startswith('"Yu Gothic UI"'): bad("見た目", "フォント", f)
if re.search(r"backdrop-filter|text-shadow|blur\(", style): bad("見た目", "飾り", "すりガラス、光る文字、ぼかし")

# ---------------------------------------------------------------- Ontologyの定義（definitions/ と ontology_def.py を、1つずつ比べる）
sys.path.insert(0, os.path.join(ROOT, "fabric", "subsidiaries", "build")); import ontology_def as od
D = "fabric/subsidiaries/definitions/ont_sample_mgmt.Ontology/"; q = r"'?([^'\n]+?)'?$"; one = lambda p, s: re.search(p, s, re.M)[1]
for name, (tab, key, about, syn, props) in od.ENTITIES.items():
    t = SRC[D + "entities/%s.tmdl" % name]; head, *ps = re.split(r"^\tproperty ", t, flags=re.M)
    got = (one(r"^entity " + q, t), one(r"^\tbackingTable: " + q, t), one(r"^\tkeyProperty: " + q, t), re.findall(r"^\tsynonym " + q, head, re.M), [(p.split("\n")[0].strip("'"), one(r"valueColumn: \w+\.(\w+)", p), one(r"dataType: (\w+)", p), re.findall(r"synonym " + q, p, re.M)) for p in ps])
    if got != (name, tab, key, list(syn), [(p[0], p[1], p[2], list(p[4])) for p in props]): bad("定義", "要素", name)
    if name not in BODY or "onto.%s<" % tab not in BODY: bad("定義", "画面にない要素", name)
rel = re.findall(r"^entityRelationship '([^']+)'\n\tfromEntity: '([^']+)'\n\ttoEntity: '([^']+)'", SRC[D + "entityRelationships.tmdl"], re.M); n_ent = sum(f.startswith(D + "entities/") for f in files); n_rule = sum(f.startswith(D + "rules/") for f in files)
for n, a, b in rel:
    if n != "組織が載る帳票" and dict(od.RELATIONS)[n][:2] != (a, b) or n not in BODY: bad("定義", "関係", n)
for n in {f[len(D + "rules/"):-5] for f in files if f.startswith(D + "rules/")} ^ set(od.RULES): bad("定義", "ルール", n)
if "要素%d" % n_ent not in re.sub(r"<[^>]+>", "", BODY) or "関係%d" % len(rel) not in re.sub(r"<[^>]+>", "", BODY) or n_rule != len(od.RULES): bad("定義", "数", "%d %d %d" % (n_ent, len(rel), n_rule))
# ---------------------------------------------------------------- AIエージェント用の手順。手順書、スクリプト、時間の目安と、同じことを言っているか
import facts
N, title = facts.N, dict(re.findall(r'<section class="[^"]*" id="([\w-]+)"[^>]*aria-label="([^"]*)"', BODY)); part = lambda i: BODY[BODY.index('id="%s"' % i):].split("</section>")[0]
rows = re.findall(r"^\| (\d+) \| `(\w+\.py [^`]+)` \| (.*?) \| (.*?) \| (.*?) \|$", GUIDE, re.M)   # 4.1の表：手順、動かすもの、できるもの、時間、合うはずの出力
want = [(str(n), "measure.py files button" if w.startswith("始めの取り込み") else "steps.py " + " ".join(re.findall(r'"(\w+)"', w)), t) for n in sorted(facts.TOOK) if n > 2 for w, t in facts.TOOK[n]]
got = [(n, c, t) for n, c, _, t, _ in rows if not c.startswith("check.py")]
for x in set(want) ^ set(got) or ([] if want == got else ["並び方"]): bad("AI用", "4.1の表の順番、コマンド、時間", "README の4.2と違う: %s" % (x,))
made = set(re.findall(r'<code>([^<]+)</code></td>(?:(?!</tr>).)*<a href="#s(\d+)">', part("items")))
for x in made ^ {(w, n) for n, _, m, _, _ in rows for w in re.findall(r"`([^`]+)`", m) if w in dict(made)}: bad("AI用", "できるもの", "「作るもの」の一覧と、手順が違う: %s" % (x,))
passed = [re.search(r"(\d+)項目", SRC["data/README.md"])[1], re.search(r"(\d+)項目の数字を、正解と照らし合わせる", SRC["fabric/planning/README.md"])[1], *re.search(r"`check\.tables\(\); check\.start\(\)` が(\d+)行、手順15の `check\.end\(\)` が(\d+)行、`check\.start\(\)` が(\d+)行", RUN).groups()]
ms = SRC["fabric/subsidiaries/build/measure.py"]; wait = int(re.search(r"def until\(.*?limit=(\d+)", ms)[1]) * len(re.findall(r"\buntil\(", re.search(r"^def files\(.*?(?=^def )", ms, re.S | re.M)[0])) // 60   # measure.py files が、いちばん長く待つ時間（分）
defs = [f for f in files if "/変更の表.Plan/" in f]; n_src = sum(f.endswith("/source.json") for f in defs)   # plan_def.py が書くファイルと、その中でワークスペースの名前が入るもの
if re.findall(r"`(\d+) checks passed`", GUIDE) != passed: bad("AI用", "checks passed の数", "元は %s" % passed)
for w in ("`sql rows [(%d, %d, %d, 0, %d)]`" % tuple(N.seed[t] for t in ("account_list", "sub_allocation", "account_map", "kpi_adjust")), "`uploaded %d`" % (N.tables + N.raw), "`%s`" % SAID, "%d個のアイテム" % len(made), "作った%d個" % len(made), facts.TOTAL, "約%.1fMB" % (len(PAGE.encode("utf-8")) / 1e6), "表の%dの設定" % (part("tenant").count("<tr") - 1), "最大%d分" % wait, "書きかえた%d個と、「変更の表」の `source.json` の%d個だけです" % (len(set(re.findall(r"^\| `(\S+\.py)` \|", GUIDE, re.M))), n_src)):
    if w not in GUIDE: bad("AI用", "数字", "元のファイルから数えた文字がない: " + w)
if abs(len(GUIDE.encode("utf-8")) / 1024 - SIZE) > 1: bad("AI用", "始めに書いた大きさ", "今は約%.0fKB" % (len(GUIDE.encode("utf-8")) / 1024))
for l in (l.strip() for b in re.findall(r"^ *```text\n(.*?)^ *```$", GUIDE, re.M | re.S) for l in b.splitlines()):
    if l and l != "python -m venv .venv" and not l.startswith((PY + " -X utf8 ", PY + " -m pip ")): bad("AI用", "コマンドの形", l)
for t, i in re.findall(r"(?:\| |（)([^|（）`]+?) `#([\w-]+)`(?= \||）)", GUIDE):
    if t.split("（")[-1] != title.get(i): bad("AI用", "画面の題", "%s は「%s」" % (i, title.get(i)))
addr = {(k, "") for k in ("plans", "ontologies", "synapsenotebooks", "pipelines", "lakehouses")} | {("reports", re.search(r"pages/(p1_\w+)/page\.json", f)[1]) for f in files if re.search(r"(?:planning/report|照合とPL\.Report)/definition/pages/p1_\w+/page\.json$", f)}   # 画面を開いたときのアドレスの形。レポートは、始めのページの名前まで
for m in re.findall(r"`(\w+)/〈アイテムのID〉(?:/(\w+))?`", GUIDE):
    if m not in addr: bad("AI用", "アドレスの形", "知らない形: %s" % (m,))
for f, h in re.findall(r"\]\((?!https:)([^)#]+)#?([^)]*)\)", GUIDE):   # 同じリポジトリのファイルへのリンク
    q = os.path.normpath(os.path.join(HERE, f))
    if not os.path.exists(q) or h and h not in map(slug, title_of(open(q, encoding="utf-8").read())): bad("AI用", "リンク", f + "#" + h)
_, found, ask = SRC["README.md"].partition("\n### AIエージェントに頼む\n"); ask = re.split(r"^#{2,3} ", ask, flags=re.M)[0]   # README.md のプロンプト
chap = {n: (t, x) for n, t, x in re.findall(r"^## (\d+)\. (.+?)\n(.*?)(?=^## |\Z)", GUIDE, re.M | re.S)}; item = lambda x: len(re.findall(r"^\d\. ", x, re.M))   # この文書の章：番号 → (題, 中身)
for ok, what in (
        (found, "「AIエージェントに頼む」という見出しがない"),
        (all(n in chap for n in re.findall(r"(\d+)章", ask)) and all(chap[n][0] == t for n, t in re.findall(r"(\d+)章「([^」]+)」", ask) if n in chap), "指している章がないか、題が違う"),
        ({*re.findall(r"(\d+)章の終わりまで", ask)} == {max(chap, key=int)}, "最後の章の番号が違う"),
        (all("\n### %s " % n in GUIDE for n in re.findall(r"(\d+\.\d+)の表", ask)), "表のある節の番号が違う"),
        ({"もう一度動かす" in chap.get(n, ("", ""))[1] for n in re.findall(r"(\d+)章に「もう一度動かす」", ask)} == {True}, "「もう一度動かす」のある章が違う"),
        ({int(n) for n in re.findall(r"次の(\d)つを", ask)} == {item(chap["5"][1])}, "報告する数が、5章と違う"),
        (re.findall(r"^\| \d \| \*\*(.+?)\*\*", ask, re.M) == re.findall(r"^\| 始める前 \| \*\*(.+?)\*\*", GUIDE, re.M) != [], "先に用意するものが、2章と違う"),
        (re.search(r'"connectionName": "([^"]+)"', SRC["fabric/subsidiaries/build/plan_def.py"])[1] in ask, "接続の名前が、plan_def.py と違う")):
    if not ok: bad("AI用", "README.md のプロンプト", what)
py = ["docs/build-guide/steps.py", "data/generate/check_data.py"] + [f for f in files if re.fullmatch(r"fabric/(?:tools/fabapi|planning/\w+|subsidiaries/build/\w+)\.py", f)]; inst = set(re.search(r"-m pip install (.*)", GUIDE)[1].split())
tops = {n.split(".")[0] for f in py for x in ast.walk(ast.parse(rd(*f.split("/")))) for n in ([a.name for a in x.names] if isinstance(x, ast.Import) else [x.module] if isinstance(x, ast.ImportFrom) and x.module else [])}
for x in {{"azure": "azure-identity"}.get(t, t) for t in tops - set(sys.stdlib_module_names) - {os.path.basename(f)[:-3] for f in files} - {"notebookutils"}} - inst: bad("AI用", "部品の一覧", "pip install に足りない: " + x)

# ---------------------------------------------------------------- サインイン（steps.py の signin）
import steps; fa = steps.fa


def signin(refused=None, **notebook):
    """部品を偽物に差しかえて動かし、(出た行, 終了コード) を返す。refused の行き先だけ、トークンが取れない"""
    class Fake:
        def __init__(s, **k): s.silent = k.get("disable_automatic_authentication")
        def authenticate(s, scopes): return types.SimpleNamespace(serialize=lambda: "{}")
        def get_token(s, scope):
            if not s.silent or scope == fa.SCOPE.get(refused): raise RuntimeError("AADSTS65001 taro@example.com %s eyJ0.secret" % uuid.UUID(int=1))
            return types.SimpleNamespace(token="eyJ0.secret")
    with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, LOCALAPPDATA=d), mock.patch.multiple(steps.deploy, create=True, **{"_": None, **notebook}), contextlib.redirect_stdout(io.StringIO()) as out, \
         mock.patch.multiple(fa, _ready=True, RECORD=os.path.join(d, "record", "auth.json"), _cred=None, InteractiveBrowserCredential=Fake, AuthenticationRecord=types.SimpleNamespace(deserialize=json.loads), TokenCachePersistenceOptions=dict):
        try: steps.signin(); code = 0
        except SystemExit as e: code = e.code
        return out.getvalue().replace(d, "〈PCのフォルダー〉").splitlines(), code


_ok = [k + " OK" for k in fa.SCOPE]
for name, a, last, end in (("全部取れるとき", {}, _ok, 0), ("1つ取れないとき", {"refused": "sql"}, _ok[:3] + ["sql NG  RuntimeError: AADSTS65001 〈アドレス〉 〈ID〉 〈トークン〉"], 1), ("ノートブック", {"notebookutils": 1}, ["ノートブックでは要りません"], 0)):
    o, code = signin(**a)
    if o[-len(last):] != last or code != end or "〈PCのフォルダー〉" in "".join(o): bad("サインイン", name, "%s %s" % (code, o))
if "〈" in fa.WORKSPACE:   # 環境の値が印のままなら、サインインの前に止まり、足りない値を全部言うか
    try: steps.signin(); code = ""
    except SystemExit as e: code = str(e.code)
    for w in ("Fabricにつなぐ前に、止めました", *("fabric/%s の %s に、%s" % x[:3] for x in fa.VALUES)):
        if w not in code: bad("サインイン", "値を入れていないとき", "出ない文: " + w)
print("画面 %d、名前とコマンド %d、参照する章 %d、画面どうしの移動先 %d、外のリンク %d、文の中の数字 %d、Ontologyの要素 %d、関係 %d、ルール %d" % (len(ids), n_code, n_ref, len(used), len([u for u in links if "learn" in u]), seen, n_ent, len(rel), n_rule))
for b in BAD: print("%s  %s: %s" % b)
print("見つかった問題：%d" % len(BAD)); sys.exit(1 if BAD else 0)
