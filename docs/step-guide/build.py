# -*- coding: utf-8 -*-
"""手順のJSONと写真から、参加者用と進行役用の、2つのHTMLを作る。どちらも1つのファイルだけで開ける。

usage: python docs/step-guide/build.py                                     （要るもの：Python 3.12、pillow）
       python docs/step-guide/build.py --steps <JSONのフォルダー> --shots <写真のフォルダー> --out <出力先>     （書きかけのものを見るとき）
参加者用に入れないもの（edition が facilitator のもの、facilitator の文、answer で隠した所）は、ここで落とす。隠すのではなく、ファイルに入れない。
"""
import argparse, base64, hashlib, io, os, re, tempfile

import art, fixed, guide
from guide import ASSIGN, CHAPTERS, GROUPS, HERE, TEAMS, TOKENS, Copy, card, many

AUTHOR = "Jiayi Yang, Swarm Data SE"   # 始めの画面に入れる、作った人の名前
EDITIONS = {"participant": ("workshop-step-guide.html", "参加者用"), "facilitator": ("workshop-step-guide-facilitator.html", "進行役用")}
CACHE = os.path.join(tempfile.gettempdir(), "sample-step-guide-cache")


def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def inline(s, here=()):
    """**強調**、`名前`、[文](#ページ)、{部門} {拠点} {子会社}、行を変える所（\\n）。「」の中は、画面で探す言葉なので太くする"""
    s = esc(s).replace("\n", "<br>"); s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s); s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[([^\]]+)\]\(#([\w-]+)\)", lambda m: '<a href="#%s">%s</a>' % (m[2], m[1]) if m[2] in here or re.sub(r"-\d+$", "", m[2]) in here else m[1], s)
    s = re.sub(r"「([^」]*)」", r'<span class="ui">「\1」</span>', s)
    return re.sub(r"\{(%s)\}" % "|".join(TOKENS), lambda m: '<span class="tk"><i data-t="0">担当の%s</i>%s</span>' % (m[1], "".join('<i data-t="%d">%s%s</i>' % (t, esc(ASSIGN[t][m[1]]), "部門" if m[1] == "部門" else "") for t in TEAMS)), s)


def chip(show, value=None, block=False): return '<button type="button" class="chip%s%s" data-copy="%s"><span>%s</span><i>コピー</i></button>' % (" long" if block else "", " lines" if "\n" in show else " nw" if len(show) < 13 else "", esc(value if value is not None else show), esc(show))
def cell(c, h="", first=False):
    """h は列の名前。狭い画面で縦に並べるときに出す。短い言葉と、左の列の会社や部門の名前は、途中で折らない"""
    if isinstance(c, Copy): return '<td data-h="%s">%s</td>' % (esc(h), chip(c, c.value))
    return '<td data-h="%s"%s>%s</td>' % (esc(h), ' class="r"' if re.fullmatch(r"[+−-]?[\d,.]+%?", str(c)) else ' class="nw"' if len(str(c)) < 5 else ' class="nm"' if first and len(str(c)) < 9 else "", esc(c))


def card_html(name):
    c = card(name); several = len({t for t, _ in c["rows"]}) > 1; wide = len(c["head"]) > 1 and (any(len(str(x)) > 14 for _, r in c["rows"] for x in r) or sum(any(isinstance(r[i], Copy) for _, r in c["rows"]) for i in range(len(c["head"]))) > 1)
    return '<div class="card"><p class="ct">%s%s</p><div class="scroll"><table class="teams%s"><thead><tr>%s%s</tr></thead><tbody>%s</tbody></table></div>%s%s</div>' % (
        esc(c["title"]), '<small class="pick">上で組を選ぶと、その組の行だけになります</small>' if several else "", " stack" if wide else "", '<th class="tc">組</th>' if several else "", "".join('<th%s>%s</th>' % (' class="nm"' if len(h) < 7 else "", esc(h)) for h in c["head"]),
        "".join('<tr%s>%s%s</tr>' % (' data-team="%d"' % t if several else "", '<td class="tc">組%d</td>' % t if several else "", "".join(cell(x, h, not i) for i, (x, h) in enumerate(zip(r, c["head"])))) for t, r in c["rows"]),
        '<p class="none">この組は、入れる数字がありません。</p>' if several else "", "<p class='cn'>%s</p>" % esc(c["note"]) if c["note"] else "")


def table_html(t, here):
    head = t.get("head") or []; plain = lambda x: re.sub(r"\[([^\]]+)\]\([^)]*\)|[*`]", r"\1", str(x)); wide = len(head) > 2 and any(len(plain(x)) > 14 for r in t.get("rows") or [] for x in r)
    slim = {i for i in range(len(head)) if wide and all(len(plain(r[i])) < 10 for r in t.get("rows") or [] if i < len(r))}   # 短い言葉だけの列は、折らない
    cells = lambda r: "".join('<td data-h="%s"%s>%s</td>' % (esc(head[i]) if i < len(head) else "", ' class="r"' if re.fullmatch(r"[+−-]?[\d,.]+%?", str(c)) else ' class="nm"' if i in slim or not i and len(plain(c)) < 9 else "", ("<div>%s</div>" if wide else "%s") % inline(str(c), here)) for i, c in enumerate(r))
    return '<div class="card">%s<div class="scroll"><table%s>%s<tbody>%s</tbody></table></div>%s</div>' % ('<p class="ct">%s</p>' % inline(t["title"], here) if t.get("title") else "", ' class="stack"' if wide else "", "<thead><tr>%s</tr></thead>" % "".join('<th%s>%s</th>' % (' class="nm"' if len(plain(h)) < 7 else "", inline(h, here)) for h in t["head"]) if t.get("head") else "", "".join("<tr>%s</tr>" % cells(r) for r in t.get("rows") or []), "<p class='cn'>%s</p>" % inline(t["note"], here) if t.get("note") else "")


# ---------------------------------------------------------------- 写真
def picture(h, edition):
    """切り抜き、隠す所を塗り、WebPにする。(data URI, 幅, 高さ)"""
    from PIL import Image, ImageDraw
    hide = [tuple(b) for b in (h.get("mask") or []) + ((h.get("answer") or []) if edition == "participant" else [])]; src = open(h["path"], "rb").read(); c = h.get("crop")
    key = hashlib.sha256(src + repr((c, hide, "webp82")).encode()).hexdigest(); f = os.path.join(CACHE, key)
    if not os.path.exists(f):
        im = Image.open(io.BytesIO(src)).convert("RGB"); d = ImageDraw.Draw(im)
        for x, y, w, z in hide: d.rectangle((x, y, x + w - 1, y + z - 1), fill="#D6D6D6")
        im = im.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])) if c else im; o = io.BytesIO(); im.save(o, "WEBP", quality=82, method=5); os.makedirs(CACHE, exist_ok=True); open(f, "wb").write(o.getvalue())
    return "data:image/webp;base64," + base64.b64encode(open(f, "rb").read()).decode(), (c[2] if c else h["size"][0]), (c[3] if c else h["size"][1])


