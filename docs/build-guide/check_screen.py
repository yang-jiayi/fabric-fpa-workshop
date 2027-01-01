# -*- coding: utf-8 -*-
"""ブラウザー（Edge）で全部の画面を開き、はみ出し、重なり、文字切れ、小さすぎる文字、文字と背景の明るさの差、外部の読み込み、動き、印刷を調べる。

usage: python docs/build-guide/check_screen.py [写真とPDFの保存先]    （要るもの：playwright、pymupdf、numpy、pillow、Microsoft Edge）
       python docs/build-guide/check_screen.py --fit                  あふれない範囲で、いちばん大きい文字の倍率を画面ごとに探し、fit.json に書く（そのあと build.py を動かす）
"""
import io, json, os, pathlib, sys, tempfile

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent; URL = (HERE / "index.html").as_uri(); OUT = next((a for a in sys.argv[1:] if not a.startswith("-")), None)
SIZES = ((1920, 1080), (1366, 768)); SCALE = json.loads((HERE / "fit.json").read_text(encoding="utf-8"))
LAYOUT = """() => {
  const s = document.querySelector('.slide.on'), k = s.getBoundingClientRect().width / 1920, S = s.getBoundingClientRect(), out = [];
  const r = e => { const b = e.getBoundingClientRect(); return { l: (b.left - S.left) / k, t: (b.top - S.top) / k, r: (b.right - S.left) / k, b: (b.bottom - S.top) / k }; };
  const name = e => (e.tagName + '.' + (e.className.baseVal ?? e.className) + ' ' + (e.textContent || '').trim().slice(0, 26)).replace(/\\s+/g, ' ');
  const body = s.querySelector('.body'), foot = s.querySelector('.foot'), cover = s.matches('.cover'), limit = cover ? 1022 : r(foot).t;
  const deco = e => e.closest('.ribbon, .glow, .hub > i') || (cover && e === body);   // 布の飾りは、画面の端まであってよい
  for (const e of s.querySelectorAll('*')) {
    if (e.closest('defs, symbol') || deco(e) || !e.getClientRects().length) continue; const q = r(e);
    if (q.l < 39 || q.r > 1881 || q.t < 0) out.push('横のはみ出し: ' + name(e));
    if (body.contains(e) && e !== body && q.b > limit + 1) out.push('下のはみ出し ' + Math.round(q.b - limit) + ': ' + name(e));
    if (!(e instanceof SVGElement) && e.clientWidth && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 2) && getComputedStyle(e).display !== 'inline' && !e.matches('.slide, .slide > header, .no')) out.push('中身が入りきらない: ' + name(e) + ' ' + e.scrollWidth + '/' + e.clientWidth + ' ' + e.scrollHeight + '/' + e.clientHeight);
  }
  const hit = (a, b, m) => a.l < b.r - m && b.l < a.r - m && a.t < b.b - m && b.t < a.b - m;
  for (const p of [body, ...s.querySelectorAll('.stack, .cols, .box, header')]) { const c = [...p.children].filter(e => e.getClientRects().length && !deco(e)); for (let i = 0; i < c.length; i++) for (let j = i + 1; j < c.length; j++) if (getComputedStyle(c[i]).display !== 'inline' && getComputedStyle(c[j]).display !== 'inline' && hit(r(c[i]), r(c[j]), 1)) out.push('重なり: ' + name(c[i]) + ' × ' + name(c[j])); }
  for (const g of s.querySelectorAll('svg.fig')) {
    const G = r(g), t = [...g.querySelectorAll('text')].filter(e => e.textContent.trim()), box = [...g.querySelectorAll('rect')], R = t.map(r);
    t.forEach((e, i) => { const q = R[i]; if (q.l < G.l - 1 || q.r > G.r + 1 || q.t < G.t - 4 || q.b > G.b + 4) out.push('図からはみ出す文字: ' + name(e)); for (let j = i + 1; j < t.length; j++) if (hit(q, R[j], 3) && Math.min(q.b, R[j].b) - Math.max(q.t, R[j].t) > 9) out.push('図の文字の重なり: ' + name(e) + ' × ' + name(t[j]));
      for (const x of box) { const b = r(x), cx = (q.l + q.r) / 2, cy = (q.t + q.b) / 2; if (cx > b.l && cx < b.r && cy > b.t && cy < b.b && (q.l < b.l - 1 || q.r > b.r + 1)) out.push('箱からはみ出す文字 ' + Math.round(Math.max(b.l - q.l, q.r - b.r)) + ': ' + name(e)); } });
  }
  // 図の線が、文字や箱に重なっていないか。線の上の札（濃い色）は、重なってよい
  for (const g of s.querySelectorAll('svg.fig')) {
    const all = [...g.children], solid = all.filter(e => e.tagName === 'rect' && !e.hasAttribute('fill-opacity')), words = all.filter(e => e.tagName === 'text'), bb = new Map([...solid, ...words].map(e => [e, e.getBBox()]));
    const tags = solid.filter(e => e.getAttribute('fill') === '#052A24'), heads = all.filter(e => e.tagName === 'path' && e.hasAttribute('transform')).map(r);
    for (const t of tags) { const q = r(t); for (const x of solid) if (!tags.includes(x) && hit(q, r(x), 1)) out.push('札が箱に重なる: ' + name(t.nextElementSibling)); if (heads.some(h => hit(q, h, 1))) out.push('札が矢印に重なる: ' + name(t.nextElementSibling)); }
    const inside = (p, b, m) => p.x > b.x + m && p.x < b.x + b.width - m && p.y > b.y + m && p.y < b.y + b.height - m;
    for (const l of g.querySelectorAll('.ln')) {
      const n = l.getTotalLength(), at = all.indexOf(l), seen = new Set();
      for (let d = 16; d < n - 16; d += 4) {
        const p = l.getPointAtLength(d);
        for (const x of solid) if (x.getAttribute('fill') !== '#052A24' && inside(p, bb.get(x), 2)) seen.add('線が箱に重なる: ' + Math.round(p.x) + ',' + Math.round(p.y) + ' ' + name(words.find(w => inside({ x: bb.get(w).x + 5, y: bb.get(w).y + 5 }, bb.get(x), 0)) ?? x));
        for (const w of words) if (inside(p, bb.get(w), 1) && !solid.some(x => all.indexOf(x) > at && all.indexOf(x) < all.indexOf(w) && inside(p, bb.get(x), 0))) seen.add('線が文字に重なる: ' + name(w));
      }
      out.push(...seen);
    }
  }
  // 文字の大きさ。1920x1080での20ピクセルが、1366x768での14ピクセルに当たる
  for (const e of s.querySelectorAll('*')) {
    if (e.closest('defs, symbol') || !e.getClientRects().length || ![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    const f = parseFloat(getComputedStyle(e).fontSize) * (e instanceof SVGElement ? e.getScreenCTM().a / k : (e.currentCSSZoom ?? 1)); if (f < 19.4) out.push('小さい文字 ' + f.toFixed(1) + ': ' + name(e));
  }
  const chars = body.innerText.replace(/\\s/g, '').length;
  const free = Math.round(limit - Math.max(...[...body.children].map(e => r(e).b)));
  return { bad: [...new Set(out)], free, chars };
}"""

