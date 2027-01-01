# -*- coding: utf-8 -*-
"""手順書に書く事実を、リポジトリから取り出す。

数字と名前は、次のどちらかの形で画面に出す。
  v(値)               定義やデータから、その場で数えたもの、読んだもの
  S("24〜46秒")       READMEや設計書に書いてある数字。その文字が元のファイルになければ、作るのを止める
どちらも <span class="v"> で囲む。check.py は、囲まれていない数字を一覧にして、見落としを見つける。
"""
import csv, importlib, json, os, re, sys, types

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = {"S": "fabric/subsidiaries/README.md", "P": "fabric/planning/README.md", "D": "docs/workshop-design.md", "T": "data/README.md", "RUN": "docs/build-guide/README.md"}   # RUN: 手順の道具の動かし方と、時間の目安
_text, used = {}, []


def text(path):
    if path not in _text: _text[path] = open(os.path.join(ROOT, *path.split("/")), encoding="utf-8").read()
    return _text[path]


def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def v(x): return '<span class="v">%s</span>' % esc(x)
def num(x, d=0): return v("{:,.{}f}".format(x, d))


def X(path, literal, show=None):
    """literal がファイル path にあることを確かめて、show（なければ literal）を返す"""
    plain = lambda s: re.sub(r"[`*]", "", s)
    if literal not in text(path) and plain(literal) not in plain(text(path)): raise SystemExit("元のファイルにない文字です: %r in %s" % (literal, path))
    used.append((path, literal)); return v(show if show is not None else literal)


def doc_table(path, after):
    """文書の、after という行の後の、始めの表。[[見出し], [マス, …], …]。文書の文を、そのまま画面に出すときに使う"""
    s = text(path)
    if s.count("\n%s\n" % after) != 1: raise SystemExit("元のファイルにない行です: %r in %s" % (after, path))
    used.append((path, after)); lines = re.search(r"(?:^\|.*\n?)+", s.split("\n%s\n" % after)[1], re.M)[0].splitlines(); return [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines if not re.fullmatch(r"[|\s:-]+", l)]


def _source(key): return lambda literal, show=None: X(FILES[key], literal, show)
S, P, D, T = (_source(k) for k in "SPDT"); RUN = _source("RUN")

# ---------- definitions, read from the scripts that write them ----------
for d in ("fabric/subsidiaries/build", "fabric/planning", "fabric/tools"): sys.path.insert(0, os.path.join(ROOT, *d.split("/")))
os.environ.setdefault("LOCALAPPDATA", HERE)
ontology, model2, report2, plan2, plan1 = (importlib.import_module(m) for m in ("ontology_def", "model_def", "report_def", "plan_def", "build_plan"))
scene = json.loads(text("data/scene.json")); EVAL = json.loads(text("fabric/subsidiaries/eval/questions.json"))   # EVAL: Ontologyの練習問題と正解
HOLD_MD = "fabric/subsidiaries/eval/holdout/README.md"; HOLD_Q = json.loads(text("fabric/subsidiaries/eval/holdout/questions.json"))["questions"]   # 答えの正しさを測る試験問題。定義を直すのには使わない


def table(name, folder="tables"): return list(csv.DictReader(open(os.path.join(ROOT, "data", folder, name + ".csv"), encoding="utf-8")))
def count(folder): return len([f for f in os.listdir(os.path.join(ROOT, "data", folder)) if f.endswith(".csv")])


ENT, REL, RULES = ontology.ENTITIES, dict(ontology.RELATIONS), ontology.RULES
REL["組織が載る帳票"] = ("組織", "帳票", "この組織が載る帳票", "org_report", "org_id / report_id", "org / report", "org_id / report_id")
N = types.SimpleNamespace(
    entities=len(ENT), relations=len(REL), rules=len(RULES), props=sum(len(e[4]) for e in ENT.values()), syn_entity=sum(len(e[3]) for e in ENT.values()), syn_prop=sum(len(p[4]) for e in ENT.values() for p in e[4]),
    m2_tables=len(model2.TABLES), m2_measures=sum(map(len, model2.MEASURES.values())), m2_rel=len(model2.RELATIONSHIPS), m2_lake=sum(t[0] == "lakehouse" for t in model2.TABLES.values()), m2_sql=sum(t[0] == "sqldb" for t in model2.TABLES.values()),
    r2_pages=len(report2.PAGES), r2_visuals=sum(len(p[2]) for p in report2.PAGES), tables=count("tables"), raw=count("raw"), lines=len(table("fact_cost_lines")), yen=sum(int(r["amount_jpy"]) for r in table("fact_cost_lines")))
M1 = {}
for _f in sorted(os.listdir(os.path.join(ROOT, "fabric", "planning", "model", "definition", "tables"))):
    _s = text("fabric/planning/model/definition/tables/" + _f)
    M1[_f[:-5]] = types.SimpleNamespace(name=re.search(r"^table (.*)$", _s, re.M)[1].strip("'"), measures=len(re.findall(r"^\tmeasure ", _s, re.M)), columns=re.findall(r"^\tcolumn (.*)$", _s, re.M), about=(re.search(r"^/// (.*)$", _s, re.M) or [0, ""])[1])