def shot_html(h, edition, label):
    if not h or h.get("missing"): return '<p class="todo">写真は準備中です。%s</p>' % ("（%s）" % esc(h["file"]) if h and edition == "facilitator" else "")
    uri, w, z = picture(h, edition); W, H = h["size"]; c = h.get("crop") or [0, 0, W, H]; pc = lambda a, b: "%.3f%%" % (100 * a / b)
    marks = "".join('<span class="mark" style="--l:%s;--t:%s;--w:%s;--h:%s"></span>' % (pc(b[0] - c[0], w), pc(b[1] - c[1], z), pc(b[2], w), pc(b[3], z)) for b in h.get("box") or [])
    where = '<svg class="where" viewBox="-20 -20 %d %d" role="img" aria-label="画面の中の、写真の場所"><rect width="%d" height="%d" class="a"/><rect x="%d" y="%d" width="%d" height="%d" class="b"/></svg>' % (W + 40, H + 40, W, H, c[0], c[1], c[2], c[3]) if h.get("crop") and c[2] * c[3] < .8 * W * H else ""
    # 狭い画面と、切り抜いていない広い写真では、枠のまわりだけを、読める大きさで出す。その中心。押すと、全体が出る
    bs = h.get("box") or []; span = [min(b[0] for b in bs), min(b[1] for b in bs), max(b[0] + b[2] for b in bs), max(b[1] + b[3] for b in bs)] if bs else None
    broad = bool(span) and w > 1300 and span[2] - span[0] < 1050 and span[3] - span[1] < 560
    def mid(names, s, W1, H1):
        """見せる場所の中心。枠が入りきらないときは、左と上をそろえる（行や表の名前が、左と上にあるため）"""
        x, y = s[0] + min(s[2] - s[0], W1) / 2, s[1] + min(s[3] - s[1], H1) / 2; return "--%s:%.4f;--%s:%.4f;" % (names[0], (x - c[0]) / w, names[1], (y - c[1]) / z)
    small = (440, 330); far = bool(span) and (span[2] - span[0] > small[0] or span[3] - span[1] > small[1])   # 狭い画面で、枠が全部は入らない
    focus = mid(("cx", "cy"), span, 880, 560) + mid(("px", "py"), [bs[0][0], bs[0][1], bs[0][0] + bs[0][2], bs[0][1] + bs[0][3]] if far else span, *small) if span else ""
    more = ["写真は、組%d（%s）の例です。" % (h["team"], "%s部門、%s、%s" % tuple(ASSIGN[h["team"]][k] for k in TOKENS))] if h.get("team") else []
    if edition == "participant" and any(b[0] < c[0] + w and c[0] < b[0] + b[2] and b[1] < c[1] + z and c[1] < b[1] + b[3] for b in h.get("answer") or []): more.append("結果の数字は、灰色で隠しています。")
    if broad: more.append("写真を押すと、画面の全体が出ます。")
    if far: more.append(("far", ("枠は、ほかにもあります。" if len(bs) > 1 else "") + ("" if broad else "写真を押すと、全体が出ます。")))
    item, name, sheet = art.screen(h["file"]) or ("", "画面", "")
    return '<figure class="win%s" style="--W:%dpx;--r:%.4f"><p class="cap"><i>%s</i><b>%s</b>%s</p><button type="button" class="zoom%s" style="%s--W:%dpx;--r:%.4f" aria-label="写真を大きくする：%s"><span class="in"><img src="%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async">%s</span></button><figcaption>%s<span>%s%s</span></figcaption></figure>' % (" wide" if broad else "", w, w / z, art.icon(item), esc(name), "<span>%s</span>" % esc(sheet) if sheet else "", (" near" if span else "") + (" broad" if broad else ""), focus, w, w / z, esc(label), uri, w, z, esc(h["alt"]), marks, where, esc(h["alt"]), "".join('<small%s>%s</small>' % ((' class="far"', esc(m[1])) if isinstance(m, tuple) else ("", esc(m))) for m in more if m[-1]))


