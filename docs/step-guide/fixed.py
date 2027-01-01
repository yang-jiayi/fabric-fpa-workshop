# -*- coding: utf-8 -*-
"""手順ではないページ：使い方、役割と組、問いとの対応、Fabric Planningの向き・不向き、困ったとき、画面の言葉、用語。サインインだけは、手順の形で書く。

どのページも、参加者用に入れてよいことだけを書く。進行役用だけに入れるものは、edition か f(…) で分ける。
"""
import json, os, re

import art
from guide import ASSIGN, CHAPTERS, GROUPS, HERE, ROOT, TEAMS

# 4つの問い
ASKED = {
    "①": "部門の見込みを、ファイルを配らずに集められるか？",
    "②": "子会社の見込みと、連結会計の数字の違いを、すぐに見つけて、理由まで残せるか？",
    "③": "事業ごとの利益を、毎月自動で出せるか。配賦率や様式が変わったとき、自分たちで直せるか？",
    "④": "人数や稼働率を変えたときの利益を、その場で比べて、予算を決められるか？"}
ANSWER = {
    "①": "間接部門は、1つの画面に見込みを入れて提出し、経営管理が同じ画面で確かめます。直接部門は、自分の部門だけが見えるレポートを開きます。どちらも、Excelを配りません。",
    "②": "見込みは、画面に入力して集めます。KPIは、数え方をそろえた値に画面で直し、連結会計システムに登録するファイルを作ります。連結会計システムから取り出したファイルは、決まった場所に置くと、見込みとの差がある科目だけが一覧に出ます。差の理由は、担当者の名前と一緒に残ります。",
    "③": "同じデータから、事業別とBU別のPLを作ります。配賦率と対応表は、経営管理の担当者が画面で直します。計算式と帳票の様式も、画面で変えます。直した結果は、PLに出ます。",
    "④": "部門、拠点、子会社の見込みを1つにまとめ、全社の着地見込みを出します。前提を変えた案を並べて比べ、統計による予測も見ます。来年度の予算は、目標と前提を見せるところから、拠点の計画、足りない分の割り振り、確定までを、1つの画面で行います。"}
NOT_COVERED = [
    ("会計システムとの直接の接続", "①③", "取り出した後の形のファイルを使います。"),
    ("連結会計システムとの直接の接続", "②③", "取り出しは、ファイルを決まった場所に置くところから始めます。登録は、登録するファイルを作るところまでです。連結会計システムへのアップロードは、人が行います。"),
    ("KPI管理表との直接の接続", "②", "KPIの調整は、画面の表で行います。KPI管理表には書き込みません。"),
    ("PPTの説明資料の作成", "④", "拠点が作っている説明資料は、この画面では作れません。計画の根拠は、数字と同じ行に、文で残します。")]
# 章の終わりに足す文。画面で作らないものが、どの資料にあるか（章の名前と手順の番号は、check.py が、構築手順と照らす）
AFTER = {"make-load": ("照合の作り方", "見込みとの差を出す「照合」の計算は、スクリプトとモデル（計算式をまとめたもの）で作り、作り方は、別の資料「環境の構築手順」の「5　照合とPL」（手順8から11）にあります。"),
         "make-forecast": ("ほかのシートと、モデル", "子会社見込み、換算レート、統計予測、直接部門見込みのシートは、写真での作り方がありません。設定は、別の資料「環境の構築手順」の付録（「計画シートの設定」）にあります。数字の元になるモデルと、計画シートをまとめて作るスクリプトは、同じ資料の「4　計画シートとレポート」（手順5から7）にあります。")}
# 28の工程が、どの手順に当たるか。右は、手順のid（なければ、わけを書く）。④の None より後は、工程のほかに見せること
PROCESS = {
    "①": [("実績の取り込み", [], "会計システムから取り出した想定のデータを、先に入れてあります。"), ("部門別の集計", ["s2-open", "s4-cost"], ""), ("部門への公開", ["s2-open", "s4-cost"], ""), ("見込みの入力", ["s2-input"], ""), ("増減の理由の記入", ["s2-input", "s2-submit"], ""), ("承認と差し戻し", ["s2-review", "s2-return"], ""), ("予算との差の確認", ["s2-list", "s2-history", "s4-cost"], "")],
    "②": [("現地通貨での入力", ["s2-subsidiary", "s3-reforecast"], ""), ("実績の取り込み", ["s4-import"], ""), ("見込みとの照合", ["s4-recon"], "「届いたファイル」に、届いた会社の数が出ます。"), ("差の理由の記録", ["s4-reason", "s5-why"], ""), ("KPIの調整", ["s4-kpi"], ""), ("登録用のファイル", ["s4-upload"], "連結会計システムへのアップロードは、人が行います。"), ("経営への報告", ["s4-recon", "s4-pl"], "")],
    "③": [("実績の取り込み", ["s4-import"], ""), ("科目の読みかえ", ["s4-map"], ""), ("共通費の配賦", ["s4-rate"], ""), ("事業ごとの計算", ["s4-rate", "s4-form"], ""), ("帳票の作成", ["s4-pl", "s4-form"], ""), ("結果の確認", ["s4-recon", "s4-result"], ""), ("関係者への公開", ["s4-pl", "s4-cost"], "")],
    "④": [("目標と前提の設定", ["s3-budget-open"], "前提と計算式は、シートに入れてあります。"), ("拠点の計画の入力", ["s3-budget-input", "s3-budget-submit"], "拠点ごとのファイルは作りません。"), ("全社の合計", ["s3-budget-review"], ""), ("差の割り振り", ["s3-budget-adjust", "s3-budget-final"], "確定で変えられなくなるのは、数字だけです。"), ("締めた月の更新", ["s3-company", "s3-close", "s3-site", "s3-change"], ""), ("案の比較", ["s3-cases"], ""), ("予算と実績の比較", ["s3-forecast", "s4-cost"], ""),
        None, ("組織変更の影響", ["s5-impact"], "")]}
