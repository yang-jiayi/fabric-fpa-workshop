# -*- coding: utf-8 -*-
"""Draw the pictures of README.md.

usage (Windows, needs the font Yu Gothic UI):  pip install fonttools uharfbuzz pillow playwright  ->  python docs/readme/build_art.py [name ...]
- Figures come from data/scene.json, so the pictures follow the data.
- Text is stored as outlines: the pictures look the same on every PC and phone.
- Photos of the screens come from fabric/*/screens. A zigzag line shows where columns or rows were left out.
  These pictures (screens-*) are saved as WebP through Microsoft Edge: some browsers do not show a photo inside an SVG that comes from GitHub.
- Icons are Microsoft's own (npm package @fabric-msft/svg-icons 13.0.0, MIT). They are never cropped, rotated or reshaped.
- Movement is CSS only and stops when the reader has asked for reduced motion.
"""
import base64, io, json, math, random, re, sys
from pathlib import Path
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
S = json.loads((ROOT / "data" / "scene.json").read_text(encoding="utf-8"))
FONTS = Path(r"C:\Windows\Fonts")
MINT, MINT2, PALE, GOLD, SKY, LIME, INK, TEAL, GREY = "#3BD9BC", "#A9F2E2", "#E3F7EF", "#FFC83D", "#58CCF7", "#A8E05F", "#06302A", "#117865", "#5F7E78"
UNIT = 1000 / 2048


class Face:
    def __init__(self, file, index):
        path = str(FONTS / file)
        self.tt = TTCollection(path).fonts[index]
        self.glyphs, self.order = self.tt.getGlyphSet(), self.tt.getGlyphOrder()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path), index))

    def shape(self, s):
        b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); b.language = "ja"; hb.shape(self.hb, b, {"kern": True})
        return [(i.codepoint, p.x_advance * UNIT, p.x_offset * UNIT) for i, p in zip(b.glyph_infos, b.glyph_positions)]

    def outline(self, gid):
        pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
        self.glyphs[self.order[gid]].draw(TransformPen(pen, (UNIT, 0, 0, -UNIT, 0, 0)))
        return pen.getCommands()


FACE = {"b": Face("YuGothB.ttc", 1), "s": Face("YuGothB.ttc", 2), "r": Face("YuGothM.ttc", 1)}
num = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")
n0 = lambda v: format(int(round(v)), ",d")
esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def width(s, size, w="s", ls=0):
    return sum(a for _, a, _ in FACE[w].shape(s)) * size / 1000 + ls * len(s)


class Art:
    def __init__(self, name, w, h, title, desc):
        self.name, self.w, self.h, self.title, self.desc, self.photo = name, w, h, title, desc, name.startswith("screens")
        self.defs, self.body, self.css, self.paths, self.syms = [], [], [], {}, {}

    def add(self, *x): self.body.extend(x)

    def text(self, x, y, s, size, fill="#fff", w="s", a="start", ls=0, extra=""):
        """One line of text as outlines. a: start, middle or end. Returns the width."""
        run = FACE[w].shape(s); k = size / 1000; tot = sum(r[1] for r in run) * k + ls * len(run)
        x0 = x - (tot / 2 if a == "middle" else tot if a == "end" else 0); at = 0; out = []
        for gid, adv, dx in run:
            key = w + str(gid)
            if key not in self.paths: self.paths[key] = FACE[w].outline(gid)
            if self.paths[key]: out.append('<use href="#%s"%s/>' % (key, ' x="%s"' % num(at + dx) if at + dx else ""))
            at += adv + ls / k
        self.add('<g transform="translate(%s %s) scale(%s)" fill="%s"%s>%s</g>' % (num(x0), num(y), ("%.4f" % k).rstrip("0"), fill, " " + extra if extra else "", "".join(out)))
        return tot

    def para(self, x, y, s, size, box, lh=1.5, fill="#fff", w="r", a="start", most=9):
        """Wrapped text. Never starts a line with a closing mark; keeps Latin words and figures whole. Returns the y after the last line."""
        for part in s.split("\n"):
            tok = re.findall(r"[A-Za-z0-9_.,/+%−\-→]+|.", part); line = ""; lines = []
            for t in tok:
                if line and width(line + t, size, w) > box and t not in "、。）」』％%・ー〜":
                    lines.append(line); line = t.strip()
                else: line += t
            lines.append(line)
            assert len(lines) <= most, (self.name, s)
            for l in lines: self.text(x, y, l, size, fill, w, a); y += size * lh
        return y

    def icon(self, name, x, y, size, h=None):
        if name not in self.syms:
            t = (HERE / "icons" / (name + ".svg")).read_text(encoding="utf-8"); head, inner = re.match(r"\s*<svg([^>]*)>(.*)</svg>\s*$", t, re.S).groups()
            fill, box = re.search(r'fill="([^"]+)"', head), re.search(r'viewBox="([^"]+)"', head)
            self.syms[name] = '<symbol id="i-%s" viewBox="%s"%s>%s</symbol>' % (name, box.group(1) if box else "0 0 48 48", ' fill="%s"' % fill.group(1) if fill else "", re.sub(r"<title>.*?</title>", "", inner))
        self.add('<use href="#i-%s" x="%s" y="%s" width="%s" height="%s"/>' % (name, num(x), num(y), num(size), num(h or size)))

    def rect(self, x, y, w, h, r=0, fill="none", extra=""):
        self.add('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s"%s/>' % (num(x), num(y), num(w), num(h), r, fill, " " + extra if extra else ""))

    def pill(self, x, y, s, size=18, fill=MINT, ink=INK, h=None, pad=16, a="start", w="b"):
        h = h or size * 1.9; tw = width(s, size, w) + 2 * pad; x0 = x - (tw / 2 if a == "middle" else tw if a == "end" else 0)
        self.rect(x0, y, tw, h, num(h / 2), fill); self.text(x0 + pad, y + h / 2 + size * .36, s, size, ink, w); return tw

    def save(self):
        use = "".join('<path id="%s" d="%s"/>' % kv for kv in self.paths.items() if kv[1])
        css = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}" + "".join(self.css)
        t = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-labelledby="t d"><title id="t">%s</title><desc id="d">%s</desc><style>%s</style><defs>%s%s%s</defs>%s</svg>\n' % (
            self.w, self.h, self.w, self.h, esc(self.title), esc(self.desc), css, "".join(self.defs), "".join(self.syms.values()), use, "\n".join(self.body))
        out = HERE / (self.name + (".webp" if self.photo else ".svg"))
        if self.photo: self.shoot(t, out)
        else: out.write_text(t, encoding="utf-8", newline="\n")
        print("%-22s %4d x %-4d %4d KB" % (out.name, self.w, self.h, out.stat().st_size / 1024))

    def shoot(self, t, out):
        from PIL import Image
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(channel="msedge"); pg = b.new_page(viewport={"width": self.w, "height": self.h}, device_scale_factor=2, reduced_motion="reduce")
            pg.set_content('<body style="margin:0;background:transparent">' + t); pg.wait_for_timeout(400); png = pg.screenshot(omit_background=True); b.close()
        Image.open(io.BytesIO(png)).save(out, "WEBP", quality=88, method=6)