# 1行ごとの文字の場所と色。背景は、文字を消した写真から読む
INKS = """() => {
  const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const n = w.currentNode, e = n.parentElement, t = n.textContent.trim(); if (!t || e.closest('defs, symbol, script, style, #say, .no') || !e.checkVisibility({ checkOpacity: true })) continue;
    if (e.closest('button:disabled')) continue;
    const c = getComputedStyle(e), svg = e instanceof SVGElement, g = document.createRange(); g.selectNodeContents(n);
    for (const q of g.getClientRects()) if (q.width > 3 && q.height > 6) out.push([t.slice(0, 24), svg ? c.fill : c.color, svg ? +c.fillOpacity : 1, q.left, q.top + q.height * .16, q.right, q.bottom - q.height * .16, e.closest('h1') ? 1 : 0]);
  }
  return out; }"""


def contrast(g):
    """文字と背景の明るさの差（WCAGの比）が、4.5より小さい文字を返す"""
    import numpy as np
    from PIL import Image
    inks = g.evaluate(INKS); st = g.add_style_tag(content="* { color: transparent !important; } svg text { fill: transparent !important; } h1 { background: none !important; }"); im = np.asarray(Image.open(io.BytesIO(g.screenshot())).convert("RGB")).astype(float) / 255; st.evaluate("e => e.remove()")
    lum = lambda c: np.dot(np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4), [.2126, .7152, .0722]); out, low = [], 99
    for t, color, o, l, u, r, b, clip in inks:
        px = im[max(0, int(u)):max(0, int(b) + 1), max(0, int(l)):max(0, int(r) + 1)].reshape(-1, 3)
        if not len(px): continue
        v = [float(x) for x in color[color.index("(") + 1:-1].replace("/", " ").replace(",", " ").split() if x[0].isdigit() or x[0] == "."]; k = (v[3] if len(v) > 3 else 1) * o; c = np.array(v[:3]) / (1 if color.startswith("color(") else 255)
        if clip: c, k = np.array([0x3B, 0xD9, 0xBC]) / 255, 1   # 布の上の、白から緑の題。いちばん暗い緑で見る
        a, z = lum(c * k + px * (1 - k)), lum(px); x = float(np.percentile((np.maximum(a, z) + .05) / (np.minimum(a, z) + .05), 5)); low = min(low, x)
        if x < 4.5: out.append("明るさの差 %.1f: %s" % (x, t))
    return list(dict.fromkeys(out)), low