# Fabric Planningの向き・不向き。文は、README.md か docs/workshop-design.md の1.8と同じにする（check.py が照らす）。表は、doc_table で、そこから読む
FIT = {
    "結論": "4つの業務を、すべてFabric Planningで作ることは、お勧めしません。向いているのは、人が数字を入れて、確認して、決めるところです。数字を取り込む、加工する、見るだけのところは、Data FactoryとPower BIで作ります。組み合わせれば、4つの業務は、どれも改善を見込めます。",
    "数": "28の工程のうち、Fabric Planningで作るのは11、Data Factory、Power BIなどで作るのは16、人が決めるのは1です。",
    "図": "28の工程を、何で作るか。Fabric Planningで作るのは11（部門別コスト3、子会社の月次報告3、子会社のPL作成0、予算と見込みの管理5）、Data Factory、Power BIなどで作るのは16、人が決めるのは1",
    "見分け方": "3つとも「はい」なら、向いています。1つ目が「いいえ」の業務は、まず、Data FactoryやPower BIで作ることを考えます。ほかの業務に広げるときも、同じ質問が使えます。",
    "表の見方": "転記は、数字を写すだけで、人の判断が入らないので、1つ目は「いいえ」です。KPIの調整は、入力と記録が要るので、PowerTable（表の形で直す機能）を使います。",
    "実績": "①の間接部門で直しているのが、見込みではなく、確定した実績のときは、向いていません。実績は、会計システムで直します。",
    "理由": "入力用の表を作れば、見た目は、4つとも作れます。それでもお勧めしないのは、次の仕様があるからです。",
    "選び方": "予算や見込みの管理には、専用の製品もあります。どれを土台にするかは、4つの質問で選べます。Fabricの違いは、入力だけでなく、取り込み、照合、レポートまでを、1つの土台で作れることと、公開されている価格で、費用を先に計算できることです。入力の画面がExcelそのものであることや、社内のサーバーで動かすことが条件なら、ほかの製品のほうが合います。",
    "選び方の図": "製品の選び方。人が数字や表を入れたり直したりするか（いいえなら、Power BIだけで作る）、クラウドのサービスを使えるか（いいえなら、社内で動く製品を探す）、取り込みや照合、レポートも直すか（いいえなら、専用の製品とも比べる）、入力の画面はブラウザーでよいか（いいえなら、組み合わせて作る）。4つとも「はい」なら、Microsoft Fabricが合う",
    "比べ方": "迷うときは、同じ題材と、同じ物差しで、両方を試します。",
    "立場": "この選び方は、Fabricの側からまとめたものです。ほかの製品の仕様は、提供元の資料で確かめてください。"}


def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def tb(head, rows, cls=""): return '<div class="scroll"><table class="%s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, "".join("<th>%s</th>" % h for h in head), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))
def h2(id, t): return '<h2 id="%s">%s</h2>' % (id, t)


def doc_table(path, after):
    """文書の、after という行の後の、始めの表。[[見出し], [マス, …], …]"""
    s = open(os.path.join(ROOT, *path.split("/")), encoding="utf-8").read(); assert s.count("\n%s\n" % after) == 1, (path, after)
    lines = re.search(r"(?:^\|.*\n?)+", s.split("\n%s\n" % after)[1], re.M)[0].splitlines(); return [[esc(c.strip()) for c in l.strip().strip("|").split("|")] for l in lines if not re.fullmatch(r"[|\s:-]+", l)]


def stack(head, rows, short, cls=""):
    """幅の広い表。狭い画面では、1行を1つのまとまりにして縦に並べ、マスの前に短い見出し（short）を付ける。rows は (行のclass、マス)"""
    return '<div class="scroll"><table class="stack %s"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, "".join("<th>%s</th>" % h for h in head), "".join("<tr%s>%s</tr>" % (' class="%s"' % k if k else "", "".join('<td data-h="%s"%s><div>%s</div></td>' % (h, "" if i else ' class="hd"', c) for i, (h, c) in enumerate(zip(short, r)))) for k, r in rows))


