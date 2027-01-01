# -*- coding: utf-8 -*-
"""Score the answers of the ontology agent.

usage: python fabric/subsidiaries/eval/score.py answers.jsonl [more.jsonl ...] [--name test1] [--review review.json] [--quiet]
answers.jsonl: one line per answer, {"id": "A1", "run": 1, "answer": "...", "seconds": 23.4, "steps": "..."}. "steps" is the text of "Reasoning" (the queries) and is optional.
review.json: what was decided after reading the answer (by somebody who knows the business), {"test1": {"A1#1": {"ok": false, "cause": "...", "note": "..."}}}. It wins over the script.
The first key is the --name.

The script checks: every fact of questions.json is in the answer, and the words in "avoid" are not.
It also lists the numbers that are neither in the tables of the ontology nor a simple sum or difference of the facts. They need a look: they may be made up.
With --name, the result is written to results/<name>.json, without identifiers of the environment.
"""
import argparse, itertools, json, os, re, sys, unicodedata
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
NONE = r"いいえ|見られません|対象ではありません|対象外|同じ|一致して|ていません|ていない|いません|ありません|ございません|ないため|ないので|ない。|ないです|なし|見つかりません|見つからな|見当たりません|存在しません|存在しない|含まれていません|含まれていない|含まれません|登録されていません|登録されていない|登録がな|記録されていません|記録がな|確認できません|確認できない|取得できません|持っていません|0件|お答えできません|回答できません|わかりません|確定できません|計算できません|出せません|判断できません|分かりません|特定できません|該当するデータはな|データがな|not available|no data|not found|does not|isn't|not in the"
UNITS = r"の?(?:名|人|件|科目|種類|種|個|つ|部門|社|帳票|組織|行|拠点|箇所|か所|レポート|本|\)|あり|です|でし|$|\n|。|、)"


def norm(s):
    s = unicodedata.normalize("NFKC", s or "").replace("−", "-").replace("–", "-").replace("**", "").replace("△", "-").replace("▲", "-")
    s = re.sub(r"(\d{4}-\d{2}-\d{2})[t ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?: ?utc|z)?", r"\1", s.lower())   # a day written with a time
    return re.sub(r"[ \u3000]+", "", re.sub(r"\s*\t\s*", "|", s))


def numbers(s):
    """Every number of the text, amounts in millions of yen where another unit is written."""
    s = norm(s); found = []
    def big(m):
        found.append(float(m[1].replace(",", "")) * 100 + (float(m[2].replace(",", "")) / 100 if m[2] else 0)); return " "
    s = re.sub(r"(\d[\d,]*(?:\.\d+)?)億(?:(\d[\d,]*)万)?円", big, s)
    s = re.sub(r"\d{4}-\d{1,2}(?:-\d{1,2})?|\d{4}/\d{1,2}/\d{1,2}|\d{4}年(?:\d{1,2}月(?:\d{1,2}日)?|度)?|\d{1,2}月(?:\d{1,2}日)?|fy\d\d|\d{1,2}:\d\d(?::\d\d)?", " ", s)
    s = re.sub(r"(?<![a-z0-9])(?:hq|bu|st|sb|rp|ch|psn|s)\d+(?:-\d+)?", " ", s)
    for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", s):
        v = float(m[0].replace(",", "").rstrip(".") or 0); found.append(v / 1e6 if v >= 1e7 else v)
    return found


def has_date(s, iso):
    y, m, d = map(int, iso.split("-")); s = norm(s)
    month = ["", "january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"][m]
    return any(re.search(p, s) for p in (r"%d-0?%d-0?%d(?!\d)" % (y, m, d), r"%d/0?%d/0?%d(?!\d)" % (y, m, d), r"(?<!\d)0?%d月0?%d日" % (m, d), r"(?<!\d)0?%d/0?%d(?!\d)" % (m, d), r"%s\.?%d(?!\d)" % (month[:3] + "(?:" + month[3:] + ")?", d)))


def missing(q, answer):
    s, have, out = norm(answer), {round(v, 2) for v in numbers(answer)}, []
    for f in q["facts"]:
        if f["kind"] == "number": ok = any(round(float(v), 2) in have for v in f["any"])
        elif f["kind"] == "count": ok = any(re.search(r"(?<![\d.,])%s%s" % (v, UNITS), s) or re.search(r"[|:]%s(?=[|\n]|$)" % v, s) for v in f["any"])
        elif f["kind"] == "date": ok = any(has_date(answer, v) for v in f["any"])
        elif f["kind"] == "nothing": ok = bool(re.search(NONE, s))
        else: ok = any(norm(v) in s for v in f["any"])
        if not ok: out.append((f["what"] + " " if f["what"] else "") + "/".join(f["any"]))
    return out