def ground(a, accent=MINT, glow=(.84, .2, .5), ribbons=True, r=26, sparks=0):
    """Dark teal cloth: gradient, woven pattern, squares of the weave that light up, a light, and ribbons that sway slowly. Call close() when the picture is finished."""
    W, H = a.w, a.h
    a.defs.append('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#021A16"/><stop offset=".52" stop-color="#08392F"/><stop offset="1" stop-color="#0F6656"/></linearGradient>'
                  '<radialGradient id="glow"><stop offset="0" stop-color="%s" stop-opacity=".5"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (accent, accent) +
                  '<pattern id="weave" width="30" height="30" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="15" height="15" fill="#fff" opacity=".05"/><rect x="15" y="15" width="15" height="15" fill="#fff" opacity=".05"/><path d="M0 7.5H15M15 22.5H30M7.5 15V30M22.5 0V15" stroke="#fff" stroke-opacity=".045"/></pattern>'
                  '<clipPath id="card"><rect width="%d" height="%d" rx="%d"/></clipPath>' % (W, H, r))
    a.add('<g clip-path="url(#card)"><rect width="%d" height="%d" fill="url(#bg)"/><rect width="%d" height="%d" fill="url(#weave)"/>' % (W, H, W, H))
    a.add('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="url(#glow)"/>' % (num(W * glow[0]), num(H * glow[1]), num(W * glow[2] * .8), num(H * glow[2] * 1.9)))
    if sparks:
        rnd = random.Random(a.name); a.css.append(".sp{animation:sp 6s ease-in-out infinite;opacity:0}@keyframes sp{0%,70%,100%{opacity:0}85%{opacity:.62}}"); a.add('<g transform="rotate(45)">')
        for i in range(sparks):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); u, v = (x + y) / 2 ** .5, (y - x) / 2 ** .5; o = rnd.choice((0, 15))
            a.add('<rect class="sp" x="%d" y="%d" width="15" height="15" fill="%s" style="animation-delay:%.1fs"/>' % (u // 30 * 30 + o, v // 30 * 30 + o, rnd.choice((accent, "#fff", MINT)), rnd.uniform(0, 6)))
        a.add("</g>")
    if ribbons:
        a.defs.append('<linearGradient id="rb1" x1="0" x2="1"><stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset=".6" stop-color="%s" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity=".3"/></linearGradient>'
                      '<linearGradient id="rb2" x1="0" x2="1"><stop offset="0" stop-color="#2AAC94" stop-opacity="0"/><stop offset=".7" stop-color="#2AAC94" stop-opacity=".5"/><stop offset="1" stop-color="#083D35" stop-opacity=".5"/></linearGradient>' % (accent, accent))
        a.css.append(".sway{animation:sway 11s ease-in-out infinite alternate}.sway2{animation:sway 15s ease-in-out infinite alternate-reverse}@keyframes sway{from{transform:translate(-14px,8px)}to{transform:translate(16px,-10px)}}")
        p = lambda *q: "M" + " ".join("%s%s,%s" % (c, num(W * x), num(H * y)) for c, x, y in q)
        def band(y0, y1, th, cls, g):
            a.add('<path class="%s" fill="url(#%s)" d="M%s,%s C%s,%s %s,%s %s,%s L%s,%s C%s,%s %s,%s %s,%s Z"/>' % ((cls, g) + tuple(num(v) for v in (
                W * .3, H * y0, W * .55, H * (y0 - .5), W * .75, H * (y0 + .25), W * 1.03, H * y1, W * 1.03, H * (y1 + th), W * .78, H * (y0 + .25 + th * 1.1), W * .56, H * (y0 - .5 + th * 1.4), W * .3, H * (y0 + th * .2)))))
        band(1.12, .12, .2, "sway2", "rb2"); band(1.2, .42, .26, "sway", "rb1")


def close(a):
    a.add("</g>")
    a.rect(.75, .75, a.w - 1.5, a.h - 1.5, 25.5, "none", 'stroke="#fff" stroke-opacity=".16" stroke-width="1.5"'); a.save()


def elbow(pts, r=16):
    """Path through points with rounded corners."""
    d = "M%s %s" % (num(pts[0][0]), num(pts[0][1]))
    for p, q, n in zip(pts, pts[1:], pts[2:]):
        l1, l2 = math.dist(p, q), math.dist(q, n); k = min(r, l1 / 2, l2 / 2)
        a_, b_ = [q[i] + (p[i] - q[i]) * k / l1 for i in (0, 1)], [q[i] + (n[i] - q[i]) * k / l2 for i in (0, 1)]
        d += "L%s %sQ%s %s %s %s" % tuple(num(v) for v in (*a_, *q, *b_))
    return d + "L%s %s" % (num(pts[-1][0]), num(pts[-1][1]))


def flow(a, pts, color=MINT, both=False, r=16, dim=.42, speed=1.1):
    """A connection with an arrow head and lights that run along it."""
    if ".flow{" not in "".join(a.css): a.css.append(".flow{stroke-dasharray:.1 17.9;stroke-linecap:round;animation:flow 1.1s linear infinite}@keyframes flow{to{stroke-dashoffset:-18}}")
    head = lambda q, p: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    d = elbow(pts, r); a.add('<path d="%s" fill="none" stroke="%s" stroke-opacity="%s" stroke-width="3"/><path class="flow" d="%s" fill="none" stroke="%s" stroke-width="6.5"%s/>' % (d, color, dim, d, color, ' style="animation-duration:%ss"' % speed if speed != 1.1 else ""))
    for q, p in [(pts[-1], pts[-2])] + ([(pts[0], pts[1])] if both else []): a.add('<path d="M0 0L-13 -8V8Z" fill="%s" transform="translate(%s %s) rotate(%s)"/>' % (color, num(q[0]), num(q[1]), num(head(q, p))))


def tag(a, x, y, s, size=16, fill="#052A24", ink=MINT2, anchor="middle"):
    """Small label that sits on a connection."""
    tw = width(s, size, "s") + 18; x0 = x - (tw / 2 if anchor == "middle" else 0)
    a.rect(x0, y - size * .82, tw, size * 1.64, 6, fill); a.text(x0 + 9, y + size * .36, s, size, ink, "s")


# ---------------------------------------------------------------- pictures
def big(a, x, y, s, size, fill, w="b", ls=0, extra=""):
    """Text as one path, so that one gradient runs across the whole word."""
    face, pen, at = FACE[w], SVGPathPen(FACE[w].glyphs, ntos=num), x; k = size / 2048
    for gid, adv, dx in face.shape(s): face.glyphs[face.order[gid]].draw(TransformPen(pen, (k, 0, 0, -k, at + dx * size / 1000, y))); at += adv * size / 1000 + ls
    a.add('<path d="%s" fill="%s"%s/>' % (pen.getCommands(), fill, " " + extra if extra else "")); return at - x


def glint(a, gid, x1, x2, base=("#FFFFFF", "#A9F2E2", "#3BD9BC"), peak="#FFFFFF", sec=7):
    """Gradient across x1..x2 with a light that travels through it."""
    n = 9; mix = lambda p: base[0] if p < .3 else base[1] if p < .7 else base[2]
    a.css.append("@keyframes %s{0%%,18%%,100%%{stop-color:var(--c)}9%%{stop-color:%s}}" % (gid, peak) + "".join(".%s%d{--c:%s;animation:%s %ss linear infinite;animation-delay:%.2fs}" % (gid, i, mix(i / (n - 1)), gid, sec, i * .11) for i in range(n)))
    a.defs.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="0" x2="%s" y2="0">' % (gid, x1, x2) + "".join('<stop class="%s%d" offset="%.3f" stop-color="%s"/>' % (gid, i, i / (n - 1), mix(i / (n - 1))) for i in range(n)) + "</linearGradient>")


def hero():
    a = Art("hero", 1280, 560, "Fabric Planning Workshop", "経営管理の仕事をする人のためのWorkshop。月次と予算の仕事を、4時間で、実際の画面で動かして、何で作るかを決める。右に、Microsoft Fabricのアイコンと、使う8種類のアイテム")
    ground(a, MINT, (.77, .48, .44), sparks=34); cx, cy, R = 984, 268, 188
    a.css.append("@keyframes spin{to{transform:rotate(360deg)}}.orbit{animation:spin 96s linear infinite;transform-origin:%dpx %dpx}.up{animation:spin 96s linear infinite reverse;transform-origin:0 0}.run{animation:spin 13s linear infinite;transform-origin:%dpx %dpx}.beat{animation:beat 5s ease-in-out infinite;transform-origin:%dpx %dpx}@keyframes beat{50%%{transform:scale(1.09);opacity:.5}}.beam{animation:beam 9s ease-in-out infinite}@keyframes beam{0%%,35%%{transform:translateX(-500px) skewX(-24deg)}75%%,100%%{transform:translateX(1700px) skewX(-24deg)}}" % ((cx, cy) * 3))
    a.defs.append('<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'); a.rect(0, 0, 260, 560, 0, "url(#shine)", 'class="beam"')
    for r, o, d in ((R, .34, ""), (R + 74, .13, "2 9"), (130, .3, "3 8")): a.add('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#fff" stroke-opacity="%s" stroke-width="2"%s/>' % (cx, cy, r, o, ' stroke-dasharray="%s"' % d if d else ""))
    a.add('<circle class="beat" cx="%d" cy="%d" r="110" fill="%s" fill-opacity=".2"/><circle cx="%d" cy="%d" r="92" fill="#fff"/>' % (cx, cy, MINT, cx, cy)); a.icon("fabric", cx - 61, cy - 61, 122)
    a.add('<g class="run">' + "".join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (num(cx + 130 * math.cos(t)), num(cy + 130 * math.sin(t)), r, c) for t, r, c in ((0, 6, GOLD), (2.1, 5, MINT2), (4.2, 6, SKY))) + "</g>")
    a.add('<g class="orbit">')
    for i, (ic, lab) in enumerate((("plan", "Plan"), ("semantic_model", "Semantic model"), ("report", "Report"), ("lakehouse", "Lakehouse"), ("pipeline", "Pipeline"), ("notebook", "Notebook"), ("sql_database", "SQL database"), ("ontology", "Ontology"))):
        t = math.radians(i * 45 - 67.5); a.add('<g transform="translate(%s %s)"><g class="up"><circle r="41" fill="#052A24" fill-opacity=".8" stroke="#fff" stroke-opacity=".28" stroke-width="1.5"/>' % (num(cx + R * math.cos(t)), num(cy + R * math.sin(t))))
        a.icon(ic, -29, -29, 58); w = width(lab, 17, "s") + 20; a.rect(-w / 2, 34, w, 26, 13, "#052A24"); a.text(0, 53, lab, 17, "#fff", "s", "middle"); a.add("</g></g>")
    a.add("</g>")
    a.rect(60, 46, 384, 56, 28, "#fff"); a.icon("microsoft", 84, 60, 126, 28); a.rect(228, 60, 1.5, 28, 0, "#C8D6D2"); a.icon("fabric", 244, 57, 34); a.text(286, 82, "Microsoft Fabric", 20, INK, "s")
    glint(a, "tg", 60, 720); big(a, 56, 212, "Fabric Planning", 90, "url(#tg)"); big(a, 56, 310, "Workshop", 90, "url(#tg)")
    a.text(60, 370, "月次と予算の仕事を、4時間で、実際の画面で動かして、", 25.5, "#fff", "s"); a.text(60, 408, "何で作るか、作る価値があるかを決める", 25.5, "#fff", "s")
    x = 60
    for s, c in (("経営管理の仕事に", MINT), ("体験とデモ", GOLD), ("Ontology（プレビュー）", SKY)): x += a.pill(x, 448, s, 21, c, INK, 46, 21) + 12
    close(a)


def stats():
    a = Art("stats", 1280, 224, "数字で見るWorkshop", "4時間、4つの業務の28工程を整理、Fabricのアイテム18個、架空のデータ30表、写真つきの操作260手順、AIの答えの正しさ95パーセント")
    a.defs.append('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#04241F"/><stop offset="1" stop-color="#0E5D4F"/></linearGradient><pattern id="weave" width="30" height="30" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="15" height="15" fill="#fff" opacity=".05"/><rect x="15" y="15" width="15" height="15" fill="#fff" opacity=".05"/></pattern>')
    a.css.append(".bar{animation:bar 5s ease-in-out infinite}@keyframes bar{50%{opacity:.35}}")
    for i, (ic, big_, unit, l1, l2, c) in enumerate((("workspace", "4", "時間", "体験、デモ、判定", "10名まで、2人1組", GOLD), ("data_factory", "28", "工程", "4つの業務が、", "どう変わるかを整理", LIME), ("fabric", "18", "個", "Fabricに作る", "アイテム", MINT), ("lakehouse", "30", "表", "実際の会社に近い、", "架空のデータ", SKY), ("plan", "260", "手順", "写真つきで説明した", "当日の操作", GOLD), ("ontology", "95", "%", "AIの答えの正しさ", "114問での目安", SKY))):
        x = i * 215.4; a.rect(x + 1, 1, 201, 222, 20, "url(#bg)", 'stroke="%s" stroke-opacity=".6" stroke-width="2"' % c); a.rect(x + 1, 1, 201, 222, 20, "url(#weave)"); a.rect(x + 86, 40, 98, 6, 3, c, 'class="bar" style="animation-delay:%.1fs"' % (i * .5))
        a.rect(x + 16, 17, 56, 56, 15, "#fff"); a.icon(ic, x + 22, 23, 44); w = a.text(x + 16, 138, big_, 60, "#fff", "b"); a.text(x + 22 + w, 138, unit, 25, c, "b"); a.text(x + 16, 174, l1, 19, "#fff", "s"); a.text(x + 16, 202, l2, 19, MINT2, "s")
    a.save()


def types():
    a = Art("types", 1280, 372, "業務の3つの型", "集める型はFabric Planning、作って届ける型はData FactoryとPower BI、たどる型はOntologyで作る")
    ground(a, MINT, (.5, .1, .5), False, sparks=14)
    for i, (ic, name, ask, steps, uses, work, ses, c) in enumerate((
            (("plan",), "集める型", "人が判断して、数字を入れるか", ("入力", "確認、\n承認", "自動で\n集計"), "Fabric Planning", "①の間接部門、②の収集とKPI、④", "セッション2、3", MINT),
            (("data_factory", "power_bi"), "作って届ける型", "数字はもうあって、見るだけか", ("取り込み", "計算、\n加工", "帳票、\n配信"), "Data Factory、Power BI", "①の直接部門、②の転記と照合、③", "セッション4", GOLD),
            (("ontology",), "たどる型", "理由や影響を、表をまたいで調べるか", ("言葉と\n関係", "データに\n結び付け", "たどる"), "Ontology（プレビュー）", "②の差の理由、④の組織変更の影響", "セッション5", SKY))):
        x = 20 + i * 418; W = 404
        a.rect(x, 20, W, 332, 20, "#fff", 'fill-opacity=".075" stroke="%s" stroke-opacity=".75" stroke-width="2"' % c); a.pill(x + W - 16, 38, ses, 18, c, INK, 36, 15, "end")
        for k, n in enumerate(ic): a.rect(x + 18 + k * 64, 38, 58, 58, 15, "#fff"); a.icon(n, x + 23 + k * 64, 43, 48)
        a.text(x + 20, 140, name, 32, "#fff", "b"); a.text(x + 20, 174, ask, 20, MINT2, "s")
        for k, s in enumerate(steps):
            bx = x + 20 + k * 126; a.rect(bx, 194, 106, 66, 12, c, 'fill-opacity=".2" stroke="%s" stroke-width="1.5"' % c); ls = s.split("\n")
            for q, l in enumerate(ls): a.text(bx + 53, 234 + (q - (len(ls) - 1) / 2) * 24, l, 19.5, "#fff", "b", "middle")
            if k < 2: flow(a, [(bx + 107, 227), (bx + 125, 227)], c)
        a.text(x + 20, 298, uses, 23, c, "b"); a.text(x + 20, 331, work, 19.5, "#fff", "s")
    close(a)


def process28():
    a = Art("process28", 1280, 292, "28の工程は、どう変わるか", "手作業がなくなるのは10、画面での入力と承認に変わるのは10、人の判断が残るのは4、ほかのシステムの仕様で決まるのは4")
    ground(a, LIME, (.2, .2, .5), False, sparks=12)
    a.css.append(".shine{animation:shine 6s ease-in-out infinite}@keyframes shine{0%,35%{transform:translateX(-260px)}85%,100%{transform:translateX(1290px)}}")
    a.defs.append('<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="cut"><rect x="28" y="28" width="1224" height="124" rx="20"/></clipPath>')
    x = 28; T = 1224; a.add('<g clip-path="url(#cut)">'); parts = ((10, "手作業がなくなる", "部門別の集計、照合、配賦、\n帳票の作成、合計 など", MINT), (10, "画面での入力、承認に変わる", "見込みの入力、承認、差の理由、\n割り振り、案の比較 など", SKY), (4, "人の判断が残る", "差の確認、\n目標の設定 など", GOLD), (4, "相手の仕様次第", "会計システム\nとのつなぎ方", "#C9D8D4"))
    assert sum(p[0] for p in parts) == 28
    for n, _, _, c in parts: a.rect(x, 28, T * n / 28 - 4, 124, 0, c); x += T * n / 28
    a.rect(0, 28, 240, 124, 0, "url(#sh)", 'class="shine"'); a.add("</g>"); x = 28
    for n, name, ex, c in parts:
        t = a.text(x + 18, 100, str(n), 64, INK, "b"); a.text(x + 24 + t, 100, "工程", 24, INK, "b"); a.text(x + 18, 136, name, 24 if n > 5 else 20, INK, "b")
        for k, l in enumerate(ex.split("\n")): a.text(x + 6, 190 + k * 30, l, 20, "#fff", "s")
        x += T * n / 28
    a.text(34, 266, "4つの業務を28の工程に分けて、整理した見立てです。Workshopで、自社の工程と比べます。", 18.5, MINT2, "s")
    close(a)


def fit():
    """Which of the 28 steps are made with Fabric Planning (green), and which with the other functions."""
    P, B, M = "plan", "flow", "man"
    cols = (("① 部門別コスト", "一部だけ向いている", MINT2, (("実績の取り込み", B), ("部門別の集計", B), ("部門への公開", B), ("見込みの入力", P), ("増減の理由の記入", P), ("承認と差し戻し", P), ("予算との差の確認", B)), "直接部門は見るだけなので、\nPower BIのレポートで届けます"),
            ("② 子会社の月次報告", "一部だけ向いている", MINT2, (("現地通貨での入力", P), ("実績の取り込み", B), ("見込みとの照合", B), ("差の理由の記録", P), ("KPIの調整", P), ("登録用のファイル", B), ("経営への報告", B)), "会計システムへの登録は、\n人が行います。差の理由は、\nOntologyでもたどれます"),
            ("③ 子会社のPL作成", "向いていない", GOLD, (("実績の取り込み", B), ("科目の読みかえ", B), ("共通費の配賦", B), ("事業ごとの計算", B), ("帳票の作成", B), ("結果の確認", B), ("関係者への公開", B)), "人が直すのは、配賦率と\n対応表だけです。この2つは、\nPowerTableで管理します"),
            ("④ 予算と見込みの管理", "向いている", MINT, (("目標と前提の設定", M), ("拠点の計画の入力", P), ("全社の合計", P), ("差の割り振り", P), ("締めた月の更新", P), ("案の比較", P), ("予算と実績の比較", B)), "PPTの説明資料は作れません。\n組織変更の組み換えは、\nData Factoryで行います"))
    n = lambda k: sum(q == k for _, _, _, r, _ in cols for _, q in r); assert (n(P), n(B), n(M)) == (11, 16, 1)
    per = [sum(q == P for _, q in r) for _, _, _, r, _ in cols]
    a = Art("fit", 1280, 540, "28の工程を、何で作るか", "Fabric Planningで作るのは、28の工程のうち11。" + "、".join("%sは%dのうち%d" % (c[0][2:], len(c[3]), k) for c, k in zip(cols, per)) + "。Data Factory、Power BIなどで作るのは16、人が決めるのは1")
    ground(a, MINT, (.88, .1, .5), False, sparks=20)
    for i, ((name, verdict, vc, rows, more), k) in enumerate(zip(cols, per)):
        x, W = 20 + i * 313, 301; e = MINT if k else GOLD; a.rect(x, 20, W, 448, 20, "#fff", 'fill-opacity=".075" stroke="%s" stroke-opacity=".8" stroke-width="2.5"' % e)
        a.text(x + 18, 56, name, min(25, 25 * (W - 34) / width(name, 25, "b")), "#fff", "b"); a.pill(x + 16, 72, verdict, 18, vc, INK, 36, 14)
        w = width("／%d" % len(rows), 21, "b"); a.text(x + W - 16, 103, "／%d" % len(rows), 21, "#fff", "b", "end"); a.text(x + W - 18 - w, 103, str(k), 40, e, "b", "end")
        for j, (s, q) in enumerate(rows):
            y = 124 + j * 35.5; c, o, ink, f = {P: (MINT, 1, INK, "b"), B: (GOLD, .15, "#fff", "s"), M: ("#C9D8D4", .2, "#fff", "s")}[q]
            a.rect(x + 14, y, W - 28, 30, 8, c, 'fill-opacity="%s" stroke="%s" stroke-opacity=".7" stroke-width="1.5"' % (o, c)); a.text(x + 37, y + 21.5, str(j + 1), 16, ink if q == P else c, "b", "middle"); a.text(x + 54, y + 21.8, s, 19, ink, f)
            if s in ("科目の読みかえ", "共通費の配賦"): a.pill(x + W - 20, y + 4, "対応表" if s[0] == "科" else "配賦率", 13.5, MINT, INK, 22, 8, "end")
        if more: a.para(x + 18, 124 + len(rows) * 35.5 + 24, more, 18.5, W - 34, 1.5, MINT2, "s")
    y = 506; x = 26
    for c, s in ((MINT, "Fabric Planningで作る　%d工程" % n(P)), (GOLD, "Data Factory、Power BIなどで作る　%d工程" % n(B)), ("#C9D8D4", "人が決める　%d工程" % n(M))): a.rect(x, y - 15, 24, 22, 6, c); x += 34 + a.text(x + 34, y + 4, s, 20, "#fff", "b") + 34
    close(a)


def choose():
    """Four questions that lead to the right kind of tool. Every yes goes right, towards Fabric; every no goes down."""
    QS = (("人が、数字や表を\n入れたり、\n直したりしますか", "入力", "power_bi", "Power BIだけで作る", "見るだけの業務です。\n入力の画面は、要りません"), ("クラウドの\nサービスを\n使えますか", "動かす場所", "server", "社内で動く製品を探す", "Fabricは、クラウドの\nサービスです"),
          ("取り込みや照合、\nレポートも、\n直しますか", "直す範囲", "grid", "専用の製品とも比べる", "入力と集計だけなら、\n予算管理の専用の製品も、\n候補になります"), ("入力の画面は、\nブラウザーで\nよいですか", "画面", "fabric", "組み合わせて作る", "入力は、Excelの画面の製品。\n取り込み、照合、レポートは、\nFabricで作ります"))
    a = Art("choose", 1280, 520, "製品の選び方。4つの質問", "人が数字や表を入れたり直したりするか、クラウドのサービスを使えるか、取り込みや照合やレポートも直すか、入力の画面はブラウザーでよいか。4つとも「はい」なら、Microsoft Fabricが合う。「いいえ」なら、順に、Power BIだけで作る、社内で動く製品を探す、専用の製品とも比べる、組み合わせて作る")
    ground(a, MINT, (.9, .3, .5), False, sparks=22); a.text(36, 46, "左から順に、答えます。", 20, MINT2, "s"); X, W, Y, H, G = 36, 208, 66, 158, 56; L, LY, LH = 250, 300, 158
    for i, (q, topic, ic, t, d) in enumerate(QS):
        x = X + i * (W + G); cx = x + W / 2; a.rect(x + 3, Y + 5, W, H, 16, "#000", 'fill-opacity=".28"'); a.rect(x, Y, W, H, 16, "#fff", 'stroke="%s" stroke-width="4"' % GOLD); a.rect(x + 14, Y + 14, 34, 34, 9, GOLD); a.text(x + 31, Y + 39, str(i + 1), 23, INK, "b", "middle"); a.text(x + 58, Y + 38, topic, 19, TEAL, "b")
        for k, l in enumerate(q.split("\n")): assert width(l, 21, "b") <= W - 30, l; a.text(x + 17, Y + 79 + k * 29, l, 21, INK, "b")
        flow(a, ((x + W + 5, Y + H / 2), (x + W + G - 5, Y + H / 2)), GOLD, dim=.6); a.text(x + W + G / 2 - 3, Y + H / 2 - 17, "はい", 19, GOLD, "b", "middle")
        flow(a, ((cx, Y + H + 5), (cx, LY - 5)), "#C9D8D4", dim=.5); tag(a, cx, (Y + H + LY) / 2 - 5, "いいえ", 18, ink="#fff")
        lx = cx - L / 2; c = MINT if ic == "fabric" else "#C9D8D4"; a.rect(lx, LY, L, LH, 16, "#fff", 'fill-opacity=".09" stroke="%s" stroke-opacity=".85" stroke-width="2.5"' % c); a.rect(lx + 12, LY + 12, 42, 42, 10, "#fff")
        if ic == "server":
            for k in range(3): a.rect(lx + 20, LY + 19 + k * 10, 26, 8, 2.5, TEAL); a.add('<circle cx="%s" cy="%s" r="1.7" fill="#fff"/>' % (num(lx + 41), num(LY + 23 + k * 10)))
        elif ic == "grid":
            a.rect(lx + 20, LY + 20, 26, 26, 3, "none", 'stroke="%s" stroke-width="2.6"' % TEAL); a.rect(lx + 20, LY + 20, 26, 8, 2, TEAL); a.add('<path d="M%s %sv18M%s %sh26" stroke="%s" stroke-width="2.2"/>' % (num(lx + 31), num(LY + 28), num(lx + 20), num(LY + 37), TEAL))
        else: a.icon(ic, lx + 17, LY + 17, 32)
        size = min(20.5, 20.5 * (L - 74) / width(t, 20.5, "b")); a.text(lx + 64, LY + 40, t, size, "#fff", "b")
        for k, l in enumerate(d.split("\n")): assert width(l, 18, "s") <= L - 24, (l, width(l, 18, "s")); a.text(lx + 14, LY + 83 + k * 27, l, 18, MINT2, "s")
    x = X + 4 * (W + G); w = 1280 - 20 - x; a.rect(x + 3, Y + 5, w, LY + LH - Y, 18, "#000", 'fill-opacity=".28"'); a.rect(x, Y, w, LY + LH - Y, 18, "#fff", 'stroke="%s" stroke-width="5.5"' % MINT); m = x + w / 2; a.icon("fabric", m - 36, Y + 18, 72); a.text(m, Y + 122, "Microsoft", 23, INK, "b", "middle"); a.text(m, Y + 151, "Fabric", 23, INK, "b", "middle")
    for k, l in enumerate(("取り込みから", "レポートまで、", "1つの土台で", "作ります")): a.text(m, Y + 189 + k * 26, l, 18.5, TEAL, "b", "middle")
    for k, (ic, s) in enumerate((("data_factory", "取り込む"), ("plan", "入力する"), ("power_bi", "見る"))): a.icon(ic, x + 26, Y + 286 + k * 34, 27); a.text(x + 64, Y + 306 + k * 34, s, 18.5, INK, "s")
    a.text(36, 494, "このWorkshopの4つの業務は、右へ進みます。①の直接部門だけは、見るだけなので、Power BIで作ります。", 19, MINT2, "s"); close(a)


def card(a, x, y, w, h, icon, name, sub, tech="", accent=MINT, second=None):
    """An item: icon, plain name, what it does, and the name used in Fabric."""
    a.rect(x + 3, y + 5, w, h, 16, "#000", 'fill-opacity=".28"'); a.rect(x, y, w, h, 16, "#fff", 'stroke="%s" stroke-width="3.5"' % accent); tx = x + 16
    if icon == "chat":
        a.add('<path d="M%s %sh42a8 8 0 0 1 8 8v24a8 8 0 0 1 -8 8h-22l-13 12v-12h-7a8 8 0 0 1 -8 -8v-24a8 8 0 0 1 8 -8z" fill="%s"/>' % (num(x + 18), num(y + h / 2 - 27), TEAL)); tx = x + 80
        for k in range(3): a.add('<circle cx="%s" cy="%s" r="4" fill="#fff"/>' % (num(x + 26 + k * 13), num(y + h / 2 - 7)))
    elif icon: a.icon(icon, x + 10, y + (h - 62) / 2, 62); tx = x + 80
    room = x + w - tx - (50 if second else 8); size = min(25, 25 * room / width(name, 25, "b")); lines = [(name, size, INK, "b"), (sub, 18.5, GREY, "s")] + ([(tech, 17, TEAL, "s")] if tech else [])
    assert all(width(s, z, f) <= room + 1 for s, z, _, f in lines), (name, [round(width(s, z, f)) for s, z, _, f in lines], room)
    top = y + h / 2 - len(lines) * 14 + 22
    for k, (s, z, c, f) in enumerate(lines): a.text(tx, top + k * 28, s, z, c, f)
    if second: a.icon(second, x + w - 50, y + (h - 44) / 2, 44)


def architecture():
    a = Art("architecture", 1280, 1052, "全体の構成", "サンプルデータと連結会計のファイルを、レイクハウスとパイプラインで処理し、2つのモデルとOntologyで意味を決め、計画シート、レポート、変更の表、質問と答えで使う")
    ground(a, MINT, (.62, .32, .55), False, sparks=26); A, B, C, D = (24, 196), (272, 288), (616, 290), (962, 294); H = 104
    for (x, w), s in zip((A, B, C, D), ("元のデータ", "ためる・加工する", "意味を決める", "見る・入力する・たずねる")): a.rect(x, 20, w, 46, 13, "#fff", 'fill-opacity=".14"'); a.text(x + w / 2, 51, s, 22, "#fff", "b", "middle")
    for y0, y1, c, s, t in ((82, 334, MINT, "セッション2、3", "計画を集める"), (352, 802, GOLD, "セッション4", "照合して、直す"), (820, 950, SKY, "セッション5", "理由と影響をたずねる")):
        a.rect(12, y0, 1256, y1 - y0, 20, c, 'fill-opacity=".075" stroke="%s" stroke-opacity=".5" stroke-width="2" stroke-dasharray="7 7"' % c); a.pill(24, y0 + 13, s, 19, c, INK, 37, 15); a.text(30, y0 + 78, t, 20, "#fff", "s")
    y1, y2, yb, ya, y3, y4, y5, y6 = 96, 216, 158, 186, 386, 534, 682, 833; sat = 212
    flow(a, [(220, sat), (616, sat)], MINT); tag(a, 418, sat, "データを、モデルの中に入れる", 18)
    flow(a, [(906, sat), (934, sat), (934, y1 + 52), (962, y1 + 52)], MINT); flow(a, [(906, sat), (934, sat), (934, y2 + 52), (962, y2 + 52)], MINT)
    flow(a, [(194, ya + H), (194, y3 + 20), (272, y3 + 20)], GOLD); tag(a, 194, 343, "置く", 18)
    flow(a, [(220, y4 + 52), (240, y4 + 52), (240, y3 + 50), (272, y3 + 50)], GOLD)
    flow(a, [(416, y3 + H), (416, y4)], GOLD, True); flow(a, [(416, y4 + H), (416, y5)], GOLD); tag(a, 434, y4 + H + 22, "差の理由の行", 18, anchor="start")
    flow(a, [(560, y3 + 36), (616, y3 + 36)], GOLD); flow(a, [(560, y5 + 20), (588, y5 + 20), (588, y3 + 74), (616, y3 + 74)], LIME)
    flow(a, [(906, y3 + 52), (962, y3 + 52)], GOLD); flow(a, [(560, y5 + 48), (934, y5 + 48), (934, y4 + 52), (962, y4 + 52)], LIME)
    flow(a, [(560, y5 + 80), (962, y5 + 80)], LIME, True); tag(a, 761, y5 + 80, "画面で直した数字は、ここに残る", 18)
    flow(a, [(272, y3 + 82), (254, y3 + 82), (254, y6 + 52), (616, y6 + 52)], SKY); tag(a, 440, y6 + 52, "Ontologyで使う12の表", 18); flow(a, [(906, y6 + 52), (962, y6 + 52)], SKY)
    card(a, *A[:1], ya, A[1], H, None, "サンプルデータ", "30の表", "元のファイル 7つ", MINT); card(a, A[0], y4, A[1], H, None, "連結会計のファイル", "12月分、4社", "（想定の形）", GOLD)
    card(a, C[0], yb, C[1], H, "semantic_model", "モデル1", "コスト・見込み", "sm_sample_cost_plan", MINT)
    card(a, D[0], y1, D[1], H, "plan", "計画シート", "9枚。入力、承認、比較", "", MINT); card(a, D[0], y2, D[1], H, "report", "部門別コストレポート", "実績と予算の比較", "", MINT)
    card(a, B[0], y3, B[1], H, "lakehouse", "レイクハウス", "表とファイルの置き場所", "lh_sample_workshop", GOLD); card(a, C[0], y3, C[1], H, "semantic_model", "モデル2", "子会社（直接読む）", "sm_sample_subsidiary", GOLD); card(a, D[0], y3, D[1], H, "report", "照合とPL", "差の一覧、PL、KPI", "", GOLD)
    card(a, B[0], y4, B[1], H, "pipeline", "取り込み", "円に換算、照合", "pl_sample_monthly", GOLD, "notebook"); card(a, D[0], y4, D[1], H, "pipeline", "登録用のファイル", "直した行だけのCSV", "pl_sample_upload", LIME)
    card(a, B[0], y5, B[1], H, "sql_database", "SQLデータベース", "人が直す表", "sqldb_sample_workshop", LIME); card(a, D[0], y5, D[1], H, "plan", "変更の表", "経営管理が、画面で直す", "PowerTable", LIME)
    card(a, C[0], y6, C[1], H, "ontology", "Ontology", "言葉と、その関係", "ont_sample_mgmt", SKY); card(a, D[0], y6, D[1], H, "chat", "質問と答え", "日本語でたずねる", "Ontologyのエージェント", SKY)
    a.rect(12, 968, 1256, 66, 18, "#fff", 'fill-opacity=".1"'); a.text(30, 1008, "ほかに使うもの", 19, MINT, "b"); x = 184
    for ic, s in (("notebook", "始めの状態に戻す（2つ）"), ("notebook", "nb_sample_upload"), ("real_time_intelligence", "act_sample_files（停止中）"), ("report", "PLのコピー（2つ）")): a.icon(ic, x, 982, 38); x += 44 + a.text(x + 44, 1008, s, 18, "#fff", "s") + 22
    assert x < 1290, x
    close(a)


def timeline():
    a = Art("timeline", 1280, 404, "4時間の流れと、物語の時期", "0:00から4:00まで。セッション1は整理、2は間接部門コスト、3は見込みと予算、4は照合とPL、5は理由と影響、6は権限と費用、7は判定とPoCの計画。物語は、12月初めから4月の組織変更まで進む")
    ground(a, GOLD, (.5, .1, .55), False, sparks=14); X = lambda m: 40 + m * 5; y, h = 132, 96
    a.css.append(".head{animation:head 24s linear infinite}@keyframes head{from{transform:translateX(0)}to{transform:translateX(1200px)}}.flow{stroke-dasharray:.1 17.9;stroke-linecap:round;animation:flow 1.1s linear infinite}@keyframes flow{to{stroke-dashoffset:-18}}")
    seg = [(0, 10, "1", "", "", GOLD), (10, 55, "2", "間接部門コスト", "体験", MINT), (55, 105, "3", "見込みと予算", "体験、デモ", MINT), (105, 115, "", "", "", ""), (115, 160, "4", "照合とPL", "体験、デモ", MINT), (160, 185, "5", "理由と影響", "デモ、演習", SKY), (185, 195, "", "", "", ""), (195, 205, "6", "", "", GOLD), (205, 240, "7", "判定とPoC", "話し合い", GOLD)]
    assert all(p[1] == q[0] for p, q in zip(seg, seg[1:])) and seg[-1][1] == 240
    for s, e, k, name, kind, c in seg:
        x, w = X(s) + 1.5, (e - s) * 5 - 3
        if not k: a.rect(x, y + 16, w, h - 32, 8, "#fff", 'fill-opacity=".14"'); a.text(x + w / 2, y + h / 2 + 6, "休憩", 18, MINT2, "s", "middle"); continue
        a.rect(x, y, w, h, 14, c); a.text(x + w / 2 if w < 60 else x + 14, y + (62 if w < 60 else 43), k, 38, INK, "b", "middle" if w < 60 else "start")
        if name: a.text(x + 14, y + 78, name, 24 if w > 150 else 19.5, INK, "b"); a.text(x + w - 11, y + 33, kind, 18 if w > 150 else 15.5, INK, "s", "end")
    for m in (0, 10, 55, 105, 115, 160, 185, 195, 205, 240): a.text(X(m), y + h + 28, "%d:%02d" % divmod(m, 60), 18, MINT2, "s", "middle")
    for s, e, ics in ((10, 55, ("plan",)), (55, 105, ("plan", "semantic_model")), (115, 160, ("pipeline", "report", "plan")), (160, 185, ("ontology",))):
        for q, ic in enumerate(ics): a.icon(ic, X((s + e) / 2) - 29 * len(ics) + 58 * q + 3, 68, 54)
    a.text(X(0) + 14, 112, "整理", 19, GOLD, "b"); a.text(X(200), 112, "権限、費用", 19, GOLD, "b", "middle"); a.text(36, 50, "4時間の流れ", 26, "#fff", "b"); a.text(204, 49, "緑は体験が中心、青はデモが中心、黄色は説明と話し合い", 19, MINT2, "s")
    a.add('<g class="head"><path d="M40 %d V%d" stroke="#fff" stroke-width="3"/><path d="M31 %dh18l-9 13z" fill="#fff"/></g>' % (y - 6, y + h + 6, y - 18))
    a.rect(24, 282, 1232, 104, 16, "#fff", 'fill-opacity=".09"'); a.add('<path d="M130 314H1240" stroke="%s" stroke-opacity=".5" stroke-width="3"/><path class="flow" d="M130 314H1240" stroke="%s" stroke-width="6" fill="none"/>' % (GOLD, GOLD))
    for m, t, s in ((41, "12月初め", "11月までの実績が出た"), (85, "1月初め", "12月の実績が出た"), (133, "1月8日〜12日", "子会社の数字を照合する"), (179, "4月の前", "組織変更に備える"), (222, "この後", "PoCへ")): a.add('<circle cx="%s" cy="314" r="9" fill="%s" stroke="#052A24" stroke-width="3"/>' % (X(m), GOLD)); a.text(X(m), 345, t, 21, "#fff", "b", "middle"); a.text(X(m), 371, s, 18.5, MINT2, "s", "middle")
    a.text(40, 320, "物語の時期", 17, GOLD, "b")
    close(a)


def journey():
    st = S["step"]; keys = ["予算", "前回", "間接部門の入力", "12月の締め", "拠点の入力", "案2"]; v = [st[k]["total"] for k in keys]
    a = Art("journey", 1280, 516, "全社の営業利益の動き", "単位は百万円。" + "、".join("%s %s" % (k, n0(x)) for k, x in zip(keys, v)))
    ground(a, SKY, (.12, .2, .5), sparks=16); X = [116 + i * 209.6 for i in range(6)]; Y = [402 - (x - 5820) * .56 for x in v]
    for x0, x1, s, c in ((18, 429, "始め", "#C9D8D4"), (435, 639, "セッション2", MINT), (645, 1262, "セッション3", GOLD)): a.rect(x0, 18, x1 - x0, 480, 18, c, 'fill-opacity=".09"'); a.pill(x0 + 14, 32, s, 19, c, INK, 37, 15)
    a.defs.append('<linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s" stop-opacity=".5"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient><linearGradient id="ln" gradientUnits="userSpaceOnUse" x1="116" y1="0" x2="1164" y2="0"><stop offset="0" stop-color="#C9D8D4"/><stop offset=".4" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (MINT, MINT, MINT, GOLD))
    a.css.append(".pulse{stroke-dasharray:70 1230;animation:pulse 5.5s linear infinite}@keyframes pulse{from{stroke-dashoffset:70}to{stroke-dashoffset:-1230}}.ring{animation:ring 2.8s ease-out infinite;transform-box:fill-box;transform-origin:center}@keyframes ring{0%{transform:scale(.6);opacity:.9}100%{transform:scale(2.3);opacity:0}}")
    line = "M" + "L".join("%s %s" % (num(p), num(q)) for p, q in zip(X, Y)); a.add('<path d="%sL%s 414L%s 414Z" fill="url(#area)"/><path d="%s" fill="none" stroke="url(#ln)" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/><path class="pulse" d="%s" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>' % (line, X[-1], X[0], line, line))
    names = ["予算", "前回の見込み", "間接部門の入力後", "12月の締め後", "拠点の入力後", "案2の場合"]; why = ["年度の始めの数字", "前回までの見直し", "間接部門の費用が増える", "12月が実績に変わる", "東京の稼働率が下がる", "関西の稼働率が下がる"]
    for i in range(6):
        c = "#C9D8D4" if i < 2 else MINT if i == 2 else GOLD; a.add('<circle class="ring" cx="%s" cy="%s" r="14" fill="none" stroke="%s" stroke-width="3" style="animation-delay:%.1fs"/><circle cx="%s" cy="%s" r="12" fill="#052A24" stroke="%s" stroke-width="5.5"/>' % (num(X[i]), num(Y[i]), c, i * .45, num(X[i]), num(Y[i]), c))
        a.text(X[i], Y[i] - (40 if i == 1 else 28), n0(v[i]), 39, "#fff", "b", "middle"); a.text(X[i], 451, names[i], 22, "#fff", "b", "middle"); a.text(X[i], 480, why[i], 18.5, MINT2, "s", "middle")
        if i: a.pill((X[i] + X[i - 1]) / 2 - (14 if i == 1 else 0), (Y[i] + Y[i - 1]) / 2 + 22, "−" + n0(v[i - 1] - v[i]), 22, "#052A24", GOLD if i > 2 else MINT if i == 2 else "#C9D8D4", 38, 15, "middle")
    a.text(1246, 57, "百万円。変化が見えるように、縦を拡大", 18, MINT2, "s", "end")
    close(a)


SESSIONS = [
    (1, "4テーマの整理", "0:00〜0:10", "10分", "説明", "4つの業務は、どこが違うか", (("plan", "Plan"), ("power_bi", "Power BI"), ("ontology", "Ontology")), GOLD),
    (2, "間接部門コストの入力と承認", "0:10〜0:55", "45分", "体験", "Excelの配布と回収をやめても、入力、確認、集計が回るか", (("plan", "Plan"), ("semantic_model", "Semantic model")), MINT),
    (3, "全社の見込みと、来年度の予算", "0:55〜1:45", "50分", "体験、デモ", "見込みの更新、案の比較、年次予算を、同じ画面で回せるか", (("plan", "Plan"), ("semantic_model", "Semantic model")), MINT),
    (4, "照合とPL、変更への対応", "1:55〜2:40", "45分", "体験、デモ", "どこまで自動にできるか。変更に、経営管理の担当者だけで対応できるか", (("pipeline", "Pipeline"), ("lakehouse", "Lakehouse"), ("plan", "PowerTable"), ("report", "Report")), LIME),
    (5, "理由と影響をたどる", "2:40〜3:05", "25分", "デモ、演習", "差の理由と、組織変更の影響を、すぐに説明できるか", (("ontology", "Ontology"), ("lakehouse", "Lakehouse")), SKY),
    (6, "権限、費用、制約", "3:15〜3:25", "10分", "説明", "本番で、何に気をつけるか", (("workspace", "Workspace"), ("one_lake", "OneLake")), GOLD),
    (7, "判定、効果の試算、PoCの計画", "3:25〜4:00", "35分", "話し合い", "何で作り、効果はどのくらいで、PoCで何を確かめるか", (("fabric", "Fabric"),), GOLD)]


def session(k):
    k, title, time, mins, kind, ask, icons, c = SESSIONS[k - 1]
    a = Art("session-%d" % k, 1280, 204, "セッション%d　%s" % (k, title), "%s、%s、%s。答えること：%s" % (time, mins, kind, ask)); ground(a, c, (.9, .4, .42), sparks=12)
    a.defs.append('<linearGradient id="ng" gradientUnits="userSpaceOnUse" x1="0" y1="30" x2="0" y2="170"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="%s"/></linearGradient>' % c); a.css.append(".edge{animation:edge 3.6s ease-in-out infinite}@keyframes edge{50%{opacity:.35}}")
    a.rect(0, 0, 14, 204, 0, c, 'class="edge"'); big(a, 42, 162, str(k), 164, "url(#ng)"); x = 176
    w = a.pill(x, 26, "セッション%d" % k, 20, c, INK, 40, 17); w += 14 + a.text(x + w + 14, 54, "%s（%s）" % (time, mins), 23, "#fff", "s"); a.text(x + w + 18, 54, kind, 23, c, "b")
    a.text(x, 122, title, 46, "#fff", "b"); a.text(x, 170, "答えること", 19, c, "b"); a.text(x + 112, 170, ask, 23, "#fff", "s")
    for i, (ic, s) in enumerate(reversed(icons)): cx = 1196 - i * 112; a.rect(cx - 42, 24, 84, 84, 21, "#fff"); a.icon(ic, cx - 33, 33, 66); a.text(cx, 134, s, 17.5, "#fff", "s", "middle")
    close(a)


def ontology():
    a = Art("ontology", 1280, 770, "Ontologyに登録した言葉と、その関係", "11の要素と14の関係。質問1は差の理由から、見込み、連結会計の数字、担当者へ。質問2は、組織変更と、組織変更で直すものから、組織へたどる")
    ground(a, SKY, (.55, .45, .5), False, sparks=22); W, H = 226, 82
    P = {"差の理由": (137, 368, 8), "見込み": (420, 238, 84), "連結会計の数字": (420, 498, 72), "科目": (622, 368, 40), "組織": (850, 368, 35), "組織変更": (1143, 212, 7), "組織変更で直すもの": (1143, 316, 197), "来年度の予算": (1143, 420, 12), "帳票": (1143, 524, 9), "担当の割り当て": (850, 626, 59), "担当者": (137, 626, 37)}
    side = lambda n, right: (P[n][0] + (W / 2 if n != "科目" else 78) * (1 if right else -1), P[n][1])
    rel = [("見込み", "組織"), ("見込み", "科目"), ("連結会計の数字", "組織"), ("連結会計の数字", "科目"), ("差の理由", "見込み"), ("差の理由", "連結会計の数字"), ("差の理由", "担当者"), ("組織変更", "組織"), ("組織変更", "組織"), ("来年度の予算", "組織"), ("担当の割り当て", "組織"), ("担当の割り当て", "担当者"), ("組織変更で直すもの", "組織"), ("組織", "帳票")]
    assert len(P) == 11 and len(rel) == 14
    a.css.append(".flow{stroke-dasharray:.1 17.9;stroke-linecap:round;animation:flow 1.1s linear infinite}@keyframes flow{to{stroke-dashoffset:-18}}")
    def bend(p, q, c, lit):
        """A curve that leaves and arrives level."""
        m = (p[0] + q[0]) / 2; d = "M%s %sC%s %s %s %s %s %s" % tuple(num(v) for v in (*p, m, p[1], m, q[1], *q)); a.add('<path d="%s" fill="none" stroke="%s" stroke-opacity="%s" stroke-width="3"/>' % (d, c, .5 if lit else .55))
        if lit: a.add('<path class="flow" d="%s" fill="none" stroke="%s" stroke-width="7"/><path d="M0 0L-14 -8.5V8.5Z" fill="%s" transform="translate(%s %s) rotate(%d)"/>' % (d, c, c, num(q[0]), num(q[1]), 0 if q[0] > p[0] else 180))
    G = "#9FC4BC"; ox, oy = side("組織", True)
    bend((250, 354), (303, 238), GOLD, True); bend((250, 382), (303, 498), GOLD, True); flow(a, [(137, 409), (137, 585)], GOLD)
    for n, y, c, lit in (("来年度の予算", 390, G, False), ("帳票", 400, G, False), ("組織変更で直すもの", 375, MINT, True), ("組織変更", 356, MINT, True)): bend(side(n, False), (ox + (4 if lit else 0), y), c, lit)
    bend((side("組織変更", False)[0], 194), (ox + 4, 337), MINT, True)
    for n, y in (("見込み", 350), ("連結会計の数字", 386)):
        a.add('<path d="M%s %sC%s %s %s %s %s %s" fill="none" stroke="%s" stroke-opacity=".55" stroke-width="3"/>' % (533, P[n][1] + (14 if y < 368 else -14), 575, P[n][1] + (14 if y < 368 else -14), 560, y + 2, 544, y + 2, G)); a.add('<path d="M533 %s C660 %s 700 %s 737 %s" fill="none" stroke="%s" stroke-opacity=".55" stroke-width="3"/>' % (P[n][1] - (8 if y < 368 else -8), P[n][1] - (8 if y < 368 else -8), y, y, G))
    a.add('<path d="M850 409V585M737 626H250" fill="none" stroke="%s" stroke-opacity=".55" stroke-width="3"/>' % G)
    for n, (x, y, rows) in P.items():
        c = GOLD if n == "差の理由" else MINT if n in ("組織変更で直すもの", "組織変更") else "#fff"; w = W if n != "科目" else 156; hub = n == "組織"
        a.rect(x - w / 2 + 3, y - H / 2 + 5, w, H, 18, "#000", 'fill-opacity=".3"'); a.rect(x - w / 2, y - H / 2, w, H, 18, TEAL if hub else "#fff", 'stroke="%s" stroke-width="4.5"' % c)
        a.text(x, y - 1, n, 24 if len(n) < 9 else 21.5, "#fff" if hub else INK, "b", "middle"); a.text(x, y + 27, "%d行" % rows, 18.5, MINT2 if hub else GREY, "s", "middle")
    a.icon("ontology", 26, 20, 58); a.text(96, 60, "要素11、関係14、答え方のルール7", 28, "#fff", "b")
    for y, c, k, s in ((92, GOLD, "質問1", "タイ社の12月のコンサルティング売上が、見込みと連結会計で違うのはなぜですか"), (136, MINT, "質問2", "採用と人材開発を4月1日に統合すると、どこを直す必要がありますか")): w = a.pill(26, y, k, 19, c, INK, 37, 15); a.text(40 + w, y + 27, s, 21.5, "#fff", "s")
    a.rect(16, 688, 1248, 64, 16, "#fff", 'fill-opacity=".1"'); a.text(640, 728, "黄色は質問1、緑は質問2でたどる関係。元になる表は、レイクハウスにあります", 21, "#fff", "s", "middle")
    close(a)


def accuracy():
    a = Art("accuracy", 1280, 284, "Ontologyの答えの正しさの目安", "正しい答えの割合の目安は、当日の2つの質問も、ほかの114問も、約95パーセント。20回に1回は、間違えることがある。自社で使うときは、質問を集め、正しい答えを計算し、業務のわかる人が読む")
    ground(a, MINT, (.86, .4, .4), False, sparks=14); a.css.append(".dot{animation:dot 6s ease-in-out infinite}@keyframes dot{0%,12%,100%{opacity:1}6%{opacity:.45}}")
    a.text(30, 48, "正しい答えの割合の目安", 26, "#fff", "b"); w = a.text(30, 138, "約", 40, "#fff", "b"); a.text(38 + w, 138, "95%", 84, "#fff", "b")
    for i, s in enumerate(("当日の2つの質問も、", "ほかの114問も")): a.text(30, 178 + i * 30, s, 21, MINT2, "s")
    for i in range(20):
        x, y = 322 + i % 10 * 57, 92 + i // 10 * 57
        if i < 19: a.add('<circle class="dot" style="animation-delay:%.2fs" cx="%d" cy="%d" r="21" fill="%s"/><path d="M%d %dl6.5 7L%d %d" fill="none" stroke="%s" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>' % (i * .16, x, y, SKY, x - 9, y + 1, x + 10, y - 8, INK))
        else: a.add('<circle cx="%d" cy="%d" r="20" fill="none" stroke="%s" stroke-width="3.5" stroke-dasharray="6 5"/>' % (x, y, GOLD))
    a.text(300, 208, "20回に1回は、間違えることがあります", 22, "#fff", "b")
    a.text(30, 258, "答えはAIが作るので、毎回少し変わります。大事な数字は、元の画面で確かめます。", 21, MINT2, "s")
    a.rect(924, 28, 330, 228, 20, "#fff", 'fill-opacity=".1" stroke="%s" stroke-width="2.5"' % GOLD); a.text(1089, 72, "自社で使うとき", 24, GOLD, "b", "middle")
    for i, t in enumerate(("聞きたいことを集める", "正しい答えを計算する", "業務のわかる人が読む")): y = 118 + i * 50; a.add('<circle cx="962" cy="%d" r="17" fill="%s"/>' % (y, GOLD)); a.text(962, y + 7, str(i + 1), 20, INK, "b", "middle"); a.text(992, y + 8, t, 22, "#fff", "b")
    close(a)


def window(a, x, y, w, title, icon, src, xs, ys, marks=(), accent=MINT, h=None):
    """A photo of the real screen in a frame. xs, ys: the parts kept, marks: what to look at, all in pixels of the photo. Returns the y below the frame."""
    from PIL import Image, ImageDraw
    im = Image.open(next((ROOT / "fabric").glob(src))).convert("RGB"); G = 14; W0 = sum(q - p for p, q in xs) + G * (len(xs) - 1); H0 = sum(q - p for p, q in ys) + G * (len(ys) - 1)
    out = Image.new("RGB", (W0, H0), "white"); d = ImageDraw.Draw(out); px, py, at = [], [], 0
    for p, q in xs: px.append((p, q, at)); at += q - p + G
    at = 0
    for p, q in ys: py.append((p, q, at)); at += q - p + G
    for p, q, u in px:
        for m, n, v in py: out.paste(im.crop((p, m, q, n)), (u, v))
    for _, _, u in px[1:]: d.line([(u - G / 2 + (3 if k % 2 else -3), k * 6) for k in range(H0 // 6 + 2)], fill=(150, 160, 156), width=1)
    for _, _, v in py[1:]: d.line([(k * 6, v - G / 2 + (3 if k % 2 else -3)) for k in range(W0 // 6 + 2)], fill=(150, 160, 156), width=1)
    b = io.BytesIO(); out.quantize(128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(b, "PNG", optimize=True)
    k, head = w / W0, 54; ih = H0 * k; h = h or head + ih; cid = "w%d" % len(a.defs)
    a.defs.append('<clipPath id="%s"><rect x="%s" y="%s" width="%s" height="%s" rx="16"/></clipPath>' % (cid, num(x), num(y), num(w), num(h)))
    a.rect(x + 4, y + 7, w, h, 16, "#000", 'fill-opacity=".35"'); a.add('<g clip-path="url(#%s)">' % cid); a.rect(x, y, w, h, 0, "#fff"); a.rect(x, y, w, head, 0, "#052A24")
    a.add('<image x="%s" y="%s" width="%s" height="%s" href="data:image/png;base64,%s"/></g>' % (num(x), num(y + head), num(w), num(ih), base64.b64encode(b.getvalue()).decode()))
    a.rect(x, y, w, h, 16, "none", 'stroke="%s" stroke-width="3"' % accent); a.rect(x + 10, y + 8, 38, 38, 10, "#fff"); a.icon(icon, x + 13, y + 11, 32); size = min(22, 22 * (w - 74) / width(title, 22, "b")); assert size > 17, (title, size); a.text(x + 60, y + 35, title, size, "#fff", "b")
    if ".look{" not in "".join(a.css): a.css.append(".look{animation:look 2.4s ease-in-out infinite}@keyframes look{50%{stroke-width:9;stroke-opacity:.45}}")
    X = lambda v: x + k * next(u + v - p for p, q, u in px if p <= v <= q); Y = lambda v: y + head + k * next(u + v - p for p, q, u in py if p <= v <= q)
    for l, t, r_, b_ in marks: a.add('<rect class="look" x="%s" y="%s" width="%s" height="%s" rx="7" fill="none" stroke="#E8A200" stroke-width="4"/>' % (num(X(l) - 3), num(Y(t) - 3), num((r_ - l) * k + 6), num((b_ - t) * k + 6)))
    return y + h


def company():
    st = S["step"]["前回"]; v = [st["site"], -abs(st["hq"]), -abs(st["bu"]), st["sub"]]; assert sum(v) == st["total"], (v, st)
    a = Art("company", 1280, 466, "題材の会社「サンプル社」", "国内5拠点、12の間接部門、10の直接部門、海外子会社4社。4つの数字を足すと、全社の営業利益になる"); ground(a, MINT, (.5, .9, .6), False, sparks=18)
    a.icon("fabric", 28, 22, 44); a.text(84, 54, "題材の会社「サンプル社」", 28, "#fff", "b"); a.text(424, 53, "コンサルタント2,016名、単体の売上 約470億円の、架空のコンサルティング会社", 20, MINT2, "s")
    for i, (n, sub, who, ses, ic, c) in enumerate((("国内5拠点の利益", "東京、関西、中部、\n九州、北海道", "拠点の担当者が入力", "セッション3", "plan", MINT), ("12の間接部門の費用", "採用、社内ITなど、\n管理と支援の部門", "部門の担当者が入力", "セッション2", "plan", MINT), ("10の直接部門の費用", "製造BU、金融BUなど、\nお客様を担当する部門", "見るだけ", "セッション4", "report", GOLD), ("海外子会社4社の利益", "マレーシア、タイ、\nインドネシア、ベトナム", "子会社が、現地通貨で入力", "セッション2、4", "plan", LIME))):
        x = 24 + i * 311; a.rect(x, 82, 299, 244, 18, "#fff", 'fill-opacity=".09" stroke="%s" stroke-opacity=".8" stroke-width="2.5"' % c); a.rect(x + 16, 98, 52, 52, 14, "#fff"); a.icon(ic, x + 21, 103, 42); a.pill(x + 283, 106, ses, 17.5, c, INK, 35, 14, "end")
        a.text(x + 18, 184, n, 25, "#fff", "b")
        for k, l in enumerate(sub.split("\n")): a.text(x + 18, 212 + k * 25, l, 18.5, MINT2, "s")
        a.text(x + 16, 285, ("+" if v[i] > 0 else "−") + n0(abs(v[i])), 40, c, "b"); a.text(x + 18, 313, who, 18.5, "#fff", "s")
        flow(a, [(x + 150, 328), (x + 150, 360)], c)
    a.rect(24, 366, 1232, 80, 20, "#fff"); a.icon("semantic_model", 40, 377, 58); a.text(112, 416, "全社の営業利益（前回の見込み、FY27）", 25, INK, "b"); a.text(1232, 422, "%s 百万円" % n0(st["total"]), 42, TEAL, "b", "end"); a.text(610, 415, "4つを足した数字。1つ直すと、ここが変わる", 19, GREY, "s")
    close(a)


def screens_2():
    a = Art("screens-2", 1280, 456, "セッション2の画面", "左は、採用部門の担当者が、採用費の1月と2月を直したところ。右は、経営管理が、総務・ファシリティを差し戻したところ"); ground(a, MINT, (.5, .1, .6), False, sparks=16); L, H = (57, 215), 416
    window(a, 20, 20, 610, "担当者：1月と2月の採用費を直す", "plan", "planning/screens/s2_07_*", [L, (720, 1178)], [(141, 212), (464, 749)], [(783, 568, 908, 593)], MINT, H); window(a, 650, 20, 610, "経営管理：一覧で見て、1部門を差し戻す", "plan", "planning/screens/s2_10_*", [L, (972, 1178), (1560, 1752)], [(141, 212), (291, 551)], [(1575, 473, 1750, 499)], MINT, H); close(a)


def screens_3():
    a = Art("screens-3", 1280, 870, "セッション3の画面", "関西支社の月次見込み、3つの案の比較、来年度の予算"); ground(a, MINT, (.5, .5, .6), False, sparks=22); k = S["kansai"]; st = S["step"]
    window(a, 20, 20, 560, "拠点：人数と稼働率を入れる", "plan", "planning/screens/s3_08_*", [(57, 247), (760, 1080)], [(141, 212), (359, 671)], [(824, 645, 1075, 669)], MINT, 484); y = window(a, 600, 20, 660, "経営管理：3つの案を、並べて比べる", "plan", "planning/screens/s3_10_*", [(228, 862)], [(136, 424)], [(462, 345, 851, 370), (462, 396, 851, 421)], MINT)
    a.rect(600, y + 18, 660, 504 - y - 18, 16, "#fff", 'fill-opacity=".12" stroke="%s" stroke-width="2"' % GOLD); y += 8; d1, d2 = k["案1"]["profit"] - k["案2"]["profit"], st["案2"]["total"] - st["案1"]["total"]; assert d1 == 18 and d2 == 25
    a.text(622, y + 54, "案1と比べると、案2は、拠点だけなら利益が%d少なく、" % d1, 21.5, "#fff", "b"); a.text(622, y + 86, "全社で見ると%d多い。見る範囲で、答えが変わる" % d2, 21.5, GOLD, "b")
    window(a, 20, 526, 1240, "来年度の予算：5拠点を1枚に集めて、目標の19,150に合わせる（百万円）", "plan", "planning/screens/s3_20_*", [(57, 166), (616, 1316)], [(133, 312)], [(770, 156, 850, 309)], GOLD); close(a)


def screens_4():
    a = Art("screens-4", 1280, 1120, "セッション4の画面", "見込みと連結会計の照合の一覧、配賦率の変更、直した後の事業別PL"); ground(a, LIME, (.5, .5, .6), False, sparks=26)
    y = window(a, 20, 20, 1240, "照合：72行のうち、差のある8行だけが出る。理由も、同じ行に残る", "report", "subsidiaries/screens/s4_11_*", [(96, 1560)], [(8, 684)], [(838, 118, 1185, 224), (806, 302, 1302, 676)], GOLD)
    window(a, 20, y + 20, 600, "変更の表：経営管理が、配賦率を直す", "plan", "subsidiaries/screens/s4_C08_*", [(220, 680)], [(88, 378)], [(563, 169, 671, 227)], LIME, 432); window(a, 640, y + 20, 620, "事業別PL：1分ほどで、利益が変わる", "report", "subsidiaries/screens/s4_12_*", [(960, 1520)], [(140, 481)], [(1006, 240, 1482, 382)], LIME, 432); close(a)


def screens_5():
    a = Art("screens-5", 1280, 690, "セッション5の画面", "Ontologyのエージェントに、2つの質問をした答え"); ground(a, SKY, (.8, .3, .5), False, sparks=22)
    window(a, 20, 20, 440, "質問1：なぜ違うのか", "ontology", "subsidiaries/screens/s5_03_*", [(988, 1345)], [(57, 536)], [(1012, 242, 1330, 302)], GOLD, 650); window(a, 480, 20, 440, "質問2：どこを直すのか", "ontology", "subsidiaries/screens/s5_05_*後半*", [(988, 1345)], [(80, 500)], [(1000, q - 11, w_, q + 11) for q, w_ in ((150, 1160), (214, 1174), (278, 1120), (342, 1120), (446, 1148))], MINT, 650); x = 944
    a.text(x, 62, "見る所", 28, "#fff", "b"); y = 84
    for c, t, ls in ((GOLD, "質問1", ("数字は、照合の一覧と同じ。", "理由、記録した人、", "日付まで答える")), (MINT, "質問2", ("直すものが、5つに分かれて", "出る。人と帳票は、2つの", "部門を合わせた数")), ("#fff", "根拠", ("「Reasoning」を開くと、", "使った検索が見られる")), ("#fff", "注意", ("答えはAIが作る。大事な", "数字は、元の画面で確かめる"))):
        h = 50 + len(ls) * 29; a.rect(x, y, 316, h, 14, "#fff", 'fill-opacity=".1"'); a.rect(x, y, 6, h, 3, c); a.text(x + 20, y + 32, t, 20, c, "b"); [a.text(x + 20, y + 62 + i * 29, l, 20, "#fff", "s") for i, l in enumerate(ls)]; y += h + 12
    assert y < 690, y
    close(a)


def rebuild():
    a = Art("rebuild", 1280, 400, "空のフォルダーから、環境を作る流れ", "手順は15。土台、計画シートとレポート、照合とPL、変更の表、Ontology、戻して確かめる、の順。処理の合計は約22分。画面の操作と、数字の確認も入れると、70分以上"); ground(a, MINT, (.1, .3, .5), False, sparks=18); sec = lambda m, s_: m * 60 + s_
    P = [("土台を作る", "lakehouse", MINT, ((1, "道具とデータ", 0), (2, "環境の値", 0), (3, "置き場所を作る", 29), (4, "データを置く", 11))), ("計画シート", "plan", MINT, ((5, "モデル1", 142), (6, "計画シート9枚", 223), (7, "コストレポート", 18))), ("照合とPL", "pipeline", GOLD, ((8, "モデル2", 23), (9, "表を作る", 139), (10, "レポート", 66), (11, "取り込み", 117))), ("変更の表", "sql_database", LIME, ((12, "接続と画面", 103),)), ("Ontology", "ontology", SKY, ((13, "言葉と関係", 87),)), ("確かめる", "notebook", GOLD, ((14, "戻す仕組み", 19), (15, "戻して確かめる", 318)))]
    tot = sum(t for *_, q in P for _, _, t in q); assert round(tot / 60) == 22 and sum(len(q) for *_, q in P) == 15
    a.text(30, 54, "手順は15。70分以上をみておく", 28, "#fff", "b"); a.text(566, 53, "処理だけなら約%d分。画面の操作と、数字の確認の時間が、ほかにかかります" % round(tot / 60), 19, MINT2, "s")
    for i, (n, ic, c, q) in enumerate(P):
        x = 20 + i * 208.5; a.rect(x, 80, 197, 300, 18, "#fff", 'fill-opacity=".09" stroke="%s" stroke-opacity=".8" stroke-width="2.5"' % c); a.rect(x + 14, 96, 54, 54, 14, "#fff"); a.icon(ic, x + 19, 101, 44); t = sum(z for *_, z in q); a.text(x + 184, 130, "%d分%02d秒" % divmod(t, 60) if t >= 60 else "%d秒" % t, 19, c, "b", "end"); a.text(x + 16, 184, n, 25, "#fff", "b")
        for k, (m, s_, _) in enumerate(q): a.add('<circle cx="%s" cy="%s" r="15" fill="%s"/>' % (num(x + 30), 217 + k * 40, c)); a.text(x + 30, 224 + k * 40, str(m), 17, INK, "b", "middle"); a.text(x + 54, 224 + k * 40, s_, 18.5 if len(s_) < 7 else 18, "#fff", "s")
        if i < 5: flow(a, [(x + 198, 123), (x + 208.5, 123)], c)
    close(a)


def agents():
    a = Art("agents", 1280, 396, "AIエージェントに頼む流れ", "GitHub Copilot、Codex、Claude Codeのどれかにプロンプトを貼ると、AIが準備、確認、作成、仕上げを順番に進める。貼った後に人がすることは、サインイン、返事、接続を作る、画面を見る、の4つ"); ground(a, MINT, (.12, .3, .5), False, sparks=18)
    a.text(30, 54, "プロンプトを貼った後、人がすることは4つ", 28, "#fff", "b"); x = 1252
    for n in ("Claude Code", "Codex", "GitHub Copilot"): x -= a.pill(x, 24, n, 19, "#fff", INK, 40, 17, "end") + 10
    for y, c, ls in ((84, MINT, ("AIが", "すること")), (258, LIME, ("人が", "すること"))):
        a.rect(16, y, 1248, 122, 18, c, 'fill-opacity=".1"'); a.rect(16, y, 7, 122, 3, c); [a.text(36, y + 56 + i * 29, l, 21, c, "b") for i, l in enumerate(ls)]
    H = [("プロンプトを貼る", ("作る場所を書いて、", "ツールに貼る")), ("サインインする", ("ブラウザーで1回。", "AIには任せない")), ("返事をする", ("場所を見てから、", "「進めてよい」")), ("接続を作る", ("画面で1回。前に", "作ったなら要らない")), ("画面を見る", ("計画シートなどの", "数字を確かめる"))]
    P = [("notebook", "準備", "手順1", ("部品を入れて、", "データを検算する")), ("workspace", "見せる", "手順2", ("つながる先と、", "フォルダーの中身")), ("plan", "作る", "手順3〜11", ("計画シート、", "レポート、照合")), ("ontology", "仕上げ", "手順12〜15", ("変更の表、Ontology、", "数字の確認"))]
    for i in range(5):
        h = 248 + i * 226
        if i < 4: flow(a, [(h + 56, 268), (h + 56, 198)], LIME); flow(a, [(h + 170, 196), (h + 170, 266)], MINT)
    for i, (n, ls) in enumerate(H):
        x = 248 + i * 226 - 101; a.rect(x, 268, 202, 102, 14, "#fff", 'stroke="%s" stroke-width="3"' % LIME); w = a.text(x + 14, 299, n, 21, INK, "b"); assert w < 176, n; [a.text(x + 14, 328 + k * 25, l, 18, GREY, "s") for k, l in enumerate(ls)]
    for i, (ic, n, s, ls) in enumerate(P):
        x = 361 + i * 226 - 105; a.rect(x, 94, 210, 102, 14, "#fff", 'stroke="%s" stroke-width="3"' % MINT); a.icon(ic, x + 12, 102, 30); a.text(x + 48, 125, n, 21, INK, "b"); a.text(x + 198, 124, s, 16, TEAL, "s", "end"); [a.text(x + 14, 154 + k * 25, l, 18, GREY, "s") for k, l in enumerate(ls)]
    close(a)


NAV = [("architecture", "全体の構成", "one_lake"), ("scenario", "シナリオ", "plan"), ("ontology", "Ontology", "ontology"), ("materials", "資料", "folder"), ("rebuild", "環境を作る", "notebook"), ("check", "開く前の確認", "workspace")]


def nav():
    for n, s, ic in NAV:
        a = Art("nav-" + n, 208, 60, s, s + "の章へ"); a.defs.append('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#083D35"/><stop offset="1" stop-color="#16866F"/></linearGradient>'); a.rect(1, 1, 206, 58, 29, "url(#bg)", 'stroke="%s" stroke-width="2"' % MINT); a.add('<circle cx="31" cy="30" r="22" fill="#fff"/>'); a.icon(ic, 15, 14, 32); a.text(64, 38, s, 21, "#fff", "b"); a.save()


def divider():
    a = Art("divider", 1280, 12, "区切り", "章の区切りの線"); a.css.append(".r{animation:r 7s linear infinite}@keyframes r{from{transform:translateX(-300px)}to{transform:translateX(1280px)}}")
    a.defs.append('<linearGradient id="b" x1="0" x2="1"><stop offset="0" stop-color="%s"/><stop offset=".35" stop-color="%s"/><stop offset=".65" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient><linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><clipPath id="c"><rect y="3" width="1280" height="6" rx="3"/></clipPath>' % (TEAL, MINT, GOLD, TEAL))
    a.add('<g clip-path="url(#c)"><rect y="3" width="1280" height="6" fill="url(#b)"/><rect class="r" y="3" width="300" height="6" fill="url(#l)"/></g>'); a.save()


def footer():
    a = Art("footer", 1280, 148, "Fabric Planning Workshop", "終わりの飾り"); ground(a, MINT, (.2, .5, .5), sparks=16); a.rect(36, 34, 80, 80, 20, "#fff"); a.icon("fabric", 47, 45, 58); glint(a, "tg", 140, 700); big(a, 140, 84, "Fabric Planning Workshop", 42, "url(#tg)"); a.text(142, 118, "数字は、すべて架空の会社のものです。アイコンは、Microsoft Fabricの公式のものです。", 19, MINT2, "s"); close(a)


PICTURES = {"hero": hero, "stats": stats, "types": types, "process28": process28, "fit": fit, "choose": choose, "architecture": architecture, "timeline": timeline, "journey": journey, "company": company, "screens-2": screens_2, "screens-3": screens_3, "screens-4": screens_4, "screens-5": screens_5, "rebuild": rebuild, "agents": agents, "ontology": ontology, "accuracy": accuracy, "nav": nav, "divider": divider, "footer": footer, **{"session-%d" % k: (lambda k=k: session(k)) for k in range(1, 8)}}
if __name__ == "__main__":
    for name in sys.argv[1:] or PICTURES: PICTURES[name]()