def fit():
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge"); g = b.new_page(viewport={"width": 1920, "height": 1080}); g.goto(URL)
        for s in g.evaluate("[...document.querySelectorAll('.slide')].map(s => s.id)"):
            g.evaluate("s => { location.hash = s }", s); g.wait_for_function("s => document.querySelector('.slide.on').id === s", arg=s)
            for k in (1.16, 1.13, 1.1, 1.07, 1.04, 1):   # 小さくはしない。あふれたら、文を減らす
                g.evaluate("([s, k]) => document.getElementById(s).style.setProperty('--k', k)", [s, k])
                if not g.evaluate(LAYOUT)["bad"]: break
            else: print("あふれる:", s)
            out[s] = k
        b.close()
    (HERE / "fit.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n"); print({k: sum(x == k for x in out.values()) for k in sorted(set(out.values()))})


def moves(b):
    """キー、目次、章の移動、コピー、写真、前の画面に戻る、を人と同じように動かす"""
    out, c = [], b.new_context(viewport={"width": 1366, "height": 768}); c.grant_permissions(["clipboard-read", "clipboard-write"]); g = c.new_page(); g.goto(URL)
    now = lambda: g.evaluate("document.querySelector('.slide.on').id"); ids = g.evaluate("[...document.querySelectorAll('.slide')].map(s => s.id)"); main_n = g.evaluate("document.querySelectorAll('.slide[data-part=main]').length")
    def ok(name, want, got=None):
        g.wait_for_timeout(30); got = now() if got is None else got
        if got != want: out.append("動き: %s は %r のはずが %r" % (name, want, got))
    for key, i in (("ArrowRight", 1), ("PageDown", 2), ("Space", 3), ("ArrowLeft", 2), ("PageUp", 1), ("End", main_n - 1), ("ArrowRight", main_n), ("Home", 0), ("ArrowLeft", 0)): g.keyboard.press(key); ok("キー " + key, ids[i])
    g.evaluate("(() => { for (let i = 0; i < 5; i++) document.body.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true })) })()"); ok("続けて速く5回押す", [ids[5], "#" + ids[5]], [now(), g.evaluate("location.hash")]); g.keyboard.press("Home"); ok("キー Home", ids[0])
    g.click("#next"); ok("「次へ」", ids[1]); g.click("#prev"); ok("「前へ」", ids[0])
    g.keyboard.press("m"); ok("Mキー", True, g.evaluate("document.querySelector('#toc').open")); seen = lambda: g.evaluate("[...document.querySelectorAll('#toc a')].filter(a => a.offsetParent).length"); ok("目次の数", len(ids), seen()); ok("目次は横に送らなくてよい", True, g.evaluate("(() => { const l = document.querySelector('#toc .list'); return l.scrollWidth <= l.clientWidth + 1 && [...document.querySelectorAll('#toc a')].every(a => a.children.length === 2 && a.scrollWidth <= a.clientWidth + 1) })()"))
    g.click("#toc [data-kind=step]"); ok("「手順だけ」", g.evaluate("[...document.querySelectorAll('.slide .step')].length"), seen()); g.click("#toc [data-kind=app]"); ok("「付録だけ」", len(ids) - main_n, seen()); g.click("#toc [data-kind=all]")
    g.fill("#find", "ontology"); ok("題名で探す", True, 0 < seen() < 20); g.fill("#find", "zzz"); ok("ない題名", True, g.is_visible("#toc .none")); g.fill("#find", ""); g.click("#toc a[href='#s9']"); ok("目次から移動", "s9"); ok("目次が閉じる", False, g.evaluate("document.querySelector('#toc').open"))
    g.keyboard.press("m"); g.keyboard.press("Escape"); ok("Escで目次を閉じる", False, g.evaluate("document.querySelector('#toc').open"))
    for i, (h, ch) in enumerate(g.evaluate("[...document.querySelectorAll('#where a')].map(a => [a.hash.slice(1), a.dataset.chapter])")): g.click("#where a >> nth=%d" % i); ok("章「%s」" % ch, h); ok("今の章の印", [ch], g.evaluate("[...document.querySelectorAll('#where a.now')].map(a => a.dataset.chapter)"))
    links = g.evaluate("[...document.querySelectorAll('.slide a[href^=\"#\"]')].map(a => [a.closest('.slide').id, a.hash.slice(1)])")
    for s, h in links:
        g.evaluate("s => { location.hash = s }", s); g.wait_for_function("s => document.querySelector('.slide.on').id === s", arg=s); g.click(".slide.on a[href='#%s'] >> nth=0" % h); ok("%s から %s への移動" % (s, h), h)
        if h.startswith("a-"): g.click(".slide.on .back"); ok("%s から前の画面に戻る" % h, s)
    n_copy = 0
    for s in ids:
        n = g.evaluate("s => document.querySelectorAll('#' + s + ' .copy').length", s)
        if not n: continue
        g.evaluate("s => { location.hash = s }", s); g.wait_for_function("s => document.querySelector('.slide.on').id === s", arg=s)
        for i in range(n):
            e = g.locator(".slide.on .copy >> nth=%d" % i); e.click(); g.wait_for_timeout(30); n_copy += 1
            want, got = e.evaluate("e => e.parentElement.querySelector('pre').textContent"), g.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n")
            if want != got: out.append("動き: %s のコピー %d が違う: %r" % (s, i, got[:60]))
    n_zoom = 0
    for s in ids:
        for i in range(g.evaluate("s => document.querySelectorAll('#' + s + ' .zoom').length", s)):
            g.evaluate("s => { location.hash = s }", s); g.wait_for_function("s => document.querySelector('.slide.on').id === s", arg=s); g.click(".slide.on .zoom >> nth=%d" % i); g.wait_for_timeout(60); n_zoom += 1
            x = g.evaluate("(() => { const i = document.querySelector('#lb img'), r = i.getBoundingClientRect(); return [document.querySelector('#lb').open, i.naturalWidth, Math.round(r.width), r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1, document.querySelector('#lb .cap').textContent.length > 0] })()"); ok("%s の写真を開く" % s, [True, True, True, True], [x[0], x[1] > 200, x[3], x[4]])
            g.click("#lb-size"); ok("%s の写真の元の大きさ" % s, x[1], g.evaluate("Math.round(document.querySelector('#lb img').getBoundingClientRect().width)")); g.keyboard.press("ArrowRight"); ok("写真を開いている間は進まない", s); g.keyboard.press("Escape"); ok("Escで写真を閉じる", False, g.evaluate("document.querySelector('#lb').open"))
    g.goto(URL + "#s11"); g.reload(); ok("画面を指定して開く", "s11"); g.keyboard.press("ArrowRight"); g.go_back(); ok("ブラウザーの「戻る」", "s11")
    p = c.new_page(); p.goto(URL + "#a-model1"); p.click(".slide.on .back"); p.wait_for_timeout(30); ok("付録を直接開いて戻る", "s5", p.evaluate("document.querySelector('.slide.on').id")); c.close()
    c = b.new_context(java_script_enabled=False, viewport={"width": 1366, "height": 768}); g = c.new_page(); g.goto(URL); ok("JavaScriptなしでも読める", len(ids), g.locator(".slide:visible").count()); c.close()
    print("動き：画面どうしの移動 %d、コピー %d、写真 %d、問題 %d" % (len(links), n_copy, n_zoom, len(out))); return out


