# -*- coding: utf-8 -*-
"""手順書の部品：文、表、コマンド、写真、図。図の見た目は、READMEの図（docs/readme/build_art.py）と同じ値にする。"""
import base64, io, math, os, re

from facts import HERE, ROOT, esc, text, took, v

MINT, MINT2, PALE, GOLD, SKY, LIME, INK, TEAL, NIGHT, ASH, LOOK = "#3BD9BC", "#A9F2E2", "#E3F7EF", "#FFC83D", "#58CCF7", "#A8E05F", "#06302A", "#117865", "#052A24", "#C9D8D4", "#E8A200"
TONES = {"mint": MINT, "gold": GOLD, "lime": LIME, "sky": SKY, "ash": ASH, "mist": "#9FC4BC", "white": "#fff"}   # 役割の色。意味は look.py にある。ash、mist、white は、役割のない線と枠
MARK = {"try": "開く前に試す", "todo": "これから作る", "made": "作ってある"}
AUTHOR = "Jiayi Yang, Swarm Data SE"   # 始めの画面に入れる、作った人の名前
SLIDES, shots = [], {}
# 章の名前と、画面の下に書く元のファイル
C0, C1, C2, C3, C4, C5, C6, C7, C8, C9, C10 = "はじめに", "1　全体像", "2　始める前の準備", "3　土台を作る", "4　計画シートとレポート", "5　照合とPL", "6　変更の表", "7　Ontology", "8　始めの状態に戻す", "9　今後の展開", "10　合うはずの数字と、開く前の確認"
R_S, R_P, R_D = "`fabric/subsidiaries/README.md`", "`fabric/planning/README.md`", "`docs/workshop-design.md`"


