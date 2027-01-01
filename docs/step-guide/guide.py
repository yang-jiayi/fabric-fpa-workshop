# -*- coding: utf-8 -*-
"""手順のJSONと写真を読み、形を確かめる。組ごとに違う数字の表（card）は、data/ から作る。

JSONの形は README.md の2章。まちがいは load() が全部まとめて返すので、1回で直せる。
"""
import csv, functools, glob, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
# （まとまり、[（章のid、短い名前、名前）]）。左の一覧と、前へ／次へは、この順番
GROUPS = [
    ("はじめに", [("intro", "はじめに", "")]),
    ("当日の操作", [("s2", "セッション2", "間接部門コストの入力と承認"), ("s3", "セッション3", "全社の見込みと、来年度の予算"), ("s4", "セッション4", "照合とPL、変更への対応"), ("s5", "セッション5", "理由と影響をたどる")]),
    ("画面での作り方", [("make-plan", "計画シート", "入力と承認の画面を作る"), ("make-forecast", "月次見込みと案の比較", "計算とつながりを作る"), ("make-budget", "来年度の予算", "計画を集め、目標に合わせる画面を作る"), ("make-table", "変更の表", "経営管理が直せる表を作る"), ("make-load", "ファイルの取り込み", "決まった場所から読み、表に入れる"), ("make-report", "レポート", "様式と計算式を変える"), ("make-ontology", "Ontology", "質問に答える仕組みを作る")]),
    ("始めの状態に戻す", [("reset", "始めの状態に戻す", "")]),
    ("困ったときと、言葉", [("help", "困ったときと、言葉", "")])]
CHAPTERS = {c[0]: dict(short=c[1], long=c[2], group=g) for g, cs in GROUPS for c in cs}
ROLES = ("担当者", "経営管理", "進行役", "全員", "作る人"); QUESTIONS = ("①", "②", "③", "④"); TEAMS = (1, 2, 3, 4, 5); TOKENS = ("部門", "拠点", "子会社")
PAGE = {"id", "chapter", "order", "title", "role", "questions", "edition", "teams", "goal", "before", "steps", "tables", "result", "facilitator"}
STEP = {"do", "short", "copy", "card", "shot", "check", "note", "facilitator", "edition", "teams", "tables"}
SHOT = {"file", "alt", "box", "crop", "mask", "answer", "team"}; TABLE = {"title", "head", "rows", "edition", "note"}


def files():
    """リポジトリのファイル。Gitの外（ZIPを広げたときなど）では、フォルダーの中の全部"""
    r = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    return r or sorted(os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for d, ds, fs in os.walk(ROOT) for f in fs if not {".git", ".venv", "__pycache__"} & set(os.path.relpath(d, ROOT).split(os.sep)))


def text(path): return open(os.path.join(ROOT, *path.split("/")), encoding="utf-8").read()
def table(name): return list(csv.DictReader(open(os.path.join(ROOT, "data", "tables", name + ".csv"), encoding="utf-8-sig")))


class Copy(str):
    """表の中の、コピーできる値。コピーするときは、数字のカンマを取る（画面には、カンマなしで入れるため）"""
    @property
    def value(self): return self.replace(",", "") if re.fullmatch(r"[\d,.]+", self) else str(self)


# ---------------------------------------------------------------- 組の担当と、組ごとの数字
ASSIGN = {int(n): dict(zip(TOKENS, (a.strip(), b.strip(), c.strip()))) for n, a, b, c in re.findall(r"^\| ([1-5]) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$", text("docs/workshop-design.md").split("### 1.4 ")[1].split("### 1.5 ")[0], re.M)}
assert tuple(sorted(ASSIGN)) == TEAMS, "docs/workshop-design.md の1.4から、組の担当を読めません"
team_of = lambda kind, name: next((t for t, a in ASSIGN.items() if a[kind] == name), None)
month = lambda s: "%d月" % int(s[5:7]); mil = lambda s: "{:,.1f}".format(int(s) / 1e6); sign = lambda x: "{:+,.1f}".format(x).replace("-", "−")


def _hq():
    return [(team_of("部門", r["org_name"]), r) for r in table("input_card_hq") if team_of("部門", r["org_name"])]