def paper(b):
    """印刷したとき、1画面が16:9の1ページになり、文字が切れないか"""
    import pymupdf
    g = b.new_page(viewport={"width": 1280, "height": 720}); g.goto(URL); ids = g.evaluate("[...document.querySelectorAll('.slide')].map(s => s.id)"); out = []
    g.emulate_media(media="print")
    for s, over, wide in g.evaluate("[...document.querySelectorAll('.slide')].map(s => { const b = s.querySelector('.body'), f = s.querySelector('.foot'), low = Math.max(...[...b.querySelectorAll('*')].filter(e => e.getClientRects().length && !e.closest('defs, symbol, .ribbon, .glow')).map(e => e.getBoundingClientRect().bottom)); return [s.id, Math.round(low - (s.matches('.cover') ? s.getBoundingClientRect().bottom : f.getBoundingClientRect().top)), s.scrollWidth - s.clientWidth] })"):
        if over > 1 or wide > 1: out.append("印刷: %s がはみ出す %d %d" % (s, over, wide))
    path = os.path.join(OUT or tempfile.gettempdir(), "build-guide.pdf"); g.pdf(path=path, prefer_css_page_size=True, print_background=True); d = pymupdf.open(path)
    if len(d) != len(ids): out.append("印刷: %d画面が %dページになる" % (len(ids), len(d)))
    for s, pg in zip(ids, d):
        w, h = pg.rect.width, pg.rect.height; title = g.evaluate("s => (document.querySelector('#' + s + ' h1, #' + s + ' h2').innerText || '').replace(/\\s/g, '').slice(-8)", s)
        if abs(w / h - 16 / 9) > .01: out.append("印刷: %s のページが16:9でない" % s)
        if title not in "".join(pg.get_text().split()): out.append("印刷: %s のページに題名がない" % s)
        if any(x[2] > w + 1 or x[3] > h + 1 for x in pg.get_text("words")): out.append("印刷: %s の文字がページから出る" % s)
        if OUT: pg.get_pixmap(dpi=110).save(os.path.join(OUT, "print_%02d_%s.png" % (pg.number + 1, s)))
    if g.evaluate("document.getAnimations().length"): out.append("印刷: 動きが止まっていない")
    print("印刷：%dページ、%d x %d mm、問題 %d" % (len(d), d[0].rect.width / 72 * 25.4, d[0].rect.height / 72 * 25.4, len(out))); d.close(); g.close()
    if not OUT: os.remove(path)
    return out