# ---------------------------------------------------------------- ページ
def keep(x, edition): return edition == "facilitator" or x.get("edition", "both") == "both"
def tagbox(kind, name, s): return '<div class="tagbox %s"><b>%s</b><div>%s</div></div>' % (kind, name, s)


def step_html(p, i, s, edition, here):
    fac = edition == "facilitator"; first = re.split(r"[。、]", re.sub(r"\[([^\]]+)\]\([^)]*\)|[*`]", r"\1", s["do"]))[0]; short = s.get("short") or (first[:16] + "…" if len(first) > 17 else first)
    copies = "".join(chip(c, block=len(c) > 24) for c in many(s.get("copy")))
    return '<li class="step" id="%s-%d" data-short="%s"%s><span class="n">%d</span><div class="b">%s<p class="do">%s</p>%s%s%s%s%s%s%s%s</div></li>' % (
        p["id"], i, esc(re.sub(r"\{(\w+)\}", r"担当の\1", short)), ' data-teams="%s"' % " ".join(map(str, s["teams"])) if s.get("teams") else "", i, "<h3>%s</h3>" % inline(s["short"], here) if s.get("short") else "", inline(s["do"], here),
        '<p class="only">この操作は、%sだけが行います。</p>' % "、".join("組%d" % t for t in s["teams"]) if s.get("teams") and s["teams"] != p.get("teams") else "",
        '<div class="copy">%s</div>' % copies if copies else "", card_html(s["card"]) if s.get("card") else "", "".join(table_html(t, here) for t in s.get("tables") or [] if keep(t, edition)), shot_html(s.get("shot"), edition, "%s %d" % (p["title"], i)),
        tagbox("check", "確かめること", inline(s["check"], here)) if s.get("check") else "", tagbox("note", "メモ", inline(s["note"], here)) if s.get("note") else "", tagbox("fac", "進行役", inline(s["facilitator"], here)) if fac and s.get("facilitator") else "")