def pages(edition, steps):
    """steps は、JSONから読んだ手順のページ（この版に入るものだけ）"""
    fac = edition == "facilitator"; f = lambda s: s if fac else ""; have = {p["id"] for p in steps}
    go = lambda id, t: '<a href="#%s">%s</a>' % (id, t) if id in have or id in FIXED else t
    role = lambda r: '<span class="role %s">%s</span>' % (ROLE_CLASS[r], r)
    out = []

    def page(id, chapter, title, html, goal="", **k): out.append(dict(dict(id=id, chapter=chapter, title=title, html=html, goal=goal, questions=[], role=[]), **k))

    # ------------------------------------------------ はじめに
    n = lambda c: sum(p["chapter"] == c for p in steps)
    first = lambda c: next(p["id"] for p in steps if p["chapter"] == c)
    # READMEのセッションの帯と同じ形。左に番号かアイコン、右に、使うもの
    left = lambda c: '<i class="no"><b>%d</b></i>' % art.NUMBER[c] if c in art.NUMBER else '<i class="no">%s</i>' % art.tile(art.USES[c][0])
    band = lambda c, id, text: '<li><a class="band%s" data-c="%s" href="#%s">%s%s</a></li>' % (" ribbon" if c in art.NUMBER else "", art.COLOR[c], id, left(c), text)
    tile = lambda c: band(c, first(c), '<b>%s</b><span>%s</span><small>%dページ</small>%s' % (CHAPTERS[c]["short"], CHAPTERS[c]["long"], n(c), '<span class="uses">%s</span>' % "".join(map(art.tile, art.USES[c])) if c in art.NUMBER else ""))
    about = {"当日の操作": "セッションの順に並べました。セッション1、6、7は、説明と話し合いなので、画面の操作はありません。", "画面での作り方": "Workshopの後、PoCで同じ画面を作るときに使います。写真に出る名前（<code>lh_sample_workshop</code>、<code>練習_子会社</code> など）は、自分で作ったものの名前に読みかえます。", "始めの状態に戻す": "進行役だけが行います。"}
    # 章が1つだけのまとまりは、章の代わりに、中のページを並べる
    inside = lambda cs: [tile(c[0]) for c in cs if n(c[0])] if len(cs) > 1 else [band(cs[0][0], p["id"], "<b>%s</b>" % esc(p["title"])) for p in steps if p["chapter"] == cs[0][0]]
    tiles = "".join('<h3>%s</h3><p>%s</p><ul class="bands%s">%s</ul>' % (g, about.get(g, ""), "" if g == "当日の操作" else " two", "".join(x)) for g, x in ((g, inside(cs)) for g, cs in GROUPS if g != "はじめに") if x)
    page("home", "intro", "この手順書の使い方", h2("home-start", "始め方") + """<ol class="plain start">
<li>上の「あなたの組」で、番号を選びます。手順の中の名前と、入れる数字が、その組のものに変わります。</li>
<li>左の一覧（狭い画面では「目次」）で、手順を選びます。「担当者」「経営管理」を押すと、その役の手順だけに絞れます。</li>
<li>番号の順に操作します。写真の黄色の枠が、押す所や、見る所です。写真を押すと、大きくなります。</li></ol>""" +
        h2("home-list", "手順の一覧") + tiles +
        h2("home-look", "手順の見方") + '<div class="legend" data-c="mint">' + "".join("<div>%s<p>%s</p></div>" % x for x in (
            ('<span class="n">1</span>', "操作の順番です。1つの番号で、1つの操作をします。"),
            ('<span class="chip"><span>114.9</span><i>コピー</i></span>', "入力する文字です。押すとコピーできるので、画面に貼り付けます。"),
            ('<span class="tagbox check">確かめること</span>', "操作の後に、画面がこうなっていれば正しく進んでいます。"),
            ('<span class="tagbox note">メモ</span>', "うまくいかないときや、知っておくとよいことです。"),
            ('<svg class="where" viewBox="-20 -20 1877 985" aria-hidden="true"><rect width="1837" height="945" class="a"/><rect x="1000" y="420" width="837" height="260" class="b"/></svg>', "写真の左下の小さな図です。画面の一部だけを写した写真で、画面のどこを写したかを、緑で示します。")) + ((('<span class="tagbox fac">進行役</span>', "進行役用だけに出る補足です。"),) if fac else ())) + "</div>" +
        h2("home-photo", "写真と数字について") + """<ul>
<li>写真は、進行役の画面のものです。担当者の画面には、自分の部門と拠点だけが出ます。</li>
<li>画面の写真は、説明用に加工してあります。</li>
<li>会社、人、金額は、すべて架空の「サンプル社」のものです。金額の単位は、断りがなければ百万円です。</li>
<li>画面のメニューの一部は、英語で表示されます。意味は、""" + go("words", "画面の言葉") + "にあります。</li></ul>" +
        h2("home-print", "印刷するとき") + "<p>見たいページの右上の「印刷」を押すと、そのページだけを印刷できます。ブラウザーの印刷（Ctrl＋P）では、全部のページが出ます。写真が多いので、300枚を超えます。組を選んでから印刷すると、その組の数字だけが出ます。</p>",
        jump="".join('<a class="pill" data-c="%s" href="#%s">%s</a>' % (art.COLOR[c], first(c), CHAPTERS[c]["short"]) for c in art.NUMBER if n(c)), goal="Fabric Planning Workshopの操作を、1つずつ、画面の写真つきで説明します。" + f("進行役用です。当日の答えが入っています。"))

    page("roles", "intro", "役割と、組の担当", h2("roles-who", "役割") + tb(["役割", "すること", "使う画面"], [
            [role("担当者"), "Aさんの役です。部門や拠点の見込みと、来年度の計画を入力して、提出します。", "計画シート"],
            [role("経営管理"), "Bさんの役です。提出された数字を確かめて、承認するか、差し戻します。差の理由、配賦率、対応表、KPIも直します。12の間接部門の1つにも、同じ名前の部門がありますが、この手順書では、役の名前です。", "計画シート、変更の表"],
            [role("進行役"), "月の締め、ファイルの取り込み、質問など、全体に関わる操作を見せます。参加者は、画面を見ます。", "すべて"]] + ([[role("作る人"), "Workshopの後に、同じ画面を作る人です。当日の操作はありません。", "すべて"]] if any(p["chapter"].startswith("make-") for p in steps) else []), "w1") +
        h2("roles-pair", "2人の分担") + tb(["セッション", "Aさん（担当者）", "Bさん（経営管理）"], [
            ["<span class=\"nw\">セッション2</span>", "見込みを入力して、提出する", "確認して、承認か差し戻しを選ぶ"], ["<span class=\"nw\">セッション3</span>", "拠点の見込みと、来年度の計画を入力する", "3つの案を比べる。来年度の計画を確認する"], ["<span class=\"nw\">セッション4</span>", "カードを読み上げ、答え合わせをする", "組1〜4は、差の理由と配賦率を直す。組5は、対応表とKPIを直す"]]) +
        h2("roles-team", "組の担当") + art.picture("company", "題材の会社は、架空のコンサルティング会社「サンプル社」。国内5拠点の利益から、12の間接部門と10の直接部門の費用を引き、海外子会社4社の利益を足すと、全社の営業利益になる") + '<div class="scroll"><table class="teams"><thead><tr><th>組</th><th>セッション2<br>間接部門</th><th>セッション3<br>拠点</th><th>セッション4<br>子会社</th></tr></thead><tbody>%s</tbody></table></div>' % "".join('<tr data-team="%d"><td class="tc">組%d</td><td>%s</td><td>%s</td><td>%s</td></tr>' % ((t, t) + tuple(esc(ASSIGN[t][k]) for k in ("部門", "拠点", "子会社"))) for t in TEAMS),
        goal="2人1組で、担当者と経営管理の役を分けて操作します。")

    # ------------------------------------------------ 問いとの対応
    body = art.picture("types", "集める型は、人が判断して、数字を入れる業務。Fabric Planningで作る。作って届ける型は、数字がもうあって、見るだけの業務。Data FactoryとPower BIで作る。たどる型は、理由や影響を表をまたいで調べる業務。Ontologyで作る")
    for q, t in ASKED.items():
        names = {p["id"]: p for p in steps}; rows = []; parts = [rows]
        for x in PROCESS[q]:
            if x is None: rows = []; parts.append(rows); continue
            n, ids, why = x; on = [i for i in ids if i in names]; rows.append([n, "".join('<a class="line" href="#%s">%s　<small>%s</small></a>' % (i, esc(names[i]["title"]), CHAPTERS[names[i]["chapter"]]["short"]) for i in on) + why])
        body += h2("q%d" % (1 + "①②③④".index(q)), "問い%s" % q) + '<blockquote>%s</blockquote><p>%s</p>' % (t, ANSWER[q]) + "".join(("<h3>%s</h3>" % h if h else "") + tb([w, "当たる手順"], r, "w2") for h, w, r in zip(("予算と見込みの工程", "工程のほかに見せること") if len(parts) > 1 else ("",), ("工程", "仕事"), parts))
        make = [(c, next((p["id"] for p in steps if p["chapter"] == c and q in p.get("questions", [])), None)) for c in CHAPTERS if c.startswith("make-")]
        if any(i for _, i in make): body += '<p class="more"><b>画面での作り方</b>' + "、".join('<a href="#%s">%s</a>' % (i, CHAPTERS[c]["short"]) for c, i in make if i) + ("。照合の計算は、スクリプトとモデルで作ります（別の資料「環境の構築手順」）" if q == "②" and dict(make).get("make-load") else "") + "</p>"
    body += h2("not-covered", "扱っていないこと") + "<p>次のことは、このWorkshopの手順にはありません。直接の接続は、使っているシステムの仕様がわかってから、PoCと並行して確かめます。</p>" + tb(["扱っていないこと", "問い", "理由"], [["<b>%s</b>" % a, b, c] for a, b, c in NOT_COVERED], "w3")
    page("questions", "intro", "4つの問いと、手順の対応", body, goal="4つの問いと、28の工程が、どの手順に当たるかをまとめました。")

    # ------------------------------------------------ Fabric Planningの向き・不向き
    ask, why = doc_table("docs/workshop-design.md", "**Fabric Planningを使うかどうかの、見分け方**"), doc_table("README.md", "### Fabric Planningが向いているのは、4つの業務の一部だけ")
    asked = ["業務", "1　判断と入力", "2　承認と記録", "3　これからの数字", "作り方"]; assert [h[:2] for h in ask[0][1:4]] == ["1 ", "2 ", "3 "] and why[0] == ["Fabric Planningの仕様", "4つの業務で困ること", "代わりに使うもの"], (ask[0], why[0])
    yes = lambda c: "<b>はい</b>" if c == "はい" else c; whole = lambda c: re.sub(r"Fabric Planning|Data Factory|Power BI", lambda m: '<span class="nw">%s</span>' % m[0], c)   # 製品の名前は、途中で折らない
    page("fit", "intro", "Fabric Planningの向き・不向き",
        h2("fit-where", "向いているのは、4つの業務の一部だけ") + "<p>%s</p><p>%s</p>" % (FIT["結論"].replace("人が数字を入れて、確認して、決めるところ", "<b>人が数字を入れて、確認して、決めるところ</b>"), FIT["数"]) + art.picture("fit", FIT["図"]) +
        "<p>このWorkshopの画面では、Fabric Planningが「計画シート」と「変更の表」（PowerTable）、Data Factoryが「パイプライン」、Power BIが「部門別コストレポート」と「照合とPL」に当たります。</p>" +
        h2("fit-ask", "見分ける3つの質問") + '<ol class="plain start">%s</ol><p>%s</p>' % ("".join("<li>%s</li>" % h[2:] for h in ask[0][1:4]), FIT["見分け方"]) +
        stack(asked, [("fits" if r[1:4] == ["はい"] * 3 else "", [r[0]] + [yes(c) for c in r[1:4]] + [whole(r[4])]) for r in ask[1:]], asked, "ask") + "<p>%s</p>" % FIT["表の見方"] +
        '<div class="tagbox note"><b>メモ</b><div>%s</div></div>' % FIT["実績"] + f('<div class="tagbox fac"><b>進行役</b><div>開く前に、どちらを直しているかを確かめます。実績を直しているときは、セッション2の題材を、②の見込みの収集に変えます。</div></div>') +
        h2("fit-why", "すべてをFabric Planningで作らない、4つの理由") + "<p>%s</p>" % FIT["理由"] +
        stack(why[0], [("", [a, b, re.sub(r"^[^（]+", lambda m: "<b>%s</b>" % whole(m[0]), c)]) for a, b, c in why[1:]], ["仕様", "困ること", "代わりに"], "why") +
        "<p>仕様は、2026年12月時点の、Microsoftの公式の説明によります。くわしい数字と出典は、別の資料「環境の構築手順」の付録「すべてをFabric Planningで作らない理由」にあります。</p>" +
        h2("fit-choose", "ほかの製品と比べるときの、選び方") + "<p>%s</p>" % FIT["選び方"] + art.picture("choose", FIT["選び方の図"]) + "<p>%s%s</p>" % (FIT["比べ方"], FIT["立場"]) +
        h2("fit-day", "当日の決め方") + "<p>当日は、この見立てを画面で確かめます。何で作るかは、最後のセッション7で、参加者が決めます。業務ごとに、「判定シート」に書きます。どの工程を、どの手順で見るかは、「" + go("questions", "4つの問いと、手順の対応") + "」にまとめました。</p>",
        goal="4つの業務の28の工程を、何で作るとよいかをまとめました。")

    # ------------------------------------------------ 画面のアドレス（進行役用だけ）
    if fac:
        url = addresses(); link = lambda n: '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(url[n]), n) if url.get(n) else "<b>%s</b>" % n
        page("screens", "intro", "画面のアドレス", "<p><b>始める前に</b>　Fabricの画面のいちばん上に並ぶ、開いているアイテムは、20個までです。使っていないものを「×」で閉じておきます。21個目を開くと、「Only 20 items can be opened at one time」と出て、開けません。</p>" + ("" if url else "<p><b>名前をリンクにするには</b>　自分の環境のアドレスを <code>docs/step-guide/addresses.json</code> に書いて、このページを作り直します。書き方は、同じフォルダーの <code>README.md</code> にあります。</p>") + "".join(h2("screens-%d" % i, t) + tb(["画面", "すること", "当たる手順"], [[link(n), w, "".join('<a class="line" href="#%s">%s</a>' % (k, esc(next(p["title"] for p in steps if p["id"] == k))) for k in ids if k in have) or "－"] for n, w, ids in rs], "w6") for i, (t, rs) in enumerate(SCREENS, 1)), goal="名前を押すと、新しい窓で開きます。Fabricにサインインしているときだけ、見られます。参加者用のワークスペースにも作った後は、計画シート、部門別コストレポート、「計画シートを元に戻す」は、そちらのアドレスに書きかえます。" if url else "進行役が開く画面と、そこで行う手順の一覧です。", edition="facilitator")

    # ------------------------------------------------ 困ったとき
    link = lambda t: t if fac else ""
    rows = [
        ["画面が開かない", "サインインしたアカウントが、カードのアカウントと同じかを確かめます。違うときは、InPrivateウィンドウで開き直します。" + (" " + go("signin", "サインインの手順") if True else "")],
        ["計画シートの、表の場所が真っ白のまま", "左の「Explorer」で、ほかのシートを押してから、元のシートに戻ります。一覧が閉じているときは、左上の「≫」を押します。"],
        ["マスが、入力できる形にならない", "もう一度ダブルクリックします。だめなら、マスを1回押してから、ダブルクリックします。表を横に動かした後は、動きが止まってから押します。"],
        ["数字を入力できない", "灰色の月は、締めた月なので変更できません。月と行が合っているかを確かめます。"],
        ["数字を入れたら、「Error」「Unexpected token」と出た", "前の数字が残ったまま打っています。「OK」を押し、入力欄を全部消してから、入れ直します。"],
        ["「Cannot update some values」と出た", "入力できる範囲を超えています。百万円の単位で入れているかを確かめます。"],
        ["入力しても、合計が変わらない", "Enterキーを押したかを確かめます。変わらないときは、画面を読み込み直します。"],
        ["ほかの人の入力が見えない", "画面の下の「Sync」を押し、10秒ほど待ちます。変わらないときは、もう一度押します。"],
        ["間違えて入力した", "もう一度同じマスを選び、正しい数字を入れます。"],
        ["直して出し直したのに、「差し戻し」のまま", "出し直した人が「Sync」を押してから、「提出」を選び直します。経営管理も「Sync」を押します。"],
        ["「Cell History」が灰色で、押せない", "見たいマスを、もう一度押します。マスに緑の枠が出ると、押せます。"],
        ["「変更の表」に行が出ない、古い数字が出る", "いちばん下の「Refresh」を押します。"],
        ["「変更の表」が「Loading」のまま進まない", "別のシートを開いてから戻ります。だめなら、画面を読み込み直します。"],
        ["「変更の表」で「Confirm Action」と出た", "保存していない入力があります。右上の「×」で戻り、「Save to Database」を押します。「Discard and Proceed」を押すと、入力した内容が消えます。"],
        ["どの操作でも直らない", "手を挙げて、補助者を呼んでください。無理に続けなくて大丈夫です。"]]
    more = [
        ["サインインできない人がいる", "予備のアカウントを渡します。それでもだめなら、隣の人の画面を2人で使います。"],
        ["「Unable to open」「Only 20 items can be opened at one time」と出て、開けない", "画面のいちばん上に並ぶ、開いているアイテムが20個になっています。「OK」を押し、使っていないものを「×」で閉じてから、もう一度開きます。"],
        ["ほかの部門の数字が見えている", "その組の画面を閉じてもらい、進行役の画面で進めます。権限は、休憩中に確かめます。"],
        ["1月まで締めてしまった", "「12月の締めの後」の状態に戻します（約4分）。その間は、予備の画面で説明します。"],
        ["12月の締めに、時間がかかりすぎる", "子会社の見直しの反映を省きます。全社は5,982.7、拠点の入力の後は5,952.7（計算上の値）になり、スライドの数字と1ずれます。"],
        ["数字が変わらなくなり、「Something went wrong」や「Capacity isn't available」と出た", "容量が止まっています。再開したら、進行ガイドの「容量を再開した日」のとおりに、始めの数字が合うかを見ます。"],
        ["「計画シートを元に戻す」を開いたら、「Another user has saved changes to this notebook」と出た", "「View changes」を押し、左の「Saved version」の「Keep this version」を押します。右を選ぶと、古い内容に戻ります。"],
        ["「提出」などの選択肢が消えた", "選択肢の右のごみ箱の絵を押した可能性があります。その組は、口頭で提出したことにして進めます。"],
        ["計画シートの編集の画面で、「Confirm Action」と出た", "「Save and Proceed」を押します。次の画面が出るまで、15秒ほどかかります。"],
        ["「Run」を押しても、取り込みが始まらない", "右に出る「Pipeline run」で「OK」を押したかを確かめます。"],
        ["取り込みが終わっても、照合の一覧に出ない", "「照合とPL」の「Refresh visuals」を押します。2分待っても出なければ、<code>nb_sample_setup</code> を <code>end</code> で動かし、直した後の画面で説明します。"],
        ["照合の一覧は出たのに、「理由が未記入の行」が0と出る", "2分ほど待って、もう一度「Refresh visuals」を押します。"],
        ["経営管理のアカウントで、「変更の表」を開けない、保存できない", "進行役の画面で「変更の表」を開き、経営管理の担当者が1組ずつ操作します。"],
        ["Ontologyが、数字のない説明を返す", "聞き直しの文を使います。それでも違うときは、「照合とPL」の「予備1 差の理由」「予備2 組織変更」で、同じ道筋を見せます。"],
        ["Ontologyの答えから、「担当者」が抜けた", "続けて「採用と人材開発の、入力する人と承認する人を、名前で教えてください」と聞きます。それでも出ないときは、「照合とPL」の「予備2 組織変更」を見せます。"],
        ["参加者から、Ontologyへの別の質問が出た", "聞けることと、聞くときのこつは、" + go("s5-backup", "うまくいかないときの見せ方") + "の下の表にあります。大事な数字は、元の画面で確かめてから伝えます。"]]
    page("trouble", "help", "困ったとき", h2("trouble-list", "起きたことと、すること") + tb(["起きたこと", "すること"], rows, "w4") + (h2("trouble-fac", "進行役がすること") + tb(["起きたこと", "すること"], more, "w4") if fac else ""), goal="画面で起きたことから、することを探せます。")

    page("words", "help", "画面の言葉", h2("words-plan", "計画シート") + tb(["画面の表示", "意味"], [
            ["Explorer", "シートの一覧"], ["Saving values、Values saved", "入力した数字を保存しています、保存しました"], ["Cannot update some values", "入力できる範囲を超えたため、数字を変えられません"], ["Error、Unexpected token", "入力に、読めない文字があります。前の数字が残っていると出ます"], ["Collapse、Specific Level", "行をたたみます、たたむ段を選びます"], ["Search for an option", "一覧から選びます。文字は入れなくて構いません"], ["Values", "数字の列の見出し。意味はありません"], ["fx が付いた列", "計算の列。入力できません"], ["Sync", "ほかの人の入力を取り込んで、画面を新しくします"], ["Session ready", "画面の準備ができました"], ["Reading、Editing", "入力と閲覧の画面、編集の画面。参加者は、Readingのままで入力できます"], ["Planning、Cell History", "入力を助ける道具のメニュー、選んだマスの変更の履歴。1回目の変更では、直した後の数字だけが出ます"], ["No history found", "直した記録がありません。行の全体を選んだときにも出ます"], ["Restore", "前の数字に戻すボタン。押さないでください"]], "w5") +
        h2("words-close", "月の締め、見直し、予測（進行役の操作）") + tb(["画面の表示", "意味"], [
            ["Confirm Action", "シートを移るときの確認"], ["Save and Proceed、Discard and Proceed", "保存して進みます、保存しないで進みます"], ["Model", "計算、締め、予測のメニュー"], ["Period、Close Period", "期間、月を締めます"], ["Close Period till、Custom", "どこまで締めるか、月を自分で選びます"], ["Selected Period、Closed Period", "選んだ月、締まる期間"], ["Preview、Save", "保存の前に確かめます、保存します"], ["Measure updated successfully", "締めが反映されました"],
            ["Reforecast、Reforecast Column", "見込みを、別の数字に置きかえます"], ["Open periods Re-Forecasted successfully.", "締めていない月の見込みを、入れかえました"], ["Copy Source、Source Periods", "写す元の数字、写す期間"], ["Dec、Apply", "12月、反映します"], ["Predict、Run Forecast", "統計で予測します、予測を始めます"], ["Confidence Range", "予測が、どれくらい外れそうかの幅"], ["Save Forecast", "予測を、表に入れます"]], "w5") +
        h2("words-budget", "来年度の予算（進行役の操作）") + tb(["画面の表示", "意味"], [
            ["Fields、Data", "表に出す項目を選ぶ欄。「»」で閉じます"], ["Rules、Locking rule", "入力の決まりのメニュー、変えられなくする決まり"], ["Rows Selection", "決まりを、どの行に付けるか"], ["All Rows、Custom", "全部の行、自分で選ぶ"], ["Custom Rows、1 selection", "自分で選んだ行、1つ選びました"], ["Submit、Create", "選んだ行を決めます、決まりを作ります"], ["Input Rules", "付けた決まりの一覧"],
            ["Export", "ファイルに書き出します"], ["Excel、PDF", "書き出すファイルの種類。Excelを使います。PDFは、日本語の文字が抜けます"]], "w5") +
        h2("words-table", "変更の表") + tb(["画面の表示", "意味"], [
            ["Loading", "読み込んでいます。消えるまで待ちます"], ["Save to Database", "入力した内容を保存します"], ["Save Changes?、Proceed", "保存しますか、進みます"], ["Don't show this again", "次から、この確認を出しません。印を付けないでください"], ["Data saved successfully.", "保存できました"], ["Refresh、Refresh Successful", "最新の内容を読み直します、読み直しました"], ["Confirm Action", "保存していない入力があるときの確認です"], ["Discard Changes、Discard and Proceed", "入力した内容を捨てます。押さないでください"],
            ["PowerTable、Audit", "直した記録を開くボタンがある帯と、そのボタン"], ["Row Id", "行の番号"], ["Old Value、New Value", "前の値、新しい値"], ["Updated At、Updated By", "直した日時、直した人"], ["Back to PowerTable", "表に戻ります"]], "w5") +
        h2("words-report", "レポート（照合とPLなど）") + tb(["画面の表示", "意味"], [["Pages", "ページの一覧"], ["Refresh visuals", "画面の数字を、最新にします"], ["Reset to default、Reset", "絞り込みを消して、始めの画面に戻します"]], "w5") +
        h2("words-form", "計算式と様式の変更") + tb(["画面の表示", "意味"], [
            ["Viewing、Editing", "見るだけの画面、直せる画面。右上で切り替えます"], ["Data", "表と計算式の一覧"], ["Search", "名前で探す欄"], ["New measure", "計算式を足します"], ["Working on it", "処理しています。消えるまで待ちます"], ["Properties、Formatting", "選んだものの設定、数字の見せ方の設定"], ["Percentage format、Yes", "%で出す設定、オン"], ["Decimal places", "小数点より下の桁数"], ["Visualizations", "表やグラフの作りを決める欄"], ["Values", "表に出す数字の一覧"], ["Move、Up", "並びを動かします、1つ上へ"], ["Save、Report saved", "保存します、レポートを保存しました"]], "w5") +
        (h2("words-make-plan", "計画シートを作るとき") + tb(["画面の表示", "意味"], [
            ["Create new sheet、New Planning Sheet", "新しいシートを作ります、計画シートを足します"], ["Semantic Model、Select Semantic Model", "モデル（数字の元の表と、計算式をまとめたもの）、モデルを選ぶ欄"], ["Connect、Got it", "つなぎます、案内を閉じます"], ["Fields", "画面に置く項目の欄"], ["Rows、Columns、Values", "行、列、値"], ["Move to、Remove field", "別の場所へ移します、外します"],
            ["Filters、Page level", "絞り込み、今のシートだけの絞り込み"], ["Add Dimension", "期間の設定の行を足します"], ["Table、Dimension", "表、項目"], ["Interval、Format", "期間の種類（年、月など）、書き方"], ["Year、Month", "年、月"], ["Save changes to proceed、Save and continue", "先に保存が要ります、保存して続けます"],
            ["Forecast", "締めた月は実績、これからの月は入力や計算、という列を作ります"], ["Measure Name、Forecast Period", "列の名前、見込みの期間"], ["Apr、Nov、Mar", "4月、11月、3月"], ["Closed Periods、Open Periods", "締めた月、これからの月"], ["Link to Measure", "ほかの数字を、そのまま使います"], ["Data Input、Formula", "人が入力します、式で計算します"], ["Source Measure、Default Value", "元にする数字、始めの値"], ["Static、Measure、None", "決まった1つの数字、マスごとに違う数字、なし"], ["Next、Update", "次へ、直した内容を反映します"],
            ["Show Columns、Insert Column", "出す列を選びます、列を足します"], ["Title、Insert as", "列の名前、列の置き方"], ["New Measure、Input Rule、Planning 1", "名前の欄に、始めから入っている文字。消してから入れます"], ["Visual Measure、Visual Column", "月ごとに足す列、右端に1つだけ足す列"], ["Minmax rule、Rule Name", "入れられる数字の範囲を決めるルール、ルールの名前"], ["Apply to Measures、Selected Measures", "ルールを当てる列、選んだ列だけ"], ["Choose Measures、Select Measure", "列を選ぶ欄"], ["Minimum Value、Maximum Value", "いちばん小さい数字、いちばん大きい数字"],
            ["Text、List、Single Select", "文字を入れる列、一覧から選ぶ列、1つだけ選ぶ形"], ["Options、Customize", "選ぶ言葉、色を番号で決めます"], ["Allow entry on Totals/Subtotals", "合計や小計の行にも、入力できるようにします"], ["On Change Formula", "値が変わったときに動く式"], ["Manage measures", "作った列の一覧"], ["Approval", "承認する人を決める機能"], ["Report saved successfully", "保存できました"], ["Cannot update some values.", "入れられない数字があります"],
            ["Layout、Measures、In Rows", "表の形、数字の並べ方、縦（行）に並べます"], ["Quick format、Uniform", "数字の見せ方、全部を同じ形にします。ここの「None」は、kやMで省かない形です"], ["Aggregation Settings、Row Aggregation、Sum", "合計の出し方の設定、行の合計の出し方、足し算"], ["#REF!", "計算に使う数字がない、という印"], ["From Sheets、Add to field well", "同じPlanの中のほかのシート、値の欄に入れます"], ["Sum of 〜", "〜の合計"], ["Number、Insert a new empty series", "数字を入力する列、新しい列を足します"], ["Row aggregation type", "合計の行の出し方。「Sum」は足し算、「Formula」は同じ式で計算、「None」は合計を出しません"], ["Distribute parent value to children", "合計に入れた数字を、下の行に割り振ります"], ["in Thousands", "千の単位で出しています"], ["Changes will be lost!", "保存していない変更が消える、という知らせ"]] + ([["Scenario", "案を作る機能。このWorkshopでは使いません"]] if fac else []), "w5") if any(p["chapter"] in ("make-plan", "make-forecast", "make-budget") for p in steps) else "") +
        (h2("words-make-table", "変更の表を作るとき") + tb(["画面の表示", "意味"], [
            ["New Query", "データベースに、命令の文を入れる画面を開きます"], ["New item、Create", "新しいものを選びます、作ります"], ["Create new sheet", "新しいシートを作ります"], ["Create a New App", "データベースの表につなぎ始めるボタン"], ["Select a Connection、Create Connection", "使う接続を選びます、接続を新しく作ります"], ["Database Name、Table Name", "データベースの名前、表の名前"], ["Connect", "つなぎます"], ["Existing Table", "もうある表を使います"], ["New Sheet Name", "シートの名前"], ["Display Name", "画面に出す名前"], ["Next、Finish、Done", "次へ、設定を終えます、完了"], ["Created successfully", "作成できました"],
            ["Manage Columns、Edit Config", "列の見え方を決める画面、その設定を変えるボタン"], ["Minimum、Maximum", "入れられる、いちばん小さい数字と、大きい数字"], ["Decimal Points", "小数点より下の桁数"], ["Display", "見え方の設定。列の一覧では、画面に出すかどうかの印"], ["Suffix", "後ろに付ける文字"], ["Input Type、Single Select", "入力のしかた、一覧から1つを選ぶ形"], ["Option、Label", "表に入る値、画面に出る言葉"], ["Pending", "始めから入っている、見本の言葉"], ["Config updated successfully.", "設定を保存しました"], ["Back to Setup", "シートに戻ります"], ["Manage Access", "行を足せる人と、直せる列を決める画面"], ["Column Access、Allow Edits", "直せる列を決めるところ、直せるようにする印"], ["No one", "誰にも許可しません"]], "w5") if any(p["chapter"] == "make-table" for p in steps) else "") +
        h2("words-load", "ファイルの取り込み") + tb(["画面の表示", "意味"], ([["Unable to open、Only 20 items can be opened at one time", "開けません、一度に開けるアイテムは20個までです"]] if fac else []) + [
            ["Lakehouse", "ファイルと表を入れる場所（レイクハウス）"], ["SQL analytics endpoint", "レイクハウスの表を、検索の文で読むための入口。この手順では開きません"], ["Files", "ファイルを置く場所"], ["ledger、ledger_upload", "連結会計システムから取り出したファイルを置くフォルダー、登録用のファイルができるフォルダー"], ["Add Content to this Folder", "このフォルダーは空です、という意味の表示"], ["Upload、Upload files", "PCのファイルを置きます"], ["Run、Pipeline run", "取り込みを動かします、動かす前に月を確かめる画面"], ["Output、Pipeline status", "動いた結果、その状態"], ["In progress、Succeeded、Failed", "動いています、終わりました、失敗しました"]] + ([["Run all", "ノートブックを、上から順に全部動かします"], ["STATE、state", "戻したい状態を決める値"]] if fac else []), "w5") +
        (h2("words-make-load", "ファイルの取り込みを作るとき") + tb(["画面の表示", "意味"], [
            ["New subfolder", "フォルダーの中に、フォルダーを作ります"], ["New item、Create", "新しいものを選びます、作ります"], ["Notebook、Pipeline", "ノートブック、パイプライン"], ["Add data items、From OneLake catalog", "使うデータを足します、Fabricにあるデータの一覧から選びます"], ["Home、Edit", "上のメニュー。Homeに動かすボタン、Editにマスを足すボタンがあります"], ["Add code cell below", "下に、処理を書くマスを足します"], ["Toggle parameter cell、Parameters", "ほかから値を渡せるマスにします、渡す値"], ["Run all", "上のマスから順に、全部動かします"],
            ["Pipeline activity", "パイプラインの中で動かす部品"], ["General、Settings", "部品の名前などの設定、部品が動かすものの設定"], ["New、Name、Value", "行を足します、名前、値"], ["Default value", "始めに出しておく値"], ["Base parameters", "ノートブックに渡す値"], ["Add dynamic content", "決まった値の代わりに、式を入れます"], ["Saving completed", "保存できました"], ["Activity status", "部品が動いた結果"], ["Error details", "止まった理由"], ["Tables、dbo", "表を入れる場所、その中のまとまりの名前"], ["Schedule、Trigger", "決まった日と時刻に動かします、ファイルが置かれたら動かします"]], "w5") if any(p["chapter"] == "make-load" for p in steps) else "") +
        (h2("words-make-report", "レポートを作るとき") + tb(["画面の表示", "意味"], [
            ["File", "保存や、版の記録のメニュー"], ["Save to version history、Saved to version history", "今のモデルを、版として残します、残しました"], ["Version history、Restore", "残した版の一覧、その版に戻します"], ["Yes, restore、Version successfully restored", "戻すことを決めるボタン、前の版に戻りました"], ["Undo", "1つ前の状態に戻します"],
            ["Columns", "横に並べる項目の一覧"], ["Rename for this visual", "この表の中だけで使う名前を付けます"], ["Format visual", "選んだ表の、色や文字の設定"], ["Specific column、Series", "1つの行や列だけの設定、設定を付ける行や列"], ["Apply to header", "見出しにも、同じ設定を付けます"], ["Background color", "背景の色"], ["Save as...", "別の名前で、コピーを保存します"]], "w5") if any(p["chapter"] == "make-report" for p in steps) else "") +
        h2("words-onto", "Ontology") + tb(["画面の表示", "意味"], [["Ontology agent、Ontology Agent", "文章でたずねる画面"], ["fit view", "図の全体が入る大きさにします"], ["Say something", "質問を入れる欄"], ["Plan、Act", "読むだけの使い方、Ontologyの作りを変えられる使い方"], ["Reasoning", "答えの根拠。読んだ表と、検索の文が出ます"], ["…truncated", "長いので、途中を省いた、という意味"], ["Preview ontology", "Ontologyを直す案です。「Plan」のままなら、何も変わりません"], ["AI-generated content may be incorrect", "AIが作った答えなので、正しくないことがあります"]], "w5") +
        (h2("words-make-onto", "Ontologyを作るとき") + tb(["画面の表示", "意味"], [
            ["Ontology (preview)", "Ontologyを作るときに選ぶもの。正式提供前のプレビューです"], ["Add、Entity type", "足します、要素"], ["Entity types", "要素の一覧と、その数"], ["Additional configuration", "追加の設定。そのままで構いません"], ["Bind data、OneLake catalog", "データの表に結び付けます、Fabricにあるデータの一覧"], ["Schemas、Select", "表の置き場所の一覧、選んだ表に決めます"], ["Properties、Property name", "項目の一覧、項目の名前"], ["No properties matching", "合う項目がありません。新しい名前を付けるときに出ます。間違いではありません"],
            ["Define entity type key、Property list", "1件ずつを見分けるキーを決めます、キーにする項目の一覧"], ["Metadata、Edit", "説明と別の言い方が入る所、直します"], ["Description、Synonyms、Update", "説明、別の言い方、入れた内容に変えます"], ["Relationship type、Relationship types", "関係、関係の一覧と、その数"], ["Origin entity type、Target entity type", "元の要素、先の要素"], ["Open focus mode", "関係の設定を、大きく開きます"], ["Property", "つなぐ項目"], ["Successfully updated the relationship type", "関係を保存しました"],
            ["Rule、Rules", "答え方のルール、ルールの一覧"], ["Definition", "ルールの中身。普通の文で書きます"], ["Linked ontology elements", "ルールで使う要素"], ["Create、Save", "作ります、保存します"]], "w5") if any(p["chapter"] == "make-ontology" for p in steps) else ""), goal="画面に出る英語の、意味の一覧です。")

    page("terms", "help", "用語", h2("terms-work", "業務の言葉") + tb(["言葉", "意味"], [
            ["経営管理", "会社の数字の計画、集計、確認をする仕事。この手順書では、確認と承認をする役の名前です"], ["間接部門、直接部門", "間接部門は、管理と支援の部門。直接部門は、お客様を担当する部門です"], ["BU", "事業の単位（Business Unit）"], ["着地見込み", "年度の終わりに、いくらになるかの見込み"], ["見込み、最終見込み、Forecast", "どれも見込みのこと。最終見込みは、最後に出した見込み"], ["FY27、FY28", "2026年4月から2027年3月までの年度と、その次の年度（来年度）"], ["配賦率", "共通の費用を、事業やBUに分ける割合"], ["対応表", "子会社の科目を、共通の科目に置きかえる表"], ["連結会計、実績PL", "海外子会社の数字を登録する会計システム（その数字を指すこともあります）と、そこから取り出した、実績のPL"], ["KPI", "業績を見るための数字。この手順では、FTE"], ["FTE", "人数の数え方。働く時間で換算した人数"], ["1st、2nd、Final", "来年度の予算を見直す回。始めの案、2回目の見直し、確定した案"]], "w5") +
        h2("terms-fabric", "Fabricの言葉") + tb(["言葉", "意味"], [
            ["Fabric Planning", "数字を入れて、確認して、決めるための機能。このWorkshopでは、「計画シート」と「変更の表」です"], ["計画シート（Plan）", "数字を入力し、集計する画面。「Planning sheet」とも出ます"], ["変更の表（PowerTable）", "データベースの表を、画面で直すもの"], ["Power BIレポート", "数字を見るための画面。部門別のコスト、照合、PLを出します"], ["セマンティックモデル", "表のつながりと、計算式を決めたもの。計画シートとレポートの、数字の元です"], ["レイクハウス", "ファイルと表を、1か所にためる入れ物"], ["Data Factory", "データを取り込み、加工する機能。このWorkshopでは、「パイプライン」です"], ["パイプライン", "決まった処理を、順番に動かすもの"], ["ノートブック", "処理をPythonなどで書いて、動かすもの"], ["Ontology", "業務の言葉と、言葉どうしの関係、元になるデータの場所を、1か所で決めるもの。正式提供前のプレビューです"], ["ワークスペース", "Fabricで作ったものを入れる場所。使える人も、ここで決めます"]], "w5"), goal="手順に出てくる言葉の意味です。")
    return out


