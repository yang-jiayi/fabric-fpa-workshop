# -*- coding: utf-8 -*-
"""docs/build-guide/index.html を作る。画像、CSS、JavaScriptを中に入れた、1つのファイルになる。

usage: python docs/build-guide/build.py        （要るもの：Python 3.12、pandas、pyarrow、requests、xxhash、pillow）
画面の中身は slides_1_start.py から slides_5_appendix.py、事実の取り出しは facts.py、部品は parts.py、見た目は style.css と look.py（画面ごとの色とアイコン）、動きは app.js
"""
import collections, json, os, re

import facts, look, parts
from parts import CLOTH, GLOW, ICONS, RIBBON, TILE, esc, png, sprite, weave, width

for m in ("slides_1_start", "slides_2_build", "slides_3_ontology", "slides_4_after", "slides_5_appendix"): __import__(m)   # 読むと、parts.SLIDES に画面が並ぶ

TITLE = "Fabric Planning Workshop 環境の構築手順"
SHORT = {"はじめに": "はじめに", "1": "全体像", "2": "準備", "3": "土台", "4": "計画シート", "5": "照合とPL", "6": "変更の表", "7": "Ontology", "8": "戻す", "9": "今後の展開", "10": "開く前に", "付録": "付録"}


def used_by(s, links):
    """付録の見出しに出す「使う画面」。1行に入らないときは、名前の切れ目で2行に分ける"""
    plain = lambda t: re.sub(r"<[^>]+>", "", t); icons = look.ICON[s["id"]].split(); back = '<button type="button" class="back">前の画面に戻る</button>'
    room = 1840 - 68 - width(plain(s["title"]), 42, 700) - sum(max(60, width(ICONS[i], 20) + 24) + 10 for i in icons) - 3 * 28 - 240   # 240：ボタンと余白
    if not links: return back
    a = ['<a href="#%s">%s</a>' % x for x in links]; w = [width(plain(t), 21) + 21 for _, t in links]; w[0] += width("使う画面：", 21); k = len(a)
    if sum(w) > room: k = min(range(1, len(a)), key=lambda i: max(sum(w[:i]), sum(w[i:])))
    return "<span>使う画面：%s</span>%s" % ("<br>".join("　".join(x) for x in (a[:k], a[k:]) if x), back)


def header(s, side, tone):
    """見出しの布の帯：手順の番号、札、題、処理の時間、アイコン"""
    no = '<b class="no" aria-hidden="true">%s</b>' % s["step"] if s["step"] else ""; tag = '<span class="step">手順%s</span><span>%s</span>' % (s["step"], s["chapter"]) if s["step"] else '<span class="chap">%s</span>' % s["chapter"]
    tiles = "".join("<span>%s<b>%s</b></span>" % (TILE(i), ICONS[i]) for i in look.ICON[s["id"]].split())
    return '<header class="cloth">%s%s<div class="ttl"><div class="crumb">%s</div><h2>%s</h2></div><div class="head-side">%s</div>%s</header>' % (CLOTH(GLOW(tone, 88, 40, 34, 80, .72), RIBBON(tone)), no, tag, s["title"], side, '<div class="tiles">%s</div>' % tiles if tiles else "")