def page_html(p, edition, here, after=None):
    ch = CHAPTERS[p["chapter"]]; roles = many(p.get("role")); fac = edition == "facilitator"; teams = p.get("teams")
    tags = "".join('<span class="role %s">%s</span>' % (fixed.ROLE_CLASS[r], r) for r in roles) + "".join('<a class="q" href="#questions">問い%s</a>' % q for q in p.get("questions") or []) + ('<span class="tm">%s</span>' % ("組%d〜%d" % (teams[0], teams[-1]) if len(teams) > 1 and teams == list(range(teams[0], teams[-1] + 1)) else "、".join("組%d" % t for t in teams)) if teams else "") + ('<span class="tm fo">進行役用だけ</span>' if p.get("edition") == "facilitator" else "")
    num, used = art.NUMBER.get(p["chapter"]), art.uses(p); wrap = '<header class="ph ribbon%s">' % (" hero" if p.get("jump") else "")
    # 左に、セッションの番号か、使うもののアイコン。右に、使うもの（番号がないときは、2つ目から）
    left = '<span class="no" aria-hidden="true"><b>%d</b></span>' % num if num else '<span class="no">%s</span>' % art.tile(used[0]); side = "".join(art.tile(i) for i in (used if num else used[1:])[:3])
    if p.get("jump"): left, side = art.spark() + art.orbit() + '<p class="logos"><svg role="img" aria-label="Microsoft"><use href="#i-microsoft"/></svg><svg aria-hidden="true"><use href="#i-fabric"/></svg><b>Microsoft Fabric</b></p><p class="big">Fabric Planning<br>Workshop</p>', ""
    crumb = "%s<b>%s</b>%s" % (esc(ch["group"]) + "　" if ch["group"] != ch["short"] else "", esc(ch["short"]), "　<span>%s</span>" % esc(ch["long"]) if ch["long"] else "")
    head = wrap + left + '<p class="crumb">%s</p><button type="button" class="print">印刷</button><h1>%s</h1>%s%s%s%s%s' % (crumb, inline(p["title"]), '<p class="tags">%s</p>' % tags if tags else "", '<p class="uses">%s</p>' % side if side else "", '<p class="goal">%s</p>' % inline(p["goal"], here) if p.get("goal") else "", '<p class="before"><b>始める前</b><span>%s</span></p>' % inline(p["before"], here) if p.get("before") else "", '<p class="author">%s</p><p class="jump">%s</p>' % (esc(AUTHOR), p["jump"]) if p.get("jump") else "")
    if roles == ["進行役"] and not fac: head += '<p class="watch">進行役が、画面を映して見せる操作です。参加者の操作はありません。</p>'
    if teams: head += '<p class="other" hidden></p>'
    head += "</header>"
    if p.get("html"): body = p["html"]
    else:
        ss = [s for s in p["steps"] if keep(s, edition)]
        lis = [step_html(p, i, s, edition, here) for i, s in enumerate(ss, 1)]; ts = [table_html(t, here) for t in p.get("tables") or [] if keep(t, edition)]; end = "".join("<b>%s</b><div>%s</div>" % (k, inline(t, here)) for k, t in [("終わったとき", p.get("result"))] + ([after] if after else []) if t); end = '<div class="result">%s</div>' % end if end else ""
        if ts: ts[-1] = '<div class="tail">%s%s</div>' % (ts[-1], end)   # 印刷で「終わったとき」だけが次の紙に残らないように、すぐ前のものと一緒にする
        else: lis[-1] = lis[-1][:-5] + end + "</li>"
        body = (tagbox("fac", "進行役", inline(p["facilitator"], here)) if fac and p.get("facilitator") else "") + '<ol class="steps">%s</ol>' % "".join(lis) + "".join(ts)
    return '<article class="page" id="%s" data-chapter="%s" data-c="%s" data-role="%s"%s>%s%s</article>' % (p["id"], p["chapter"], art.COLOR[p["chapter"]], " ".join(roles), ' data-teams="%s"' % " ".join(map(str, teams)) if teams else "", head, body)