def known_numbers():
    import local_tables
    k = set()
    for df in local_tables.onto().values():
        for c in df.columns:
            if str(df[c].dtype).startswith(("float", "int")): k |= {round(abs(float(v)), 2) for v in df[c].dropna()} | {round(abs(float(v)) * 100, 1) for v in df[c].dropna() if abs(float(v)) <= 1}
    return k


def look(q, answer, known):
    """Numbers that need a look."""
    fact = [float(v) for f in q["facts"] if f["kind"] == "number" for v in f["any"]]
    near = set(known) | {round(v, 2) for v in fact} | {round(v, 2) for v in numbers(q["question"])} | {float(v) for f in q["facts"] if f["kind"] == "count" for v in f["any"]}
    for n in (2, 3): near |= {round(abs(sum(c)), 1) for c in itertools.combinations([z for v in fact for z in (v, -v)], n)}
    return sorted({round(v, 2) for v in numbers(answer) if v > 12 and round(v, 2) not in near and round(v, 1) not in near})


def clean(s):
    for pat, to in ((r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}|(?<![0-9a-fA-F])[0-9a-fA-F]{32}(?![0-9a-fA-F])", "<id>"), (r"(?:https://)?[A-Za-z0-9.-]+\.(?:kusto|datawarehouse|database)\.[a-z.]+", "<server>"), (r"\s*(?:Conversation|Request) ID: ?<id>", "")): s = re.sub(pat, to, s or "")
    return s.strip()


def score(answers, review=None):
    book = {q["id"]: q for q in json.load(open(os.path.join(HERE, "questions.json"), encoding="utf-8"))["questions"]}; known, out = known_numbers(), []
    for a in answers:
        a = dict(a, answer=clean(a["answer"]))   # the ids of the conversation are not numbers of the data
        q = book[a["id"]]; m = missing(q, a["answer"]); bad = [w for w in q["avoid"] if norm(w) in norm(a["answer"])]; r = (review or {}).get("%s#%s" % (a["id"], a["run"]))
        out.append(dict(id=a["id"], run=a["run"], set=q["set"], seconds=a.get("seconds"), ok=r["ok"] if r else not m and not bad, by="人が読んだ" if r else "スクリプト", missing=m, avoid=bad, look=look(q, a["answer"], known),
                        cause=(r or {}).get("cause", ""), note=(r or {}).get("note", ""), answer=a["answer"], steps=clean(a.get("steps", ""))))
        if out[-1]["ok"]: out[-1]["steps"] = ""  # the searches are kept only for the wrong answers
    return out


def table(res):
    fields = json.load(open(os.path.join(HERE, "questions.json"), encoding="utf-8"))["fields"]; sets = [s for s in ("練習用", "確認用") if any(r["set"] == s for r in res)]
    t = ["| 分野 | %s | 合計 | 正答率 |" % " | ".join(sets), "|---|" + "---:|" * (len(sets) + 2)]
    cell = lambda x: "%d／%d" % (sum(r["ok"] for r in x), len(x)) if x else "―"
    for f, n in list(fields.items()) + [("", "全部")]:
        x = [r for r in res if r["id"][0].lower() == f or not f]
        if x: t.append("| %s | %s | %s | %.0f%% |" % ((f + "　" if f else "") + n, " | ".join(cell([r for r in x if r["set"] == s]) for s in sets), cell(x), 100 * sum(r["ok"] for r in x) / len(x)))
    return "\n".join(t)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); p = argparse.ArgumentParser(); p.add_argument("answers", nargs="+"); p.add_argument("--name"); p.add_argument("--review"); p.add_argument("--quiet", action="store_true"); g = p.parse_args()
    rows = sorted((json.loads(x) for f in g.answers for x in open(f, encoding="utf-8") if x.strip()), key=lambda r: (r["id"][0], int(r["id"][1:]), r["run"]))
    res = score(rows, json.load(open(g.review, encoding="utf-8")).get(g.name) if g.review else None)
    print(table(res)); by = defaultdict(list)
    for r in res: by[r["id"]].append("○" if r["ok"] else "×")
    print(" ".join("%s:%s" % (i, "".join(v)) for i, v in sorted(by.items())))
    for r in res:
        if not g.quiet and (not r["ok"] or r["look"] or r["avoid"]): print("%s#%s %s %s missing=%s avoid=%s look=%s %s" % (r["id"], r["run"], "○" if r["ok"] else "×", r["by"], r["missing"], r["avoid"], r["look"], r["cause"]))
    if g.name:
        os.makedirs(os.path.join(HERE, "results"), exist_ok=True); json.dump(res, open(os.path.join(HERE, "results", g.name + ".json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); print("results/%s.json" % g.name, len(res))