def still(b):
    """「動きを減らす」にしているPCでは、何も動かないか"""
    c = b.new_context(viewport={"width": 1366, "height": 768}, reduced_motion="reduce"); g = c.new_page(); g.goto(URL); out = []
    for s in g.evaluate("[...document.querySelectorAll('.slide')].map(s => s.id)"):
        g.evaluate("s => { location.hash = s }", s); g.wait_for_function("s => document.querySelector('.slide.on').id === s", arg=s)
        if g.evaluate("document.getAnimations().length"): out.append("動きを減らす: %s が動く" % s)
    c.close(); return out


def phone(b):
    """スマートフォンの幅で、画面の全体が見え、目次と「次へ」が押せるか"""
    out = []
    for w, h in ((390, 844), (844, 390)):
        c = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=3, is_mobile=True, has_touch=True); g = c.new_page(); g.goto(URL + "#s4"); g.wait_for_timeout(400)
        if not g.evaluate("(() => { const r = document.querySelector('#stage').getBoundingClientRect(); return innerWidth === screen.width && r.left >= 0 && r.top >= 0 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1 })()"): out.append("スマートフォン %d: 画面の全体が見えない" % w)
        try: g.tap("#open-toc", timeout=3000); g.tap("#toc a[href='#onto-graph']", timeout=3000); g.tap("#next", timeout=3000); g.wait_for_timeout(60); now = g.evaluate("document.querySelector('.slide.on').id")
        except Exception as e: now = str(e).split("\n")[0]
        if now != "onto-paths": out.append("スマートフォン %d: 目次と「次へ」で移れない %s" % (w, now))
        c.close()
    return out