@functools.lru_cache(None)
def card(name):
    """{"title", "head", "rows": [(組, [マス])], "note"}。マスが Copy なら、コピーのボタンが付く"""
    scene = json.loads(text("data/scene.json")); first = scene["first_try"][0]   # 組4の修繕費は、始めに多めに入れて、差し戻しを受ける
    returned = lambda t, r: t == 4 and r["account_name"] == "修繕費"
    if name == "hq-input":
        return dict(title="入れる数字", head=["科目", "月", "今の見込み", "入れる数字"], rows=[(t, [r["account_name"], month(r["month"]), mil(r["previous_forecast"]), Copy("%.1f" % (int(r["previous_forecast"]) / 1e6 + first) if returned(t, r) else mil(r["new_forecast"]))]) for t, r in _hq()], note="単位は百万円です。")
    if name == "hq-reason":
        return dict(title="入れる理由", head=["科目", "増減の理由"], rows=list({(t, r["account_name"]): (t, [r["account_name"], Copy(r["reason"].split("（")[0] if returned(t, r) else r["reason"])]) for t, r in _hq()}.values()), note="")
    if name == "hq-wrong":
        return dict(title="わざと入れる、千円単位の数字", head=["科目", "月", "入れる数字"], rows=[(t, [r["account_name"], month(r["month"]), Copy("{:,}".format(int(r["new_forecast"]) // 1000))]) for t, r in {t: (t, r) for t, r in reversed(_hq())}.values()][::-1], note="範囲を超えるので、数字は変わりません。")
    if name == "hq-return":
        return dict(title="直す数字と理由（組4）", head=["科目", "月", "始めに入れた数字", "直した数字", "増減の理由"], rows=[(t, [r["account_name"], month(r["month"]), "%.1f" % (int(r["previous_forecast"]) / 1e6 + first), Copy(mil(r["new_forecast"])), Copy(r["reason"])]) for t, r in _hq() if returned(t, r)], note="")
    if name == "site-input":
        out = []
        for r in table("input_card_site"):
            n = lambda a, b, f: Copy(f(b)) if a != b else f(b) + "（変えない）"; i = lambda s: "{:,}".format(int(s)); p = lambda s: "%.1f" % (100 * float(s))
            out.append((team_of("拠点", r["org_name"]), [month(r["month"]), n(r["headcount_previous"], r["headcount_new"], i), n(r["experienced_hires_previous"], r["experienced_hires_new"], i), n(r["utilization_previous"], r["utilization_new"], p)]))
        return dict(title="入れる数字", head=["月", "要員数", "中途採用", "稼働率（%）"], rows=out, note="「変えない」と書いてあるマスは、そのままにします。")
    if name == "site-check":
        return dict(title="答え合わせ", head=["拠点", "1〜3月の利益の合計"], rows=[(team_of("拠点", s[0]), [s[0], "{:,} → {:,}".format(s[2], s[3])]) for s in scene["site_change"]], note="単位は百万円です。")
    if name in ("budget-input", "budget-reason", "budget-check"):   # 来年度の予算。拠点ごとの要員数と稼働率
        rows = [(team_of("拠点", r["org_name"]), r) for r in table("input_card_budget")]; pc = lambda s: "%.1f" % (100 * float(s)); i = lambda s: "{:,}".format(int(float(s))); same = lambda a, b, f: Copy(f(b)) if a != b else f(b) + "（変えない）"
        if name == "budget-reason": return dict(title="入れる理由", head=["拠点", "理由"], rows=[(t, [r["org_name"], Copy(r["reason"])]) for t, r in rows], note="")
        if name == "budget-check": return dict(title="答え合わせ", head=["拠点", "来年度の利益", "目標"], rows=[(t, [r["org_name"], "%s → %s" % (i(r["profit_first_mil"]), i(r["profit_new_mil"])), i(r["target_profit_mil"])]) for t, r in rows], note="単位は百万円です。")
        return dict(title="入れる数字（来年度）", head=["項目", "今の案", "入れる数字"], rows=[(t, x) for t, r in rows for x in (["要員数", i(r["headcount_first"]), same(r["headcount_first"], r["headcount_new"], i)], ["稼働率（%）", pc(r["utilization_first"]), same(r["utilization_first"], r["utilization_new"], pc)])], note="")
    if name == "kpi-adjust":
        n = lambda s: "%g" % float(s)
        return dict(title="直すFTE（組5）", head=["子会社", "報告の値", "数え方", "調整後の値", "調整の理由"], rows=[(5, [r["org_name"], n(r["reported_value"]), r["definition"]] + ([Copy(n(r["adjusted_value_answer"])), Copy(r["reason_answer"])] if r["reported_value"] != r["adjusted_value_answer"] else [n(r["reported_value"]) + "（変えない）", ""])) for r in table("kpi_adjust")], note="FTEは、働く時間で換算した人数です。外注の人は含めません。")
    if name == "diff-reason":
        return dict(title="入れる理由", head=["科目", "差", "理由", "理由の種類"], rows=[(team_of("子会社", r[0]), [r[1], sign(r[4]), Copy(r[5]), r[6]]) for r in scene["recon"] if r[1] != "営業利益"], note="差は、見込みから連結会計の数字を引いた金額です（百万円）。")
    if name == "allocation":
        al = table("sub_allocation"); new = {(r["org_id"], r["segment_id"]): r["allocation_rate"] for r in al if r["version"] == "変更後"}; pc = lambda s: "%.0f" % (100 * float(s))
        return dict(title="入れる配賦率", head=["事業・BU", "今の率", "直した後の率"], rows=[(team_of("子会社", r["org_name"]), [r["segment_name"], pc(r["allocation_rate"]) + "%", Copy(pc(new[r["org_id"], r["segment_id"]])) if new[r["org_id"], r["segment_id"]] != r["allocation_rate"] else pc(r["allocation_rate"]) + "%（変えない）"]) for r in al if r["version"] == "変更前"], note="3つを足すと、100%になります。")
    if name == "allocation-check":
        got = re.findall(r"^\| (\S+社) \| ([^|]+／[^|]+) \| ([\d.／]+) \| ([\d.／]+) \| ([\d.]+) \|$", text("fabric/subsidiaries/README.md"), re.M); assert len(got) == 4, "fabric/subsidiaries/README.md から、配賦率を直した後の利益を読めません"
        return dict(title="答え合わせ（営業利益、百万円）", head=["事業・BU", "直す前", "直した後"], rows=[(team_of("子会社", n), [s.strip(), a, b]) for n, ss, aa, bb, t in got for s, a, b in zip(ss.split("／") + ["合計"], aa.split("／") + [t], bb.split("／") + [t])], note="会社の合計は変わりません。")
    if name == "account-map":
        return dict(title="入れる科目（組5）", head=["コード", "現地の科目名", "共通の科目"], rows=[(5, [r["local_account"], r["local_account_name"], Copy(r["account_name_answer"])]) for r in table("new_company_account_map") if not r["account_id_at_start"]], note="")
    raise KeyError(name)


CARDS = ("hq-input", "hq-reason", "hq-wrong", "hq-return", "site-input", "site-check", "budget-input", "budget-reason", "budget-check", "kpi-adjust", "diff-reason", "allocation", "allocation-check", "account-map")


# ---------------------------------------------------------------- 手順のJSON
def many(x): return x if isinstance(x, list) else [x] if x else []


def load(steps=None, shots=None, known=()):
    """（ページの一覧, 直す所の一覧）。known は、JSONのほかにあるページのid（固定のページ）"""
    from PIL import Image
    steps, shots = steps or os.path.join(HERE, "steps"), shots or os.path.join(HERE, "shots"); pages, bad = [], []
    say = lambda who, what: bad.append((who, what))
    for f in sorted(glob.glob(os.path.join(steps, "**", "*.json"), recursive=True)):
        n = os.path.basename(f)
        try: d = json.load(open(f, encoding="utf-8-sig"))
        except ValueError as e: say(n, "JSONとして読めません: %s" % e); continue
        for p in d if isinstance(d, list) else [d]:
            who = p.get("id", n)
            for k in set(p) - PAGE: say(who, "知らない項目: %s" % k)
            for k in ("id", "chapter", "title", "role", "steps"):
                if not p.get(k): say(who, "%s がありません" % k)
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", who): say(who, "id は、小文字の英数字と - だけにします")
            if p.get("chapter") not in CHAPTERS: say(who, "知らない章: %s" % p.get("chapter")); continue
            if p.get("edition", "both") not in ("both", "facilitator"): say(who, "edition は both か facilitator です")
            for r in many(p.get("role")):
                if r not in ROLES: say(who, "知らない役割: %s" % r)
            for q in many(p.get("questions")):
                if q not in QUESTIONS: say(who, "知らない問いの番号: %s" % q)
            for i, s in enumerate(p.get("steps") or [], 1):
                w = "%s の %d" % (who, i)
                for k in set(s) - STEP: say(w, "知らない項目: %s" % k)
                if not s.get("do"): say(w, "do がありません")
                if s.get("short") and len(s["short"]) > 18: say(w, "short が長すぎます（%d文字）: %s" % (len(s["short"]), s["short"]))
                if s.get("card") and s["card"] not in CARDS: say(w, "知らない card: %s" % s["card"])
                if s.get("edition", "both") not in ("both", "facilitator"): say(w, "edition は both か facilitator です")
                for t in many(s.get("teams")):
                    if t not in TEAMS: say(w, "知らない組: %s" % t)
                h = s.get("shot")
                if not h: continue
                for k in set(h) - SHOT: say(w, "写真の知らない項目: %s" % k)
                path = os.path.join(shots, *str(h.get("file", "")).split("/"))
                if not h.get("alt"): say(w, "写真の説明（alt）がありません")
                if not os.path.isfile(path): say(w, "写真がありません: %s" % h.get("file")); h["missing"] = True; continue
                h["path"] = path; h["size"] = W, H = Image.open(path).size; c = h.get("crop") or [0, 0, W, H]
                inside = lambda b, o: len(b) == 4 and min(b[2:]) > 0 and b[0] >= o[0] - 1 and b[1] >= o[1] - 1 and b[0] + b[2] <= o[0] + o[2] + 1 and b[1] + b[3] <= o[1] + o[3] + 1
                if not inside(c, [0, 0, W, H]): say(w, "crop が写真（%d×%d）からはみ出します: %s" % (W, H, c)); h["crop"] = None; c = [0, 0, W, H]
                for k in ("box", "mask", "answer"):
                    if h.get(k) and not isinstance(h[k][0], list): h[k] = [h[k]]   # 1つだけなら、かっこを1つ省いてもよい
                    for b in h.get(k) or []:
                        if not inside(b, c if k == "box" else [0, 0, W, H]): say(w, "%s が%sからはみ出します: %s" % (k, "crop" if k == "box" else "写真", b))
            for t in (p.get("tables") or []) + [t for s in p.get("steps") or [] for t in s.get("tables") or []]:
                for k in set(t) - TABLE: say(who, "表の知らない項目: %s" % k)
                if any(len(r) != len(t.get("head") or r) for r in t.get("rows") or []): say(who, "表の列の数がそろいません: %s" % t.get("title"))
            pages.append(p)
    ids = [p["id"] for p in pages if p.get("id")] + list(known)
    for i in {i for i in ids if ids.count(i) > 1}: say(i, "同じidのページが、2つ以上あります")
    steps_of = {p["id"]: len(p.get("steps") or []) for p in pages}
    for p in pages:
        for a in re.findall(r"\]\(#([\w-]+)\)", json.dumps(p, ensure_ascii=False)):
            m = re.fullmatch(r"(.+)-(\d+)", a)
            if a not in ids and not (m and m[1] in steps_of and int(m[2]) <= steps_of[m[1]]): say(p["id"], "移動先がありません: #%s" % a)
        for t in set(re.findall(r"\{([^{}]*)\}", json.dumps([[s.get(k) for k in ("do", "check", "note", "facilitator")] for s in p.get("steps") or []] + [p.get("goal"), p.get("before"), p.get("result")], ensure_ascii=False))) - set(TOKENS): say(p["id"], "知らない {%s}" % t)
    where = list(CHAPTERS); pages.sort(key=lambda p: (where.index(p["chapter"]), p.get("order", 999), p["id"]))
    return pages, bad


def missing(pages):
    """写真のない手順の一覧"""
    return [(p["id"], i, s.get("short") or s.get("do", "")[:40], (s.get("shot") or {}).get("file", "")) for p in pages for i, s in enumerate(p.get("steps") or [], 1) if not s.get("shot") or s["shot"].get("missing")]


if __name__ == "__main__":
    for n in CARDS: c = card(n); print("##", n, c["title"], c["head"]); [print("  組%s" % t, x) for t, x in c["rows"]]