def main():
    S = parts.SLIDES; ids = [s["id"] for s in S]; assert len(set(ids)) == len(ids), [i for i, n in collections.Counter(ids).items() if n > 1]
    assert set(look.ICON) | {"cover"} == set(ids), set(look.ICON) ^ set(ids)
    n_main = sum(s["part"] == "main" for s in S); refs = collections.defaultdict(list)
    for s in S:
        for h in dict.fromkeys(re.findall(r'href="#([\w-]+)"', s["body"] + s["side"])):
            if h.startswith(("ic-", "ribbon-")): continue
            if h not in ids: raise SystemExit("行き先のない移動: #%s（%s）" % (h, s["id"]))
            if s["part"] == "main": refs[h].append(s)
    short = lambda s: "手順%s" % s["step"] if s["step"] else s["title"].split("：")[0]
    html, fit = [], os.path.join(facts.HERE, "fit.json"); scale = json.load(open(fit, encoding="utf-8")) if os.path.exists(fit) else {}
    for i, s in enumerate(S):
        side, app, tone = s["side"], s["part"] == "app", look.tone(s["id"], s["chapter"])
        if app:
            side = used_by(s, [(r["id"], short(r)) for r in list({short(r): r for r in reversed(refs[s["id"]])}.values())[::-1][:3]])
        page = "%d / %d" % (i + 1, n_main) if not app else "付録 %d / %d" % (i - n_main + 1, len(S) - n_main)
        cover = s["cls"] == "cover"; foot = '<div class="foot"><span>%s</span><span class="pg">%s</span></div>' % ("元：" + parts.md(s["src"]) if s["src"] else "", page)
        html.append('<section class="slide %s t-%s" id="%s" data-part="%s" data-chapter="%s"%s aria-label="%s"%s>%s<div class="body%s">%s</div>%s</section>' % (
            s["cls"] or ("app" if app else "main"), tone, s["id"], s["part"], esc(s["chapter"]), ' data-step="手順%s"' % s["step"] if s["step"] else "", esc(re.sub(r"<[^>]+>", "", s["title"])), ' style="--k:%g"' % scale[s["id"]] if scale.get(s["id"], 1) != 1 else "", "" if cover else header(s, side, tone), " cloth" if cover else "", s["body"], foot))
    chapters = list(dict.fromkeys(s["chapter"] for s in S)); first = {c: next(s["id"] for s in S if s["chapter"] == c) for c in chapters}; key = lambda c: c.split("　")[0]
    where = "".join('<a class="t-%s" href="#%s" data-chapter="%s"><i><b></b></i>%s</a>' % (look.CHAPTER[key(c)], first[c], esc(c), SHORT[key(c)]) for c in chapters)
    kind = lambda s: "app" if s["part"] == "app" else "step" if s["step"] else "main"
    toc = "".join('<section class="t-%s"><h4>%s</h4>%s</section>' % (look.CHAPTER[key(c)], c, "".join('<a href="#%s" data-kind="%s"><span class="page">%s</span><span>%s</span></a>' % (s["id"], kind(s), i + 1 if s["part"] == "main" else "付%d" % (i - n_main + 1), ("手順%s　" % s["step"] if s["step"] else "") + s["title"]) for i, s in enumerate(S) if s["chapter"] == c)) for c in chapters)
    read = lambda f: open(os.path.join(facts.HERE, f), encoding="utf-8").read()
    page = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta name="author" content="%s">
<title>%s</title>
<link rel="icon" href="%s">
<style>
%s</style>
<script>document.documentElement.classList.add("js")</script>
</head>
<body>
%s
<main id="stage">
%s
<nav id="bar" class="cloth" aria-label="画面の移動"><button type="button" id="open-toc" title="M キー">目次</button><div id="where">%s</div><div class="nav"><button type="button" id="prev" aria-label="前の画面" title="← キー">前へ</button><span id="page"></span><button type="button" id="next" aria-label="次の画面" title="→ キー">次へ</button></div></nav>
</main>
<dialog id="toc" aria-label="目次"><div class="top cloth"><b>目次</b><button type="button" data-kind="all" aria-pressed="true">すべて</button><button type="button" data-kind="step" aria-pressed="false">手順だけ</button><button type="button" data-kind="app" aria-pressed="false">付録だけ</button><input id="find" type="search" placeholder="題名で探す" aria-label="題名で探す"><button type="button" class="x">閉じる</button></div><div class="list"><div class="in">%s</div><p class="none" hidden>見つかりません</p></div></dialog>
<dialog id="lb" aria-label="写真"><div class="top"><span class="cap"></span><span><button type="button" id="lb-size">元の大きさ／全体</button><button type="button" id="lb-x">閉じる（Esc）</button></span></div><div class="all"><span class="pic"><img alt="" src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="></span></div></dialog>
<div id="say" aria-live="polite"></div>
<script>
%s</script>
</body>
</html>
""" % (esc(parts.AUTHOR), TITLE, png("fabric.png"), read("style.css").replace("WEAVE", weave()), sprite(), "\n".join(html), where, toc, read("app.js"))
    out = os.path.join(facts.HERE, "index.html"); open(out, "w", encoding="utf-8", newline="\n").write(page)
    print("本編 %d枚、付録 %d枚、写真 %d枚、%.1f MB、元のファイルと照らした文字 %d" % (n_main, len(S) - n_main, len(parts.shots), os.path.getsize(out) / 1e6, len(facts.used)))


if __name__ == "__main__": main()
