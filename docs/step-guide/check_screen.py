# -*- coding: utf-8 -*-
"""できたHTMLをブラウザー（Edge）で開き、3つの幅で、全部のページのはみ出し、重なり、小さい文字、枠の位置、文字と背景の明るさの差、動き、印刷を調べる。

usage: python docs/step-guide/check_screen.py [--out <HTMLのフォルダー>] [--look <写真の保存先>] [--only <idの始め>] [--edition participant か facilitator]
       （要るもの：playwright、pillow、pymupdf、Microsoft Edge）
--look を付けると、全部のページの写真を、目で見やすい大きさに並べて保存する。リポジトリの外を指定する。
"""
import argparse, functools, io, os, pathlib, re, sys

from playwright.sync_api import sync_playwright

import build

A = argparse.ArgumentParser(); A.add_argument("--out", default=build.HERE); A.add_argument("--look"); A.add_argument("--only", default=""); A.add_argument("--edition", choices=list(build.EDITIONS)); A = A.parse_args()
SIZES = (("1920", 1920, 1080), ("1366", 1366, 768), ("phone", 390, 844)); BAD = []
# 見出しと、始めのページの一覧の中で、文字やアイコンが重なる所。画面と紙の両方で使う
OVER = """root => { const out = [], name = e => (e.tagName + '.' + (e.className.baseVal ?? e.className) + ' ' + (e.textContent || '').trim().slice(0, 24)).replace(/\\s+/g, ' ');
  for (const b of root.querySelectorAll('.ph, .band')) { const c = [...b.children].filter(e => e.getClientRects().length && !e.matches('.spark, .orbit')).map(e => [e, e.getBoundingClientRect()]); c.forEach(([e, r], i) => c.slice(i + 1).forEach(([f, q]) => { if (Math.min(r.right, q.right) - Math.max(r.left, q.left) > 2 && Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top) > 2) out.push('見出しの中の重なり: ' + (b.closest('.page')?.id ?? '') + ' ' + name(e) + ' × ' + name(f)); })); }
  return out; }"""
LAYOUT = """phone => {
  const p = document.querySelector('.page.on'), out = [], vis = e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden';
  const name = e => (e.tagName + '.' + (e.className.baseVal ?? e.className) + ' ' + (e.textContent || '').trim().slice(0, 24)).replace(/\\s+/g, ' '), M = document.querySelector('#main').getBoundingClientRect();
  if (document.documentElement.scrollWidth > innerWidth) out.push('横に動く: ' + document.documentElement.scrollWidth);
  for (const e of p.querySelectorAll('*')) {
    if (!vis(e) || e.closest('.near .in, svg, dialog')) continue; const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (!e.closest('.scroll') && !e.matches('.mark') && (r.right > M.right + 2 || r.left < M.left - 2) && r.width) out.push('横のはみ出し: ' + name(e));
    if (e.matches('.chip, .chip span, th, td, h1, h3, .do, .tagbox div') && e.scrollWidth > e.clientWidth + 1 && s.display !== 'inline') out.push('文字が切れる: ' + name(e));
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(s.fontSize) < 13) out.push('小さい文字 ' + s.fontSize + ': ' + name(e));
  }
  for (const t of p.querySelectorAll('.scroll')) if (vis(t) && t.scrollWidth > t.clientWidth + 1) out.push('表が横に動く ' + t.scrollWidth + '/' + t.clientWidth + ': ' + name(t));
  for (const b of p.querySelectorAll('.b, .page > *, .ph')) { const c = [...b.children].filter(e => vis(e) && !e.matches('.print')); for (let i = 1; i < c.length; i++) if (c[i].getBoundingClientRect().top < c[i - 1].getBoundingClientRect().bottom - 2 && getComputedStyle(b).display === 'block' && getComputedStyle(c[i]).display !== 'inline' && getComputedStyle(c[i]).display !== 'inline-block') out.push('重なり: ' + name(c[i - 1]) + ' × ' + name(c[i])); }
  out.push(...(OVER)(p));
  const small = [];
  for (const z of p.querySelectorAll('.zoom')) {
    const i = z.querySelector('img'), r = z.getBoundingClientRect(), k = i.getBoundingClientRect().width / i.getAttribute('width'); if (!i.complete || !i.naturalWidth) out.push('写真が出ない: ' + i.alt); if (i.naturalWidth != i.getAttribute('width')) out.push('写真の大きさが違う: ' + i.alt);
    if (k < (phone ? .6 : .55)) small.push(Math.round(k * 100) + '% ' + i.alt);
    const hid = [...z.querySelectorAll('.mark')].filter(m => { const q = m.getBoundingClientRect(); return q.right < r.left + 8 || q.left > r.right - 8 || q.bottom < r.top + 8 || q.top > r.bottom - 8; }).length;
    if (hid && !vis(z.closest('figure').querySelector('.far') ?? document.createElement('i'))) out.push('枠が写真の外: ' + i.alt);
    const q = i.getBoundingClientRect(), pc = (m, k) => parseFloat(m.style.getPropertyValue(k)) / 100;   // 枠は、写真の上の、決めた場所にあるか
    for (const m of z.querySelectorAll('.mark')) { const r = m.getBoundingClientRect(), o = parseFloat(getComputedStyle(m).getPropertyValue('--o')), at = [Math.max(pc(m, '--l') * q.width - o, 1), Math.max(pc(m, '--t') * q.height - o, 1), Math.min((pc(m, '--l') + pc(m, '--w')) * q.width + o, q.width - 1), Math.min((pc(m, '--t') + pc(m, '--h')) * q.height + o, q.height - 1)]; if ([r.left - q.left, r.top - q.top, r.right - q.left, r.bottom - q.top].some((v, n) => Math.abs(v - at[n]) > 1)) out.push('枠の位置がずれる: ' + i.alt); }
  }
  for (const e of document.querySelectorAll('#top, #top > *')) if (vis(e) && e.scrollWidth > e.clientWidth + 1) out.push('上の帯で、文字が切れるか重なる: ' + name(e));
  const nav = document.querySelector('#side'); if (!phone) for (const a of nav.querySelectorAll('.ch a > span')) if (vis(a) && a.scrollWidth > a.clientWidth + 1) out.push('左の一覧の文字が切れる: ' + a.textContent);
  return { bad: [...new Set(out)], small };
}""".replace("OVER", OVER)


