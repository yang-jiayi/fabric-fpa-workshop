# -*- coding: utf-8 -*-
"""見た目の部品：章の色、布の織り目、リボン、Fabricのアイコン、写真の題、始めのページの帯。

形と色は、README.md の図（docs/readme/build_art.py）と同じ。アイコンは docs/readme/icons/ のもの（Microsoftの公式）を、切らず、回さず、形を変えずに使い、近くに名前を書く。
色の値は style.css の :root に書く。build_art.py と同じかは、check.py が照らす。
"""
import base64, io, math, os, re

from guide import ROOT

ICONS = os.path.join(ROOT, "docs", "readme", "icons")
# 章の色。緑：計画シート。黄緑：照合と、変更の表。青：Ontology。黄：はじめに、注意、始めの状態に戻す
COLOR = {"intro": "gold", "s2": "mint", "s3": "mint", "s4": "lime", "s5": "sky", "make-plan": "mint", "make-forecast": "mint", "make-budget": "mint", "make-table": "lime", "make-load": "lime", "make-report": "lime", "make-ontology": "sky", "reset": "gold", "help": "gold"}
NUMBER = {"s2": 2, "s3": 3, "s4": 4, "s5": 5}   # セッションの番号。ほかの章は、番号の代わりに、始めのアイコンを置く
# 章で使うもの。始めのページの一覧と、写真のないページの見出しに出す
USES = {"intro": ("Fabric",), "s2": ("Plan", "Semantic model"), "s3": ("Plan", "Semantic model"), "s4": ("Pipeline", "Lakehouse", "PowerTable", "Report"), "s5": ("Ontology", "Lakehouse"), "make-plan": ("Plan",), "make-forecast": ("Plan",), "make-budget": ("Plan",), "make-table": ("PowerTable",), "make-load": ("Pipeline",), "make-report": ("Report",), "make-ontology": ("Ontology",), "reset": ("Notebook",), "help": ("Fabric",)}
PAGE_USES = {"roles": ("Fabric", "Plan", "PowerTable"), "questions": ("Fabric", "Plan", "Power BI", "Ontology"), "fit": ("Fabric", "Plan", "Data Factory", "Power BI"), "screens": ("Workspace",)}
ITEM = {"Plan": "plan", "PowerTable": "plan", "Semantic model": "semantic_model", "Report": "report", "Power BI": "power_bi", "Lakehouse": "lakehouse", "Pipeline": "pipeline", "Data Factory": "data_factory", "Notebook": "notebook", "SQL database": "sql_database", "Ontology": "ontology", "Workspace": "workspace", "Folder": "folder", "Fabric": "fabric"}

# 写真の題。（写真のファイル名、Fabricでの名前、画面の名前、開いているシートやページ）。上から見て、始めに合ったものを使う
SCREENS = [(re.compile(p), item, name, sub) for p, item, name, sub in (
    (r"intro/signin-01", "", "ブラウザー", ""),
    (r"intro/", "Fabric", "Microsoft Fabric", "サインイン"),
    (r"(s4|s5|reset)/files-list|make-load/ml-pfolder|make-report/rx-folder", "Folder", "フォルダーの一覧", ""),
    # 計画シート
    (r"s2/sub-", "Plan", "計画シート", "子会社見込み"),
    (r"s2/", "Plan", "計画シート", "間接部門見込み"),
    (r"s3/close-company-02", "Plan", "計画シート", ""),
    (r"s3/(company-|change-|close-0[12]|close-company-|reforecast-10)", "Plan", "計画シート", "全社の着地見込み"),
    (r"s3/(close-|site-)", "Plan", "計画シート", "月次見込み"),
    (r"s3/reforecast-", "Plan", "計画シート", "子会社見込み"),
    (r"s3/cases-", "Plan", "計画シート", "関西支社の3つの案"),
    (r"s3/forecast-", "Plan", "計画シート", "統計予測"),
    (r"s3/budget-", "Plan", "計画シート", "年次予算"),
    # 新しく作る画面
    (r"make-plan/new-(item|name)\.|make-table/mt-(find|name)\.", "Plan", "New item", "Plan"),
    (r"make-load/ml-(find2|nbname2)\.", "Notebook", "New item", "Notebook"),
    (r"make-load/ml-p(find|name)\.", "Pipeline", "New item", "Pipeline"),
    (r"make-ontology/on-(find|name)\.", "Ontology", "New item", "Ontology"),
    (r"make-(plan|forecast|budget)/", "Plan", "計画シート", ""),
    # 取り込みと、登録用のファイル
    (r"s4/(files-|up-fol|up-file)|make-load/(ml-(menu|name|made|files)|mn-table)", "Lakehouse", "レイクハウス", ""),
    (r"s4/(run-|up-)|make-load/(ml-pn(ew|b)|mn-(?!code)|mw-)", "Pipeline", "パイプライン", ""),
    (r"make-load/|reset/(plan|nb)-", "Notebook", "ノートブック", ""),
    # 変更の表
    (r"make-table/sq-", "SQL database", "SQLデータベース", ""),
    (r"make-table/|s4/chg-loading", "PowerTable", "変更の表", ""),
    (r"s4/(chg-|rs-|rf-)|reset/rf-empty", "PowerTable", "変更の表", "差の理由"),
    (r"s4/(rt-|au-)|reset/rf-(before|after)", "PowerTable", "変更の表", "配賦率"),
    (r"s4/(map-|warn)|reset/rf-map", "PowerTable", "変更の表", "対応表"),
    (r"s4/kpi-|reset/rf-kpi", "PowerTable", "変更の表", "KPIの調整"),
    # モデルとレポート
    (r"s4/md-|make-report/rx-(?!report)", "Semantic model", "セマンティックモデル", ""),
    (r"s4/rp-", "Report", "事業別PLのコピー", ""),
    (r"make-report/", "Report", "レポート", ""),
    (r"s4/cost-0[1-4]", "Report", "部門別コストレポート", "部門別の実績と予算"),
    (r"s4/cost-", "Report", "部門別コストレポート", "明細"),
    (r"s4/(recon-|res-list)|reset/recon-", "Report", "照合とPL", "照合"),
    (r"s4/(seg-|res-(first|my|th))", "Report", "照合とPL", "事業別PL"),
    (r"s4/bu-", "Report", "照合とPL", "BU別PL"),
    (r"s4/(ph-before|res-ph)", "Report", "照合とPL", "フィリピン社のPL"),
    (r"s4/res-kpi", "Report", "照合とPL", "KPI"),
    (r"s5/bk-1", "Report", "照合とPL", "予備1 差の理由"),
    (r"s5/bk-2", "Report", "照合とPL", "予備2 組織変更"),
    (r"s5/|make-ontology/", "Ontology", "Ontology", ""))]