def md(s):
    """`名前`、**強く**、[文](#画面)、{try} {todo} {made} だけを使う。ほかはHTMLのまま"""
    s = re.sub(r"`([^`]+)`", lambda m: "<code>%s</code>" % esc(m[1]), s); s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\[([^\]]+)\]\((#[\w-]+|https://[^)]+)\)", lambda m: '<a href="%s"%s>%s</a>' % (m[2], "" if m[2][0] == "#" else ' target="_blank" rel="noopener"', m[1]), s)
    return re.sub(r"\{(try|todo|made)\}", lambda m: '<span class="mark %s">%s</span>' % (m[1], MARK[m[1]]), s)


def slide(id, chapter, title, *body, step=None, src=None, side="", part="main", cls=""):
    SLIDES.append(dict(id=id, chapter=chapter, title=title, body="".join(body), step=step, src=src, side=md(side), part=part, cls=cls))


def P(s, cls=""): return "<p%s>%s</p>" % (' class="%s"' % cls if cls else "", md(s))
def LEAD(s): return P(s, "lead")
def UL(*xs): return "<ul>%s</ul>" % "".join("<li>%s</li>" % md(x) for x in xs)
def OL(*xs): return "<ol>%s</ol>" % "".join("<li>%s</li>" % (x if x.startswith("<") else md(x)) for x in xs)
def BOX(kind, title, *body, tone=None): return '<div class="box %s%s">%s%s</div>' % (kind, " t-" + tone if tone else "", "<h3>%s</h3>" % md(title) if title else "", "".join(b if b.startswith("<") else P(b) for b in body))
def AIM(s): return BOX("aim", "", P("**目的**　" + s))
def TIME(n, *names):   # 画面の右上に出す、時間の目安
    ts = took(n); assert len(ts) == max(1, len(names)), (n, ts); return "処理の時間　" + "　".join((a + " " if a else "") + v(t) for a, t in zip(names or ("",), ts))
def CHECK(*b, title="終わりの確認"): return BOX("check", title, *b)
def TRAP(*xs, title="つまずきやすい点"): return BOX("trap", title, UL(*xs))
def COLS(ratio, *cs, fill=False): return '<div class="cols%s" style="grid-template-columns:%s">%s</div>' % (" fill" if fill else "", " ".join("minmax(0,%sfr)" % r for r in ratio.split(":")), "".join('<div class="stack">%s</div>' % c for c in cs))

def SAME(ratio, *cs): return COLS(ratio, *cs).replace('class="cols"', 'class="cols same"', 1)   # 横に並ぶ箱の高さをそろえる


def TABLE(head, rows, cls="", widths=None, align=""):
    """align: 列ごとに l r c n（n は折り返さない）"""
    a = lambda i: {"r": ' class="r"', "c": ' class="c"', "n": ' class="n"'}.get(align[i:i + 1], ""); cell = lambda t, i, x: "<%s%s>%s</%s>" % (t, a(i) if t == "td" or a(i) != ' class="n"' else "", md(str(x)), t)
    col = "<colgroup>%s</colgroup>" % "".join('<col style="width:%s">' % ("%g%%" % w) for w in widths) if widths else ""
    row = lambda r: '<tr class="sum">' if r and r[0] is SUM else "<tr>"
    return '<table class="%s">%s%s<tbody>%s</tbody></table>' % ((cls + (" framed" if head else "")).strip(), col, "<thead><tr>%s</tr></thead>" % "".join(cell("th", i, x) for i, x in enumerate(head)) if head else "", "".join(row(r) + "".join(cell("td", i, x) for i, x in enumerate(r[1:] if r[0] is SUM else r)) + "</tr>" for r in rows))


SUM = object()
COPY = '<button type="button" class="copy">コピー</button>'
def OUT(s): return '<div class="code out"><pre>%s</pre></div>' % esc(s)   # 画面に出る文字。写すものではないので、「コピー」を付けない
def CODE(s, cls=""): return '<div class="code %s"><pre>%s</pre>%s</div>' % (cls, esc(s), COPY)


def CMD(*names, nb=None, pc=None):
    """同じことをする2つの書き方。names は docs/build-guide/steps.py の名前"""
    nb = nb or "run(%s)" % ", ".join('"%s"' % n for n in names); pc = pc or "python docs/build-guide/steps.py " + " ".join(names)
    line = lambda who, c, s: '<div class="%s"><span class="who%s">%s</span><pre>%s</pre>%s</div>' % ("pcline" if c else "nbline", c, who, esc(s), COPY)
    return '<div class="cmd">%s%s</div>' % (line("ノートブック", "", nb), line("PC", " pc", pc))


def FIG(name, caption, alt=None, crop=None, mask=(), width=None, icon="plan", look=(), tone=None):
    """画面写真。上に、アイコンと題の帯が付く。name は fabric/ の中のファイル名の始め（例 s4_07）か、操作手順の写真（例 reset/plan-01.jpg）
    crop は残す範囲、mask は隠す範囲、look は黄色の枠で囲む範囲。どれも、元の写真の画素で（左、上、右、下）"""
    from PIL import Image, ImageDraw
    hit = [os.path.join(d, f) for d in (os.path.join(ROOT, "fabric", x, "screens") for x in ("planning", "subsidiaries")) for f in sorted(os.listdir(d)) if f.startswith(name)] if "/" not in name else [os.path.join(ROOT, "docs", "step-guide", "shots", *name.split("/"))]
    if len(hit) != 1: raise SystemExit("写真が決まりません: %s %s" % (name, hit))
    b = open(hit[0], "rb").read(); im = Image.open(io.BytesIO(b)); l, t, r, u = crop or (0, 0, *im.size)
    if crop or mask:
        im = im.convert("RGB"); d = ImageDraw.Draw(im)
        for m in mask: d.rectangle(m, fill="#E0E0E0")
        im = im.crop(crop) if crop else im; o = io.BytesIO(); im.save(o, "JPEG", quality=88, optimize=True); b = o.getvalue()
    shots[os.path.basename(hit[0])] = len(b); w, h = im.size; pct = lambda v, n: "%.2f%%" % (100 * v / n)
    for q in look: assert l <= q[0] < q[2] <= r and t <= q[1] < q[3] <= u, "枠が写真の外に出ます: %s %s" % (name, q)
    marks = "".join('<i class="look" style="left:%s;top:%s;width:%s;height:%s"></i>' % (pct(q[0] - l, w), pct(q[1] - t, h), pct(q[2] - q[0], w), pct(q[3] - q[1], h)) for q in look)
    return '<figure%s%s><figcaption>%s<span>%s</span></figcaption><button type="button" class="zoom" aria-label="写真を大きくする：%s"><span class="pic"><img src="data:image/jpeg;base64,%s" width="%d" height="%d" alt="%s">%s</span></button></figure>' % (
        ' class="t-%s"' % tone if tone else "", ' style="width:%s"' % width if width else "", TILE(icon), md(caption), esc(alt or caption), base64.b64encode(b).decode(), w, h, esc(re.sub(r"<[^>]+>|`", "", alt or caption)), marks)


def ART(name, alt):
    """READMEの図（docs/readme/）を、動きを止めて載せる。押すと大きくなる"""
    s = text("docs/readme/%s.svg" % name); w, h = re.search(r'viewBox="0 0 (\d+) (\d+)" width="\1" height="\2"', s).groups(); still = "*{animation:none!important}"; a = "@media (prefers-reduced-motion:reduce){%s}" % still; assert a in s, name
    W, H = (round(int(x) * 1.5) for x in (w, h)); s = s.replace(a, still).replace('width="%s" height="%s"' % (w, h), 'width="%d" height="%d"' % (W, H), 1)   # 大きくしたときに、画面の幅いっぱいに出る大きさ
    return '<figure class="art"><button type="button" class="zoom" aria-label="図を大きくする"><span class="pic"><img src="data:image/svg+xml;base64,%s" width="%d" height="%d" alt="%s"></span></button></figure>' % (base64.b64encode(s.encode()).decode(), W, H, esc(alt))


# ---------- icons and logos: READMEと同じ、Microsoftの公式のもの（docs/readme/icons/）。切る、回す、形を変えるのは禁止 ----------
ICONS = {"lakehouse": "レイクハウス", "sql_database": "SQLデータベース", "notebook": "ノートブック", "pipeline": "パイプライン", "semantic_model": "セマンティックモデル", "plan": "Plan", "report": "レポート", "ontology": "Ontology", "real_time_intelligence": "Activator", "workspace": "ワークスペース", "folder": "フォルダー", "fabric": "Microsoft Fabric", "microsoft": "Microsoft"}


def sprite():
    out = []
    for n in ICONS:
        head, inner = re.match(r"\s*<svg([^>]*)>(.*)</svg>\s*$", open(os.path.join(ROOT, "docs", "readme", "icons", n + ".svg"), encoding="utf-8").read(), re.S).groups()
        box, fill = re.search(r'viewBox="([^"]+)"', head), re.search(r'fill="([^"]+)"', head); w = re.search(r'width="(\d+)" height="(\d+)"', head)
        out.append('<symbol id="ic-%s" viewBox="%s"%s>%s</symbol>' % (n, box[1] if box else "0 0 %s %s" % w.groups(), ' fill="%s"' % fill[1] if fill else "", re.sub(r"<title>.*?</title>", "", inner)))
    stop = lambda *s: "".join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % x for x in s)
    for n, c in list(TONES.items())[:4]:   # リボン。形はREADMEの図と同じ式（ground の band）
        out.append('<symbol id="ribbon-%s" viewBox="0 0 100 100" preserveAspectRatio="none"><linearGradient id="rb-%s-1" x1="0" x2="1">%s</linearGradient><linearGradient id="rb-%s-2" x1="0" x2="1">%s</linearGradient>%s</symbol>' % (
            n, n, stop((0, c, 0), (.6, c, .34), (1, "#fff", .3)), n, stop((0, "#2AAC94", 0), (.7, "#2AAC94", .5), (1, "#083D35", .5)), "".join('<path fill="url(#rb-%s-%d)" d="%s"/>' % (n, k, band(*q)) for k, q in ((2, (1.12, .12, .2)), (1, (1.2, .42, .26))))) + '<radialGradient id="glow-%s">%s</radialGradient>' % (n, stop((0, c, .42), (1, c, 0))))
    return '<svg id="sprite" aria-hidden="true">%s<linearGradient id="now" x1="0" x2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></svg>' % ("".join(out), TEAL, MINT)


def band(y0, y1, th):
    p = lambda *q: " ".join("%g,%g" % (round(100 * a, 2), round(100 * b, 2)) for a, b in zip(q[::2], q[1::2]))
    return "M%s C%s L%s C%s Z" % (p(.3, y0), p(.55, y0 - .5, .75, y0 + .25, 1.03, y1), p(1.03, y1 + th), p(.78, y0 + .25 + th * 1.1, .56, y0 - .5 + th * 1.4, .3, y0 + th * .2))


def IC(name, size=None): return '<svg class="ic" aria-hidden="true"%s><use href="#ic-%s"/></svg>' % (' style="width:%dpx;height:%dpx"' % (size, size) if size else "", name)
def TILE(name): return '<span class="tile">%s</span>' % IC(name)   # 角の丸い白いタイル
def GLOW(tone, x, y, rx, ry, o=1): return '<ellipse class="glow" cx="%g%%" cy="%g%%" rx="%g%%" ry="%g%%" fill="url(#glow-%s)"%s/>' % (x, y, rx, ry, tone, ' opacity="%g"' % o if o < 1 else "")   # 布の淡い光。CSSのグラデーションで描くと、PDFの中で大きな画像になる
def CLOTH(*x): return '<svg class="ribbon" aria-hidden="true">%s</svg>' % "".join(x)   # 布の上の飾り。GLOW と RIBBON を入れる
def RIBBON(tone): return '<use href="#ribbon-%s"/>' % tone


def weave(k=4, over=4):
    """布の織り目の1枚（30 x 30）。45度の市松（白、5%）と、細い線。小さな画像なので、PDFでも軽い"""
    from PIL import Image, ImageChops, ImageDraw
    n, s = 30 * k * over, k * over; a, b = Image.new("L", (n, n)), Image.new("L", (n, n)); d = ImageDraw.Draw(b); ImageDraw.Draw(a).polygon([(15 * s, 0), (30 * s, 15 * s), (15 * s, 30 * s), (0, 15 * s)], fill=13)
    for x0, y0, x1, y1 in ((7.5, 7.5, 22.5, 22.5), (22.5, 7.5, 30, 0), (0, 30, 7.5, 22.5)): d.line([(x0 * s, y0 * s), (x1 * s, y1 * s)], fill=13, width=round(1.4 * s))
    a = ImageChops.add(a, b).resize((30 * k, 30 * k), Image.LANCZOS); o = io.BytesIO(); Image.merge("LA", (Image.new("L", a.size, 255), a)).save(o, "PNG", optimize=True); return "data:image/png;base64," + base64.b64encode(o.getvalue()).decode()


def png(name): return "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "assets", name), "rb").read()).decode()


# ---------- drawings ----------
class V(str):
    """図の中の、データから数えた文字。画面の v() と同じ印（class="v"）が付く"""


_faces = {}
def width(s, size, weight=600):
    """文字の幅。Yu Gothic UIがあれば測り、なければ、全角を1、半角を0.56として見積もる"""
    try:
        from PIL import ImageFont
        f = _faces.setdefault(weight, ImageFont.truetype(*{700: (r"C:\Windows\Fonts\YuGothB.ttc", 100, 1), 600: (r"C:\Windows\Fonts\YuGothB.ttc", 100, 2), 400: (r"C:\Windows\Fonts\YuGothM.ttc", 100, 1)}[weight]))
        return max(f.getlength(l) for l in str(s).split("\n")) * size / 100
    except OSError: return max(sum(size * (1 if ord(c) > 0x2E7F or c in "→—〜" else .56) for c in l) for l in str(s).split("\n"))


class Draw:
    """布の上の図：白いカードを、光が流れる線でつなぐ。座標は画面と同じ単位。c は役割の色の名前（mint、gold、lime、sky、ash）
    glow は光の（横の位置、縦の位置、大きさ）で、READMEの図の ground() と同じ"""
    def __init__(self, w, h, alt, c="mint", glow=(.62, .32, .5)): self.w, self.h, self.alt, self.c, self.glow, self.o, self.live = w, h, alt, c, glow, [], {}

    def box(self, x, y, w, h, fill="#fff", line="none", r=15, sw=0, more=""): self.o.append('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s"%s%s/>' % (x, y, w, h, r, fill, ' stroke="%s" stroke-width="%g"' % (line, sw) if sw else "", more)); return self

    def text(self, x, y, s, size=21, color="#fff", weight=600, at="start", lh=1.36, dim=False):
        """dim: カードの中の、薄い字。data-w は決めた幅。Yu Gothic UIより広いフォントで開くと、app.js がこの幅に収める"""
        cls = ' class="v"' if isinstance(s, (V, int, float)) else ""
        for i, l in enumerate(str(s).split("\n")): self.o.append('<text x="%g" y="%g" font-size="%g" fill="%s"%s text-anchor="%s" font-weight="%d" data-w="%.0f"%s>%s</text>' % (x, y + i * size * lh, size, color, ' fill-opacity=".76"' if dim else "", at, weight, math.ceil(width(l, size, weight)), cls, esc(l)))
        return self

    def icon(self, x, y, size, name): self.o.append('<use href="#ic-%s" x="%g" y="%g" width="%g" height="%g"/>' % (name, x, y, size, size)); return self
    def tile(self, x, y, size, name): return self.box(x, y, size, size, "#fff", r=size * .26).icon(x + size * .1, y + size * .1, size * .8, name)

    def pill(self, x, y, s, size=20, c="mint", at="start", h=None, pad=14):
        """札。x は、at で決めた端（または中央）、y は上の端"""
        h = h or round(size * 1.55); w = width(s, size, 700) + 2 * pad; x0 = x - (w / 2 if at == "middle" else w if at == "end" else 0); return self.box(x0, y, w, h, TONES[c], r=h / 2).text(x0 + w / 2, y + h / 2 + size * .35, s, size, INK, 700, "middle")

    def tag(self, x, y, s, size=20, at="middle", color=MINT2):
        """線の上に置く、濃い色の札。y は線の高さ"""
        n = str(s).count("\n") + 1; w = width(s, size) + 22; h = size * (1.62 + (n - 1) * 1.36); x0 = x - (w / 2 if at == "middle" else w if at == "end" else 0); return self.box(x0, y - h / 2, w, h, NIGHT, r=8).text(x0 + w / 2, y - h / 2 + size * 1.17, s, size, color, 600, "middle")

    def region(self, x, y, w, h, c): return self.box(x, y, w, h, TONES[c], TONES[c], 20, 2.4, ' fill-opacity=".075" stroke-opacity=".5" stroke-dasharray="8 8"')   # 点線で囲む範囲
    def strip(self, x, y, w, h, o=.1): return self.box(x, y, w, h, "#fff", r=16, more=' fill-opacity="%g"' % o)   # うすい帯
    def panel(self, x, y, w, h, c): return self.box(x, y, w, h, "#fff", TONES[c], 18, 3, ' fill-opacity=".09" stroke-opacity=".85"')   # まとまりの枠

    def card(self, x, y, w, h, icon, name, kind="", c="mint", step=None, size=24, sub=20.5, fill="#fff"):
        """白いカード。アイコン、名前、種類。手順の番号は、右上の札"""
        self.box(x + 4, y + 6, w, h, "#000", r=15, more=' fill-opacity=".28"').box(x, y, w, h, fill, TONES.get(c, c), 15, 4); k = min(h - 16, 62); tx = x + 18
        if icon == "chat": self.chat(x + 14, y + h / 2 - 25); tx = x + 24 + k
        elif icon: self.icon(x + 12, y + (h - k) / 2, k, icon); tx = x + 24 + k
        room = x + w - tx - 8; assert width(name, size, 700) <= room + 1 and (not kind or width(kind, sub) <= room + 1), (name, kind, round(width(name, size, 700)), round(width(kind, sub)), room)
        if kind: self.text(tx, y + h / 2 - 5, name, size, INK, 700).text(tx, y + h / 2 + sub * 1.16, kind, sub, INK, dim=True)
        else: self.text(tx, y + h / 2 + size * .36, name, size, INK, 700)
        return self.pill(x + w - 14, y - 19, step, 20, c, "end") if step else self

    def node(self, x, y, w, h, name, sub="", c="mint", size=24, small=21, hub=False):
        """中央にそろえた、白いカード。hub は、中心になるもの（濃い緑）"""
        a = "#fff" if hub else INK; n = str(sub).count("\n") + 1 if sub else 0; top = y + h / 2 + size * .36 - n * small * .68
        self.box(x + 4, y + 6, w, h, "#000", r=16, more=' fill-opacity=".28"').box(x, y, w, h, TEAL if hub else "#fff", TONES.get(c, c), 16, 4.5); assert max(width(name, size, 700), width(sub, small) if sub else 0) <= w - 12, (name, sub, w)
        self.text(x + w / 2, top, name, size, a, 700, "middle"); return self.text(x + w / 2, top + small * 1.46, sub, small, a, at="middle", dim=not hub) if sub else self

    def chat(self, x, y): self.o.append('<path d="M%g %gh42a8 8 0 0 1 8 8v24a8 8 0 0 1 -8 8h-22l-13 12v-12h-7a8 8 0 0 1 -8 -8v-24a8 8 0 0 1 8 -8z" fill="%s"/>%s' % (x + 8, y, TEAL, "".join('<circle cx="%g" cy="%g" r="4" fill="#fff"/>' % (x + 16 + k * 13, y + 20) for k in range(3)))); return self

    def num(self, x, y, s, c="mint", r=17, size=22): self.o.append('<circle cx="%g" cy="%g" r="%g" fill="%s"/>' % (x, y, r, TONES[c])); return self.text(x, y + size * .36, s, size, INK, 700, "middle")

    def dot(self, x, y, r=26, c=None):
        """丸。c があれば、色を付けて、印を入れる。なければ、黄色の点線の枠だけ"""
        self.o.append('<circle cx="%g" cy="%g" r="%g" fill="%s"/><path d="M%g %gl%g %gL%g %g" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"/>' % (x, y, r, TONES[c], x - r * .43, y + r * .05, r * .31, r * .33, x + r * .48, y - r * .38, INK, r * .21) if c else '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="3.5" stroke-dasharray="7 6"/>' % (x, y, r - 1, GOLD)); return self

    def flow(self, pts, c="mint", both=False, live=True, r=17, head=True):
        """つながり。角は丸く、先に矢印。live なら、光の点が流れる。流れる線は、色ごとに1本にまとめる（同時に動くものを減らす）"""
        d = "M%g %g" % pts[0]; k = TONES[c]
        for p, q, n in zip(pts, pts[1:], pts[2:]):
            a, b = math.dist(p, q), math.dist(q, n); m = min(r, a / 2, b / 2); d += "L%g %gQ%g %g %g %g" % (*(round(q[i] + (p[i] - q[i]) * m / a, 1) for i in (0, 1)), *q, *(round(q[i] + (n[i] - q[i]) * m / b, 1) for i in (0, 1)))
        d += "L%g %g" % pts[-1]; self.o.append('<path class="ln" stroke="%s" d="%s"/>' % (k, d))
        if live and k not in self.live: self.live[k] = []; self.o.append((k, self.live[k]))
        if live: self.live[k].append(d)
        for q, p in ([(pts[-1], pts[-2])] if head else []) + ([(pts[0], pts[1])] if both else []): self.o.append('<path d="M0 0L-16 -10V10Z" fill="%s" transform="translate(%g %g) rotate(%g)"/>' % (k, *q, round(math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), 1)))
        return self

    def svg(self):
        x, y, z = self.glow; return '<svg class="fig cloth" viewBox="0 0 %g %g" role="img" aria-label="%s">%s%s</svg>' % (self.w, self.h, esc(self.alt), GLOW(self.c, x * 100, y * 100, z * 80, z * 190), "".join(x if isinstance(x, str) else '<path class="flow" stroke="%s" d="%s"/>' % (x[0], "".join(x[1])) for x in self.o))