N.m1_tables, N.m1_measures, N.m1_rel = len(M1), sum(t.measures for t in M1.values()), len(re.findall(r"^relationship ", text("fabric/planning/model/definition/relationships.tmdl"), re.M))
SHEETS = {s.name: s for s in plan1.sheets()}; N.sheets, N.linked = len(SHEETS), len(set(re.findall(r'\blink\("[^"]+", "([^"]+)"', text("fabric/planning/build_plan.py"))))   # 全社のシートにつなぐ枚数
SEED = text("fabric/subsidiaries/sql/02_seed.sql")
N.seed = {t: len(re.findall(r"^\(N'", SEED.split("INSERT INTO dbo." + t)[1].split("GO")[0], re.M)) for t in ("account_list", "sub_allocation", "account_map", "kpi_adjust")}
N.org_map = len(re.findall(r"\(N'(?:HQ|BU)\d\d', N'", text("fabric/subsidiaries/sql/04_org_map.sql")))


# ---------- tables of the lakehouse: run the cells of nb_sample_setup without Fabric and count what they save ----------
def lake_tables():
    src = text("fabric/subsidiaries/definitions/nb_sample_setup.Notebook/notebook-content.py")
    parts = re.split(r"^# (METADATA|CELL|MARKDOWN|PARAMETERS CELL) \*{20}\n", src, flags=re.M)[1:]; cells = [b for k, b in zip(parts[::2], parts[1::2]) if k == "CELL"]
    for m, o in (("deltalake", types.SimpleNamespace(DeltaTable=None, write_deltalake=None)), ("pyodbc", types.SimpleNamespace(Error=Exception))):
        try: importlib.import_module(m)
        except ImportError: sys.modules[m] = o
    saved, env = {}, {"state": "tables", "notebookutils": types.SimpleNamespace(credentials=types.SimpleNamespace(getToken=lambda a: ""))}
    data = os.path.join(ROOT, "data").replace("\\", "/"); out, sys.stdout = sys.stdout, open(os.devnull, "w", encoding="utf-8")
    try:
        for i, c in enumerate(cells[:4]):   # imports and helpers, 30 tables, tables for the screens, tables for the ontology
            exec(compile(c.replace("/lakehouse/default/Files", data), "cell", "exec"), env)
            if not i:
                env["save"] = lambda df, schema, name, columns=None: saved.__setitem__((schema, name), len(df)) or len(df)
                env["requests"] = types.SimpleNamespace(post=lambda *a, **k: types.SimpleNamespace(status_code=200))
    finally: sys.stdout.close(); sys.stdout = out
    return saved


LAKE = lake_tables()
LOAD = ("registered_pl", "recon", "load_log")   # the three tables that nb_sample_load writes into mart
assert all('"mart", "%s"' % t in text("fabric/subsidiaries/definitions/nb_sample_load.Notebook/notebook-content.py") for t in LOAD)
N.dbo, N.mart, N.onto = sum(k[0] == "dbo" for k in LAKE), sum(k[0] == "mart" for k in LAKE) + len(LOAD), sum(k[0] == "onto" for k in LAKE)


# ---------- 時間の目安（docs/build-guide/README.md の4.2の表）。画面には、同じ文字で出す。agent-guide.md の表と同じかは、check.py が見る ----------
def secs(t):
    """「約2分20秒」「3分〜4分」「約1分、長いと3分」を、秒にする。幅は、まん中"""
    ks = [int(m[1] or 0) * 60 + int(m[2] or 0) for m in (re.fullmatch(r"(?:(\d+)分)?(?:(\d+)秒)?", x) for x in t.split("、")[0].replace("約", "").split("〜"))]; return sum(ks) / len(ks)


TOOK = {}   # 手順の番号 → 動かすものごとの、時間の目安
for _n, _w, _t in re.findall(r"^\| (\d+) \| (.+?) \| (.+?) \|$", text(FILES["RUN"]).split("### 4.2 ")[1].split("### 4.3 ")[0], re.M): TOOK.setdefault(int(_n), []).append((_w, _t))
assert set(TOOK) == {1, *range(3, 16)}, sorted(TOOK)
def took(n, word=""): return [t for w, t in TOOK[n] if word in w]
TOTAL = "処理だけで20分あまり、画面の操作も入れて70分以上"; X(FILES["RUN"], TOTAL); assert 20 < sum(secs(t) for n in TOOK if n > 2 for _, t in TOOK[n]) / 60 < 24   # 手順3から15の合計が、「20分あまり」であること


if __name__ == "__main__": print(vars(N)); print(LAKE); print({n: took(n) for n in TOOK}, TOTAL)