def nav_html(pages):
    out = ""
    for g, cs in GROUPS:
        block = ""
        for c, short, long in cs:
            ps = [p for p in pages if p["chapter"] == c]
            if ps: block += '<details class="ch" data-ch="%s" data-c="%s"><summary>%s<b>%s</b>%s</summary><ul>%s</ul></details>' % (c, art.COLOR[c], '<i class="t" data-n="%d"></i>' % art.NUMBER[c] if c in art.NUMBER else '<i class="t">%s</i>' % art.icon(art.USES[c][0]), esc(short), "<span>%s</span>" % esc(long) if long else "", "".join('<li data-role="%s"%s><a href="#%s"><span>%s</span>%s</a></li>' % (" ".join(many(p.get("role"))), ' data-teams="%s"' % " ".join(map(str, p["teams"])) if p.get("teams") else "", p["id"], esc(re.sub(r"[{}*`]", "", p["title"])), "<em>%s</em>" % "".join('<i class="role %s">%s</i>' % (fixed.ROLE_CLASS[r], r) for r in many(p.get("role"))) if p.get("role") else "") for p in ps))
        if block: out += ('<p class="grp">%s</p>' % g if len(cs) > 1 else "") + block
    return out


def build(edition, steps):
    steps = [p for p in steps if keep(p, edition)]; order = list(CHAPTERS)
    pages = sorted(fixed.pages(edition, steps) + steps, key=lambda p: order.index(p["chapter"]))   # 同じ章の中は、固定のページ、手順の順
    if "signin" in {p["id"] for p in pages}: s = next(p for p in pages if p["id"] == "signin"); pages.remove(s); pages.insert(2, s)   # 役割の次
    last = {p["chapter"]: p["id"] for p in pages}; here = {p["id"] for p in pages}; roles = [r for r in guide.ROLES if any(r in many(p.get("role")) for p in pages) and r != "全員"]; rd = lambda f: open(os.path.join(HERE, f), encoding="utf-8").read(); name = "Fabric Planning Workshop 操作手順"
    return """<!doctype html>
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
</head>
<body class="%s">
%s
<a class="skip" href="#main">本文へ</a>
<header id="top"><button type="button" id="menu" aria-expanded="false" aria-controls="side">目次</button><a class="brand" href="#home"><span class="logos"><svg class="ms" role="img" aria-label="Microsoft"><use href="#i-microsoft"/></svg><svg class="fb" role="img" aria-label="Microsoft Fabric"><use href="#i-fabric"/></svg></span><b>Fabric Planning Workshop <span>操作手順</span></b></a><span class="ed">%s</span><div id="team" role="group" aria-label="あなたの組"><span>あなたの組</span><button type="button" data-t="" aria-pressed="true">全部</button>%s</div><button type="button" id="ask">探す<kbd>/</kbd></button></header>
<div id="wrap">
<nav id="side" aria-label="手順の一覧"><div class="tools"><input type="search" id="filter" placeholder="題名で絞る" aria-label="題名で絞る"><div class="by" role="group" aria-label="役割で絞る"><button type="button" data-role="" aria-pressed="true">すべて</button>%s</div></div><div class="list">%s<p class="none" hidden>見つかりません</p></div></nav>
<main id="main" tabindex="-1">
%s
<nav id="turn" aria-label="前後の手順"><a id="prev" href="#"><small>前へ</small><b></b></a><a id="next" href="#"><small>次へ</small><b></b></a></nav>
</main>
<aside id="toc" aria-label="このページの内容"><p>このページの内容</p><ol></ol></aside>
</div>
<dialog id="find" aria-label="手順を探す"><div class="bar"><input type="search" id="words-in" placeholder="例　差し戻し" aria-label="探す言葉"><button type="button" class="x">閉じる</button></div><ul></ul><p class="none"></p></dialog>
<dialog id="view" aria-label="写真"><div class="bar"><p></p><button type="button" class="p">前の写真</button><button type="button" class="q">次の写真</button><button type="button" class="s">元の大きさ</button><button type="button" class="x">閉じる</button></div><div class="pic"><div class="im"><img alt=""></div></div></dialog>
<div id="say" aria-live="polite"></div>
<script>
%s</script>
</body>
</html>
""" % (esc(AUTHOR), name, art.data("fabric"), art.tokens() + rd("style.css"), edition, art.sprite(), re.sub(r"（(.+)）", r"<i>（\1）</i>", EDITIONS[edition][1]), "".join('<button type="button" data-t="%d" aria-pressed="false" title="%s">%d</button>' % (t, "、".join(ASSIGN[t].values()), t) for t in TEAMS), "".join('<button type="button" data-role="%s" aria-pressed="false">%s</button>' % (r, r) for r in roles), nav_html(pages), "\n".join(page_html(p, edition, here, fixed.AFTER.get(p["chapter"]) if last[p["chapter"]] == p["id"] else None) for p in pages), rd("app.js"))