FIXED = ("home", "roles", "signin", "screens", "questions", "fit", "trouble", "words", "terms")
def addresses():
    """進行役が開く画面のアドレス。環境ごとに違うので、リポジトリには入れない。addresses.json があれば、読む"""
    p = os.path.join(HERE, "addresses.json"); return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


# 進行役が開く画面。アドレスは、addresses.json から、同じ名前のものを読む
SCREENS = [
    ("参加者に配る", [("計画シート", "見込みと来年度の計画を入力し、集計する", ["s2-open"]), ("変更の表", "差の理由、配賦率、対応表、KPIを直す。経営管理の担当者だけに配る", ["s4-open"])]),
    ("進行役が当日に使う", [("ファイルを置くフォルダー", "連結会計システムから取り出した想定のファイルを置く", ["s4-import"]), ("pl_sample_monthly", "取り込みと照合を動かす", ["s4-import"]), ("照合とPL", "差の一覧、PL、KPIを見せる", ["s4-recon", "s4-pl", "s4-result"]), ("pl_sample_upload", "登録用のファイルを作る", ["s4-upload"]), ("できたファイルのフォルダー", "登録用のファイルの中を見せる", ["s4-upload"]), ("sm_sample_subsidiary_copy", "モデルのコピー。計算式を足す", ["s4-form"]), ("事業別PLのコピー", "帳票の様式を変える", ["s4-form"]), ("部門別コストレポート", "部門の実績と、明細を見せる", ["s4-cost"]), ("ont_sample_mgmt", "文章でたずねる", ["s5-why", "s5-impact"])]),
    ("始めの状態に戻す", [("計画シートを元に戻す", "計画シートを、選んだ状態に戻す", ["reset-plan"]), ("nb_sample_setup", "セッション4を、始めか終わりの状態に戻す", ["reset-s4"])])]