def screen(file): return next(((item, name, sub) for p, item, name, sub in SCREENS if p.match(file)), None)


def uses(p):
    """ページの見出しに並べるもの。写真に出る順。フォルダーの一覧とブラウザーは、ほかにあれば出さない"""
    seen = list(dict.fromkeys(x[0] for s in p.get("steps") or [] for x in [screen((s.get("shot") or {}).get("file", ""))] if x)); main = [i for i in seen if i not in ("Folder", "")]
    return tuple(main or [i for i in seen if i]) or PAGE_USES.get(p["id"]) or USES[p["chapter"]]


# ---------------------------------------------------------------- アイコン
def icon(item): return '<svg class="ic" aria-hidden="true"><use href="#i-%s"/></svg>' % (ITEM[item] if item else "browser")
def tile(item, cls=""): return '<span class="tile%s"><i>%s</i><small>%s</small></span>' % (" " + cls if cls else "", icon(item), item)


def sprite():
    """アイコンを1回だけ書いておき、<use> で呼ぶ。ブラウザーの窓だけは、自作の絵（公式のアイコンにないため）"""
    out = ['<symbol id="i-browser" viewBox="0 0 48 48"><rect x="5" y="9" width="38" height="30" rx="5" fill="#E3F7EF" stroke="#117865" stroke-width="3"/><path d="M5 18H43" stroke="#117865" stroke-width="3"/><path d="M11 13.6h.1M16 13.6h.1M21 13.6h.1" stroke="#117865" stroke-width="3" stroke-linecap="round"/></symbol>']
    for n in sorted(set(ITEM.values())) + ["microsoft"]:
        t = open(os.path.join(ICONS, n + ".svg"), encoding="utf-8").read(); head, inner = re.match(r"\s*<svg([^>]*)>(.*)</svg>\s*$", t, re.S).groups(); get = lambda k: (re.search(k + r'="([^"]+)"', head) or [None, None])[1]
        out.append('<symbol id="i-%s" viewBox="%s"%s>%s</symbol>' % (n, get("viewBox") or "0 0 48 48", ' fill="%s"' % get("fill") if get("fill") else "", re.sub(r"<title>.*?</title>", "", inner)))
    return '<svg class="sprite" width="0" height="0" aria-hidden="true">%s</svg>' % "".join(out)


def picture(name, alt):
    """README.md の図を、動きを止めて、そのまま載せる。押すと大きくなる（写真と同じ）"""
    t = open(os.path.join(ROOT, "docs", "readme", name + ".svg"), encoding="utf-8").read(); w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', t).groups()); still = "*{animation:none!important}"; a = "@media (prefers-reduced-motion:reduce){%s}" % still; assert a in t, name
    return '<figure class="pic"><button type="button" class="zoom" style="--W:%dpx;--r:%.4f" aria-label="図を大きくする"><span class="in"><img src="data:image/svg+xml;base64,%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"></span></button><figcaption>図を押すと、大きくなります。</figcaption></figure>' % (w, w / h, base64.b64encode(t.replace(a, still).encode()).decode(), w, h, alt)


def data(name): return "data:image/svg+xml;base64," + base64.b64encode(open(os.path.join(ICONS, name + ".svg"), "rb").read()).decode()