def collect(steps=None, shots=None):
    """JSONのページに、サインインを足したもの。サインインも、写真の確かめを同じように受ける"""
    import json, shutil
    with tempfile.TemporaryDirectory() as d:
        src = steps or os.path.join(HERE, "steps")
        if os.path.isdir(src): shutil.copytree(src, os.path.join(d, "s"))
        else: os.makedirs(os.path.join(d, "s"))
        open(os.path.join(d, "s", "_signin.json"), "w", encoding="utf-8").write(json.dumps(fixed.SIGNIN, ensure_ascii=False))
        return guide.load(os.path.join(d, "s"), shots, [i for i in fixed.FIXED if i != "signin"])


def main():
    a = argparse.ArgumentParser(); a.add_argument("--steps"); a.add_argument("--shots"); a.add_argument("--out", default=HERE); o = a.parse_args(); os.makedirs(o.out, exist_ok=True)
    pages, bad = collect(o.steps, o.shots); lost = guide.missing(pages)
    for e, (f, n) in EDITIONS.items():
        s = build(e, pages); open(os.path.join(o.out, f), "w", encoding="utf-8", newline="\n").write(s); print("%s：ページ %d、手順 %d、写真 %d、%.1f MB　%s" % (n, s.count('<article class="page"'), s.count('<li class="step"'), s.count("<figure "), len(s.encode()) / 1e6, os.path.join(o.out, f)))
    for w, m in bad: print("直す　%s: %s" % (w, m))
    for i, k, t, f in lost: print("写真がない　%s の %d「%s」 %s" % (i, k, t, f))
    print("直す所 %d、写真のない手順 %d" % (len(bad), len(lost)))


if __name__ == "__main__": main()