def other_font(b):
    """Yu Gothic UIのないPCの代わりに、幅の広いフォントで開き、下にはみ出さないかを見る"""
    path = pathlib.Path(tempfile.gettempdir()) / "build-guide-font.html"; html = (HERE / "index.html").read_text(encoding="utf-8"); assert '"Yu Gothic UI", "Yu Gothic"' in html; path.write_text(html.replace('"Yu Gothic UI", "Yu Gothic"', "Meiryo"), encoding="utf-8")
    c = b.new_context(viewport={"width": 1366, "height": 768}); g = c.new_page(); g.goto(path.as_uri()); g.wait_for_timeout(500); out = []; small = []
    for s in g.evaluate("[...document.querySelectorAll('.slide')].map(s => s.id)"):
        g.evaluate("s => { location.hash = s }", s); g.wait_for_function("s => document.querySelector('.slide.on').id === s", arg=s); x, k = g.evaluate("(() => { const s = document.querySelector('.slide.on'), b = s.querySelector('.body'); return [b.scrollHeight - b.clientHeight, +s.style.getPropertyValue('--k') || 1] })()"); small += [k]
        out += ["ほかのフォント: %s %s" % (s, m) for m in g.evaluate(LAYOUT)["bad"] if m.startswith(("横", "図", "箱", "線", "札", "重なり"))]   # 縮めた画面の文字は、小さくなってよい
        if s != "cover" and x > 2: out.append("ほかのフォント: %s が %d はみ出す" % (s, x))
    print("ほかのフォント（メイリオ）：いちばん小さい倍率 %.2f、問題 %d" % (min(small), len(out))); c.close(); path.unlink(); return out


def main():
    bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge"); low, most = [], 0
        for w, h in SIZES:
            c = b.new_context(viewport={"width": w, "height": h}); c.grant_permissions(["clipboard-read", "clipboard-write"]); g = c.new_page(); asked, errors = [], []
            g.on("request", lambda r: asked.append(r.url) if not r.url.startswith(("file:", "data:")) else None); g.on("pageerror", lambda e: errors.append(str(e))); g.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            g.goto(URL); g.evaluate("document.fonts.ready"); g.wait_for_timeout(300); ids = g.evaluate("[...document.querySelectorAll('.slide')].map(s => s.id)"); n_main = g.evaluate("document.querySelectorAll('.slide[data-part=main]').length")
            for i, s in enumerate(ids):
                if i: g.keyboard.press("ArrowRight"); g.wait_for_function("s => document.querySelector('.slide.on').id === s", arg=s)
                x = g.evaluate(LAYOUT); k = g.evaluate("+document.querySelector('.slide.on').style.getPropertyValue('--k') || 1")
                if g.evaluate("!!document.querySelector('.slide.on h2')?.style.fontSize"): x["bad"].append("題が自動で小さくなった")
                if k < SCALE[s] - .001: x["bad"].append("文字が自動で縮められた %.2f → %.2f。文を減らすか、すき間を詰める" % (SCALE[s], k))
                dim, k = contrast(g); low.append((k, s)); n = g.evaluate("document.getAnimations().length"); most = max(most, n); x["bad"] += dim + (["同時に動くものが多い: %d" % n] if n > 6 else [])
                for m in x["bad"]: print("%dx%d %s: %s" % (w, h, s, m)); bad += 1
                if w == 1920: print("   %-14s 文字数 %4d、下の余り %4d" % (s, x["chars"], x["free"])) if "-v" in sys.argv else None
                if OUT: os.makedirs(OUT, exist_ok=True); g.screenshot(path=os.path.join(OUT, "%d_%02d_%s.png" % (w, i + 1, s)))
            print("%dx%d：%d枚（本編%d、付録%d）、外部の読み込み%d、エラー%s" % (w, h, len(ids), n_main, len(ids) - n_main, len(asked), errors)); bad += len(asked) + len(errors)
            c.close()
        print("文字と背景の明るさの差：いちばん小さい所で %.1f（%s）。同時に動くもの：いちばん多い画面で %d" % (*min(low), most))
        for m in moves(b) + paper(b) + still(b) + phone(b) + other_font(b): print(m); bad += 1
        b.close()
    print("見つかった問題：%d" % bad); return bad


if __name__ == "__main__": fit() if "--fit" in sys.argv else sys.exit(1 if main() else 0)