# 画面に出ている文字の、場所と色。文字の中に背景を出しているもの（大きな番号と、始めのページの題）は、除く
TEXTS = """whole => { const out = [], L = document.querySelector('#side .list').getBoundingClientRect(), w = document.createTreeWalker(whole ? document.body : document.querySelector('.page.on .ph'), NodeFilter.SHOW_TEXT); while (w.nextNode()) { const n = w.currentNode, e = n.parentElement; if (!n.textContent.trim() || !e.checkVisibility({ contentVisibilityAuto: true, visibilityProperty: true }) || e.closest('script, style, dialog')) continue;
  const s = getComputedStyle(e); if (s.webkitBackgroundClip === 'text') continue; const g = document.createRange(); g.selectNodeContents(n); for (const q of g.getClientRects()) if (q.width > 2 && q.height > 2 && (!e.closest('#side .list') || q.top >= L.top && q.bottom <= L.bottom)) out.push([q.left + scrollX, q.top + scrollY, q.width, q.height, e instanceof SVGElement ? s.fill : s.color, n.textContent.trim().slice(0, 20)]); } return out; }"""
WHOLE = ("home", "roles", "questions", "fit", "s2-input", "s4-rate", "s5-why", "trouble")   # 上の帯、目次から、下まで調べるページ。ほかは、見出しだけ


@functools.lru_cache(None)
def light(c): r = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (v / 255 for v in c[:3])]; return .2126 * r[0] + .7152 * r[1] + .0722 * r[2]


def contrast(g, whole):
    """文字と背景の明るさの差。文字を消した画面を撮り、文字の下の色を調べる。4.5：1より小さい点が、2%を超える所の一覧"""
    from PIL import Image, ImageOps
    spots = g.evaluate(TEXTS, whole); tag = g.add_style_tag(content="*, ::before { color: transparent !important; } svg text { fill: transparent !important; }"); im = ImageOps.posterize(Image.open(io.BytesIO(g.screenshot(full_page=whole))).convert("RGB"), 5); tag.evaluate("e => e.remove()"); k = im.width / g.evaluate("innerWidth"); bad = {}
    for x, y, w, h, color, text in spots:
        box = tuple(round(v * k) for v in (max(x, 0), max(y + h * .16, 0), min(x + w, im.width / k), min(y + h * .9, im.height / k)))
        if box[2] - box[0] < 3 or box[3] - box[1] < 3: continue
        a = light(tuple(float(v) for v in re.findall(r"[\d.]+", color)[:3])); n = low = 0; worst = 21
        for c, rgb in im.crop(box).getcolors(1 << 22):
            b = light(tuple(v + 4 for v in rgb)); r = (max(a, b) + .05) / (min(a, b) + .05); n += c; low += c * (r < 4.5); worst = min(worst, r)
        if low > .02 * n: bad[text] = "%.1f：1" % worst
    return bad