# ---------------------------------------------------------------- 布
def ribbon(y0, y1, th):
    """build_art.py の band() と同じ形を、割合で書いた切り抜きにする（大きさが変わっても、線のまま）"""
    n = 16; f = lambda v: "%.1f%%" % (100 * v)
    curve = lambda a, b, c, d: [tuple((1 - t) ** 3 * a[i] + 3 * (1 - t) ** 2 * t * b[i] + 3 * (1 - t) * t * t * c[i] + t ** 3 * d[i] for i in (0, 1)) for t in (k / n for k in range(n + 1))]
    return "polygon(%s)" % ",".join(f(x) + " " + f(y) for x, y in curve((.3, y0), (.55, y0 - .5), (.75, y0 + .25), (1.03, y1)) + curve((1.03, y1 + th), (.78, y0 + .25 + th * 1.1), (.56, y0 - .5 + th * 1.4), (.3, y0 + th * .2)))


def paper_weave(n=64, k=4):
    """紙で使う織り目。SVGのくり返しは、PDFの中で、見出しと同じ大きさの画像になって重いので、小さなPNGにする"""
    from PIL import Image, ImageDraw
    u = n * k / 4; a = Image.new("L", (n * k, n * k), 0); d = ImageDraw.Draw(a); d.polygon([(2 * u, 0), (4 * u, 2 * u), (2 * u, 4 * u), (0, 2 * u)], fill=13)
    for p, q in (((1, 1), (3, 3)), ((4, 0), (3, 1)), ((0, 4), (1, 3))): d.line([(p[0] * u, p[1] * u), (q[0] * u, q[1] * u)], fill=24, width=round(.19 * u))
    im = Image.new("LA", (n, n), (255, 0)); im.putalpha(a.resize((n, n), Image.LANCZOS)); o = io.BytesIO(); im.save(o, "PNG", optimize=True); return base64.b64encode(o.getvalue()).decode()


def tokens():
    """style.css の前に置く、計算で作る値：織り目（45度の市松。1辺15px）と、2本のリボン"""
    weave = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 4"><path d="M2 0 4 2 2 4 0 2Z" fill="#fff" fill-opacity=".05"/><path d="M1 1 3 3M4 0 3 1M0 4 1 3" stroke="#fff" stroke-opacity=".045" stroke-width=".19"/></svg>'
    return ":root { --weave: url(data:image/svg+xml;base64,%s); --rb1: %s; --rb2: %s; }\n@media print { :root { --weave: url(data:image/png;base64,%s); } }\n" % (base64.b64encode(weave.encode()).decode(), ribbon(1.2, .42, .26), ribbon(1.12, .12, .2), paper_weave())


# ---------------------------------------------------------------- 始めのページの帯
ORBIT = (("Plan", 1.96), ("Semantic model", 7.32), ("Report", 3.09), ("Lakehouse", 4.8), ("Pipeline", 3.63), ("Notebook", 4.58), ("SQL database", 6.18), ("Ontology", 4.27))   # 名前と、その長さ（文字の大きさを1としたとき）


def orbit():
    """hero.svg の右の絵。まんなかにFabric、まわりに、使う8種類のアイテム"""
    size, R = 22, 186; out = ['<svg class="orbit" viewBox="-278 -248 556 500" role="img" aria-label="Microsoft Fabricのアイコンと、使う8種類のアイテム">'] + ['<circle r="%d" class="o%d"/>' % (r, k) for k, r in enumerate((R, 238, 128))]
    out.append('<circle r="98" class="beat"/><circle r="78" fill="#fff"/><use href="#i-fabric" x="-52" y="-52" width="104" height="104"/><g class="run">%s</g><g class="turn">' % "".join('<circle cx="%.0f" cy="%.0f" r="6" fill="%s"/>' % (128 * math.cos(t), 128 * math.sin(t), c) for t, c in ((0, "#FFC83D"), (2.1, "#A9F2E2"), (4.2, "#58CCF7"))))
    for i, (n, w) in enumerate(ORBIT):
        t = math.radians(i * 45 - 67.5); w = w * size + 22
        out.append('<g transform="translate(%.0f %.0f)"><g class="up"><circle r="42" class="p"/><use href="#i-%s" x="-29" y="-31" width="58" height="58"/><rect x="%.0f" y="31" width="%.0f" height="32" rx="16" fill="#052A24"/><text y="55" font-size="%d">%s</text></g></g>' % (R * math.cos(t), R * math.sin(t), ITEM[n], -w / 2, w, size, n))
    return "".join(out) + "</g></svg>"


def spark():
    """織り目のところどころが、ゆっくり光る。位置は、織り目に合わせる"""
    T = 21.2; at = [((i * 37) % 48, (i * 23) % 21, i) for i in range(18)]
    return '<svg class="spark" aria-hidden="true">%s</svg>' % "".join('<path d="M%.1f %.1fl10.6 10.6-10.6 10.6-10.6-10.6z" fill="%s" style="animation-delay:%.1fs"/>' % (T * x + T / 2, T * y, ("#3BD9BC", "#fff", "#A9F2E2")[i % 3], i * .34) for x, y, i in at)