ROLE_CLASS = {"担当者": "r-in", "経営管理": "r-mgmt", "進行役": "r-fac", "全員": "r-all", "作る人": "r-make"}
# サインインは、手順と同じ形。写真は shots/intro/ に入る
SIGNIN = {
    "id": "signin", "chapter": "intro", "order": 30, "title": "サインインして、計画シートを開く", "role": "全員", "questions": [], "edition": "both",
    "goal": "配られたアカウントで、「計画シート」を開きます。", "before": "入力カードと、配られた画面のアドレスが手元にある",
    "steps": [
        {"short": "新しい窓を開く", "do": "Microsoft EdgeかGoogle Chromeを開き、「Ctrl」＋「Shift」＋「N」キーを押します。", "shot": {"file": "intro/signin-01.jpg", "alt": "Microsoft EdgeのInPrivateウィンドウ", "crop": [200, 0, 1000, 180], "box": [[1073, 44, 87, 32]]}, "check": "右上に「InPrivate」と書いた窓が開きます。Chromeでは「シークレット」と出ます。", "note": "ふだんの会社のアカウントと、混ざらないようにするためです。"},
        {"short": "アドレスを開く", "do": "配られた画面のアドレスを、上の欄に貼り付けて、Enterキーを押します。", "shot": {"file": "intro/signin-01.jpg", "alt": "アドレスを入れる欄", "crop": [0, 0, 1000, 180], "box": [[76, 43, 920, 34]]}},
        {"short": "サインインする", "do": "入力カードに書いてあるアカウントを「電子メール」に入れて、「送信」を押します。続けて、画面の案内のとおりに、パスワードを入れます。", "shot": {"file": "intro/signin-02.jpg", "alt": "アカウントを入れて、送信を押すところ", "crop": [100, 140, 1000, 480], "box": [[137, 309, 376, 54], [140, 502, 72, 42]]}, "note": "会社のアカウントは使いません。"},
        {"short": "計画シートが開く", "do": "「計画シート」が開いたら、準備は終わりです。", "shot": {"file": "s2/open-01.jpg", "alt": "計画シートが開いたところ。左にExplorer、中央に数字の表", "crop": [0, 0, 1000, 560], "box": [[14, 90, 200, 440], [224, 90, 770, 440]]}, "note": "Bさんがセッション4で使う「変更の表」は、別の画面です。進行役の合図で開きます。"}],
    "result": "左に「Explorer」、中央に数字の表が出ています。"}