def say(m): BAD.append(m); print("直す　" + m)


def layout(b, url, edition):
    from PIL import Image
    n_small = {}
    for tag, w, h in SIZES:
        phone = tag == "phone"; c = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if phone else 1, is_mobile=phone, has_touch=phone, reduced_motion="reduce"); g = c.new_page(); asked, err = [], []
        g.on("request", lambda r: asked.append(r.url) if not r.url.startswith(("file:", "data:")) else None); g.on("pageerror", lambda e: err.append(str(e))); g.on("console", lambda m: err.append(m.text) if m.type == "error" else None)
        g.goto(url); ids = g.evaluate("[...document.querySelectorAll('.page')].map(p => p.id)"); shots = []
        for i in ids:
            if not i.startswith(A.only): continue
            g.evaluate("i => { location.hash = i }", i); g.wait_for_function("i => document.querySelector('.page.on').id === i", arg=i); g.evaluate("Promise.all([...document.querySelectorAll('.page.on img')].map(i => { i.loading = 'eager'; return i.decode().catch(() => {}) }))"); x = g.evaluate(LAYOUT, phone)
            for m in x["bad"]: say("%s %s %s: %s" % (edition, tag, i, m))
            for t, r in contrast(g, i in WHOLE).items(): say("%s %s %s: 文字と背景の明るさの差が小さい %s「%s」" % (edition, tag, i, r, t))
            n_small.setdefault(tag, []).extend("%s %s" % (i, s) for s in x["small"])
            if A.look: shots.append((i, g.screenshot(full_page=True)))
        for m in asked + err: say("%s %s 外の読み込み、エラー: %s" % (edition, tag, m[:160]))
        print("%s %s：%dページ、外の読み込み%d、エラー%d、縮んで小さい写真%d" % (edition, tag, len(ids), len(asked), len(err), len(n_small.get(tag, [])))); c.close()
        if A.look:   # 縦に長いページを切って、横に並べる
            os.makedirs(A.look, exist_ok=True); tiles = []; W = {"1920": 1240, "1366": 1140, "phone": 420}[tag]; H = {"1920": 1500, "1366": 1500, "phone": 1300}[tag]; per = {"1920": 2, "1366": 2, "phone": 6}[tag]
            for i, png in shots:
                im = Image.open(io.BytesIO(png)).convert("RGB"); im = im.crop((112, 60, 1540, im.height)) if tag == "1920" else im.crop((272, 60, 1366, im.height)) if tag == "1366" else im; im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
                for y in range(0, im.height, H):
                    t = Image.new("RGB", (W, H), "#7A7A7A"); t.paste(im.crop((0, y, W, min(y + H, im.height))), (0, 0)); tiles.append(t)
            for k in range(0, len(tiles), per):
                s = Image.new("RGB", (per * (W + 10) + 10, H + 20), "#404040"); [s.paste(t, (10 + j * (W + 10), 10)) for j, t in enumerate(tiles[k:k + per])]; s.save(os.path.join(A.look, "%s_%s_%03d.jpg" % (edition, tag, k // per + 1)), quality=86)
            print("  写真 %d枚 → %s" % (-(-len(tiles) // per), A.look))
    return n_small


def moves(b, url, edition):
    """人と同じように動かす：一覧、絞り込み、組、コピー、写真、検索、前後、役割、キー、スマートフォンの目次"""
    c = b.new_context(viewport={"width": 1366, "height": 768}); c.grant_permissions(["clipboard-read", "clipboard-write"]); g = c.new_page(); g.goto(url); n = 0
    def ok(name, want, got):
        nonlocal n; n += 1
        if want != got: say("%s 動き %s: %r のはずが %r" % (edition, name, want, got))
    now = lambda: g.evaluate("document.querySelector('.page.on').id"); ids = g.evaluate("[...document.querySelectorAll('.page')].map(p => p.id)"); wait = lambda ms=60: g.wait_for_timeout(ms); vis = lambda q: g.evaluate("q => [...document.querySelectorAll(q)].filter(e => e.getClientRects().length).length", q)
    ok("始めのページ", ids[0], now())
    for k in range(1, len(ids)):
        g.click("#next"); g.wait_for_function("i => document.querySelector('.page.on').id !== i", arg=ids[k - 1])
        if now() != ids[k]: ok("次へ %d" % k, ids[k], now()); break
    ok("最後まで進む", ids[-1], now()); ok("最後に「次へ」はない", True, g.evaluate("document.querySelector('#next').classList.contains('off')")); g.click("#prev"); wait(); ok("前へ", ids[-2], now()); g.go_back(); wait(); ok("ブラウザーの「戻る」", ids[-1], now())
    links = g.evaluate("[...document.querySelectorAll('#side .ch a')].map(a => a.hash.slice(1))"); ok("左の一覧は、全部のページ", ids, links)
    g.fill("#filter", "zzz"); ok("ない題名で絞る", True, g.is_visible(".list .none")); word = g.evaluate("document.querySelectorAll('#side .ch a > span')[1].textContent").strip()[:6]; g.fill("#filter", word); ok("題名で絞る", True, 0 < vis("#side .ch a") < len(ids)); g.fill("#filter", "")
    for r in g.evaluate("[...document.querySelectorAll('.by button')].map(b => b.dataset.role)")[1:]:
        g.click(".by button[data-role='%s']" % r); want = g.evaluate("r => [...document.querySelectorAll('#side li')].filter(l => l.dataset.role.split(' ').some(x => x === r || x === '全員')).length", r); ok("役割で絞る " + r, want, vis("#side .ch li"))
    g.click(".by button[data-role='']")
    teams = g.evaluate("[...document.querySelectorAll('.page')].filter(p => p.querySelector('.teams tr[data-team]')).map(p => p.id)")
    for t in "12345":
        g.click("#team [data-t='%s']" % t)
        for i in teams[:6]: g.evaluate("i => { location.hash = i }", i); wait(20); ok("組%s の表 %s" % (t, i), [], g.evaluate("t => [...document.querySelectorAll('.page.on .teams tr[data-team]')].filter(r => r.getClientRects().length && r.dataset.team !== t).map(r => r.textContent)", t))
        ok("組%s の名前" % t, 0, vis(".page.on .tk i[data-t='0']"))
    g.reload(); ok("選んだ組を覚えている", "5", g.evaluate("document.body.dataset.team")); g.click("#team [data-t='']")
    n_copy = 0
    for i in ids:
        k = g.evaluate("i => document.querySelectorAll('#' + i + ' button.chip').length", i)
        if not k: continue
        g.evaluate("i => { location.hash = i }", i); wait(20)
        for j in range(k):
            e = g.locator("#%s button.chip >> nth=%d" % (i, j)); e.click(); wait(15); n_copy += 1
            if g.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n") != e.get_attribute("data-copy"): say("%s コピーが違う %s %d" % (edition, i, j))
    total = g.evaluate("document.querySelectorAll('.zoom').length")
    if total:
        first = g.evaluate("document.querySelector('.zoom').closest('.page').id"); g.evaluate("i => { location.hash = i }", first); wait(); g.click(".page.on .zoom >> nth=0"); wait(120); ok("写真が開く", True, g.evaluate("document.querySelector('#view').open")); ok("始めの写真に「前」はない", True, g.is_disabled("#view .p"))
        ok("写真が画面に収まる", True, g.evaluate("(() => { const r = document.querySelector('#view .im').getBoundingClientRect(); return r.right <= innerWidth && r.bottom <= innerHeight })()"))
        for k in range(1, total): g.keyboard.press("ArrowRight")
        wait(); ok("最後の写真まで移る", True, g.is_disabled("#view .q") and g.evaluate("(() => { const z = [...document.querySelectorAll('.zoom img')]; return document.querySelector('#view img').src === z.at(-1).src })()"))
        g.click("#view .s"); wait(); ok("元の大きさ", True, g.evaluate("(() => { const i = document.querySelector('#view img'); return Math.abs(i.getBoundingClientRect().width - i.naturalWidth) < 2 })()")); g.keyboard.press("Escape"); wait(); last = g.evaluate("[...document.querySelectorAll('.zoom')].at(-1).closest('.page').id"); ok("閉じると、その写真のページ", last, now())
    g.keyboard.press("/"); ok("「/」で検索", True, g.evaluate("document.querySelector('#find').open")); g.fill("#words-in", "提出"); wait(); k = vis("#find li"); ok("検索の結果がある", True, k > 0); g.keyboard.press("ArrowDown"); want = g.evaluate("document.querySelector('#find li.on a').hash.slice(1)"); g.keyboard.press("Enter"); wait(); ok("検索から移る", True, g.evaluate("i => document.querySelector('.page.on').id === i || !!document.querySelector('.page.on #' + i)", want))
    g.click("#ask"); g.fill("#words-in", "zzzz"); ok("見つからない言葉", True, g.is_visible("#find .none")); g.keyboard.press("Escape"); wait(); ok("Escで検索を閉じる", False, g.evaluate("document.querySelector('#find').open"))
    step = g.evaluate("[...document.querySelectorAll('.step')].at(-1).id"); g.goto(url + "#" + step); g.reload(); wait(200); ok("手順を指定して開く", True, g.evaluate("i => { const r = document.getElementById(i).getBoundingClientRect(); return r.top > 40 && r.top < innerHeight }", step)); c.close()
    c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True); g = c.new_page(); g.goto(url); g.click("#menu"); wait(); ok("スマートフォンの目次", True, g.evaluate("document.querySelector('#side').getBoundingClientRect().left === 0")); g.click("#side a >> nth=1"); wait(); ok("選ぶと閉じる", False, g.evaluate("document.body.classList.contains('menu')")); c.close()
    c = b.new_context(java_script_enabled=False); g = c.new_page(); g.goto(url); ok("JavaScriptなしでも読める", len(ids), g.locator(".page:visible").count()); c.close()
    print("%s 動き：%d項目、コピー%d、写真%d" % (edition, n, n_copy, total))


def paper(b, url, edition):
    import pymupdf
    g = b.new_page(viewport={"width": 1366, "height": 768}); g.goto(url); ids = g.evaluate("[...document.querySelectorAll('.page')].map(p => [p.id, p.querySelector('h1').textContent])"); path = os.path.join(A.look or os.environ.get("TEMP", "."), edition + ".pdf"); os.makedirs(os.path.dirname(path), exist_ok=True)
    g.evaluate("Promise.all([...document.querySelectorAll('img')].map(i => { i.loading = 'eager'; return i.decode().catch(() => {}) }))"); g.pdf(path=path, prefer_css_page_size=True, print_background=True); d = pymupdf.open(path); flat = ["".join(p.get_text().split()) for p in d]
    for i, t in ids:
        if not any("".join(t.split())[:14] in x for x in flat): say("%s 印刷: 題名がない %s" % (edition, i))
    for k, p in enumerate(d):
        if any(w[2] > p.rect.width - 20 or w[3] > p.rect.height - 15 for w in p.get_text("words")): say("%s 印刷: %dページの文字が、紙の端にかかる" % (edition, k + 1))
        if len(flat[k]) < 25 and not p.get_images(): say("%s 印刷: %dページが、ほとんど空" % (edition, k + 1))
    g.evaluate("i => { location.hash = i; document.body.classList.add('one') }", ids[2][0]); g.wait_for_timeout(80); one = pymupdf.open(stream=g.pdf(prefer_css_page_size=True, print_background=True), filetype="pdf")
    if len(one) >= len(d) or "".join(ids[2][1].split())[:10] not in "".join(one[0].get_text().split()): say("%s 印刷: 1ページだけの印刷にならない" % edition)
    g.evaluate("document.body.classList.remove('one')"); g.set_viewport_size({"width": 695, "height": 1000}); g.emulate_media(media="print")   # A4から、余白を引いた幅
    for m in g.evaluate(OVER, g.evaluate_handle("document")): say("%s 印刷: %s" % (edition, m))
    print("%s 印刷：全部で%dページ（A4）、1つの手順だけなら%dページ" % (edition, len(d), len(one))); d.close(); g.close()
    if not A.look: os.remove(path)


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for e, (f, n) in build.EDITIONS.items():
            if A.edition and e != A.edition: continue
            url = pathlib.Path(os.path.join(A.out, f)).resolve().as_uri(); small = layout(b, url, e)
            for s in small.get("1366", []): print("目で見る所　1366の画面で小さい写真　" + s)
            if not A.only: moves(b, url, e); paper(b, url, e)
        b.close()
    print("見つかった問題 %d" % len(BAD)); return 1 if BAD else 0


if __name__ == "__main__": sys.exit(main())
