# -*- coding: utf-8 -*-
"""本編の2：手順1から12。"""
import re

from facts import LAKE, N, RUN, S, T, P as PL, X, num, scene, table as rows_of, text, v
from parts import *

# ================================================================ 3 土台
slide("s1", C3, "道具とデータを用意する", AIM("PCで、データの検算と、貼り付ける文字の用意ができるようにします。"),
      COLS("12:9", BOX("", "すること", OL("このリポジトリを、PCに置く" + CODE("git clone 〈リポジトリのURL〉"), "Pythonの部品を入れる（Python 3.12を使う）" + CODE("pip install pandas numpy xxhash"), "データを検算する" + CODE("python data/generate/check_data.py")), P("取り込む表は `data/tables`、元のシステムから取り出した想定のファイルは `data/raw` にあります。ほかの場所は、[付録](#a-files)にあります。")),
           CHECK(P("最後の行に、次のように出ます。") + '<p class="big">%s <small>checks passed</small></p>' % T("53項目", "53"), TABLE(None, [["`data/tables` の表", v("%d個" % N.tables)], ["`data/raw` のファイル", v("%d個" % N.raw)], ["国内のコストの明細", v("{:,}行".format(N.lines))], ["全社の営業利益（前回の見込み）", num(scene["step"]["前回"]["total"])]], "", [68, 32], "lr")) +
           TRAP("`export_data.py` は、`raw` と `tables` を消してから作り直します。手で直した内容は残りません")), step=1, side=TIME(1), src="`data/README.md`")

slide("s2", C3, "環境の値を入れて、つながる先を確かめる", AIM("別の環境を直してしまわないように、作る前に、つながる先を見ます。"),
      COLS("12:9", BOX("", "すること", OL("ワークスペースに、2段のフォルダーを画面で作る。名前は `FOLDER_PATH` に書くものと同じにする", "[環境ごとに変わる値](#values)の表のとおりに、`fabapi.py`、`build_plan.py`、`plan_def.py` を書きかえる。その後、`plan_def.py` を動かす（コマンドは、表の下）", "ワークスペースの「管理者」が、「Workspace settings」→「Delegated Settings」→「Plan settings」で、「Store new Plan items in OneLake」をオンにする", "[動かし方](#howrun)のとおりにノートブックを用意し、次を実行する") + CMD("show")) +
           FIG("b02_01", "3の画面。右のスイッチを「On」にする", crop=(0, 80, 944, 410), width="58%", icon="workspace", look=[(730, 142, 820, 180)]),
           CHECK(UL("ワークスペースの名前と、容量の場所が、作りたい先と同じ", "フォルダーの中のアイテムが、今動かしているノートブックだけになっている")) +
           TRAP("3は、「メンバー」では変えられません。先に、テナントの管理者が、この設定を[ワークスペースに委任](#tenant)しておきます", "フォルダーがないと `LookupError` で止まります。スクリプトは、この2段のフォルダーを作りません", "値を書きかえたら、貼り付ける文字も作り直して、貼り直します", "同じワークスペースに前の環境が残っていると、同じ名前のものは作れない見込みです。`show` に「注意」と出ます", "ワークスペースとモデルの名前は、作った後に変えません。変えると、Planが開けなくなるか、接続が切れます", "容量が止まっていると、何も作れません")), step=2, src="`fabric/tools/fabapi.py`、" + R_D + " の5章")

_n = N.seed
slide("s3", C3, "レイクハウスとSQLデータベースを作る", AIM("表とファイルをためる場所と、人が直す表を置く場所を作ります。"),
      COLS("12:9", BOX("", "すること", CMD("base"), P("次のものができます。"), TABLE(["できるもの", "中身"], [
          ["フォルダー", "`01_参加者が見る画面` と `02_データと処理`"], ["`lh_sample_workshop`", "空のレイクハウス。表を `dbo`、`mart`、`onto` に分けて置く設定にする"],
          ["`sqldb_sample_workshop`", "`account_list`（共通の科目）%s行、`sub_allocation`（配賦率）%s行、`account_map`（対応表）%s行、`diff_reason`（差の理由）%s行、`kpi_adjust`（KPI）%s行、`org_map`（部門の対応表）%s行" % (v(_n["account_list"]), v(_n["sub_allocation"]), v(_n["account_map"]), v(0), v(_n["kpi_adjust"]), v(N.org_map))]], "", [37, 63])),
           CHECK(P("最後に、5つの表の行数が出ます。"), OUT("sql rows [(%d, %d, %d, 0, %d)]" % (_n["account_list"], _n["sub_allocation"], _n["account_map"], _n["kpi_adjust"]))) +
           TRAP("SQLデータベースは、使っていないと休みます。最初の接続に時間がかかるので、間をあけて%sまで試す作りです" % X("fabric/subsidiaries/build/deploy.py", "for wait in (0, 10, 20, 30, 40):", "5回"), "表と値は、ないときだけ作ります。2回目からは何も変わりません。始めの値に戻すのは、[手順15](#s15)のノートブックです"),
           ), P("表の列は、[付録](#a-sql)にあります。", "small"), step=3, side=TIME(3), src="`fabric/subsidiaries/build/deploy.py`、`fabric/subsidiaries/sql/`")


def folders():
    d = Draw(980, 330, "レイクハウスのFilesの中のフォルダー", glow=(.2, .3, .5)).tile(20, 18, 52, "lakehouse").text(88, 53, "lh_sample_workshop　→　Files", 24, weight=700)
    for y0, y, n, t, c in ((72, 122, "tables", V("取り込む表　%d個。手順9で、表にする" % N.tables), "mint"), (110, 204, "raw", V("元のシステムから取り出した想定のファイル　%d個" % N.raw), "mint"), (192, 286, "ledger/2026-12", "空のまま。12月のファイルを、ここに置く", "gold")): d.flow([(46, y0), (46, y), (82, y)], c, r=12).card(84, y - 32, 264, 64, "folder", n, c=c, size=23).text(368, y + 8, t, 22)
    return d.svg()


slide("s4", C3, "データを、レイクハウスに置く", AIM("表にする前のファイルを、決まった場所に置きます。"),
      COLS("12:9", BOX("", "すること", CMD("files"), folders()), CHECK(P("置いたファイルの数が出ます。"), '<p class="big">uploaded %s</p>' % v(N.tables + N.raw)) +
           BOX("", "12月の連結会計のファイルを、まだ置かない理由", P("4社の12月分は、`raw` に入っています。取り込みの場所に置くのは、手順11です。ファイルが届いてから照合が出るまでを、見せるためです。")) +
           TRAP("文字コードはUTF-8、区切りはカンマです。列名は英字、値は日本語にしてあります", "`data/tables` を直したら、この手順と手順9の `tables` を、もう一度動かします")), step=4, side=TIME(4), src="`fabric/subsidiaries/build/deploy.py`、`data/README.md` の3章")

# ================================================================ 4 計画シートとレポート
slide("s5", C4, "モデル1（コスト・見込み）を作る", AIM("計画シートと、部門別コストレポートの数字の元を作り、正解と合うかを確かめます。"),
      COLS("12:9", BOX("", "すること", CMD("cost_model"), P("作る、更新する、正解（`data/scene.json`）と比べる、までを続けて行います。全体で%sです（うち、更新は%s）。" % (RUN("約2分20秒"), PL("5〜11秒"))),
          TABLE(None, [["表", "%s個。日付、組織、科目、明細、計画など" % v(N.m1_tables)], ["表のつながり", "%s本" % v(N.m1_rel)], ["計算式（メジャー）", "%s個。表「数字」に集めてある" % v(N.m1_measures)], ["ロール", "2つ。「担当者」は自分の部門と拠点だけ、「経営管理」はすべて"]], "", [30, 70])) ,
           CHECK('<p class="big">%s <small>checks passed</small></p>' % PL("135項目", "135"), TABLE(None, [["コストの明細", v("{:,}行".format(N.lines))], ["間接部門の予算／前回の見込み", "%s／%s" % (num(-scene["step"]["予算"]["hq"]), num(-scene["step"]["前回"]["hq"]))], ["全社の予算／前回の見込み", "%s／%s" % (num(scene["step"]["予算"]["total"]), num(scene["step"]["前回"]["total"]))]], "", [62, 38], "lr")) +
           TRAP("データは、モデルの定義の中に入れます。資格情報は要りませんが、`data/tables` を直したら、この手順をやり直します", "利用者の表は、仮のアドレスです。このままでは、ロール「担当者」に何も見えません（[入れ方](#a-rights)）")), P("表の一覧は、[付録](#a-model1)にあります。", "small"), step=5, side=TIME(5), src=R_P + " の3章、8章、`fabric/planning/build_model.py`")

slide("s6", C4, "計画シート9枚を作る", COLS("9:12", AIM("入力、確認、全社の集計を行う画面を作ります。") + BOX("", "すること", CMD("plan_sheets"), P("モデル1をもとに%s枚を作ります。終わるまで%sほど、表示は変わりません。もうあるときは、入力を消して作り直します。" % (v(N.sheets), RUN("3分半")))) +
      CHECK(UL("左の一覧に、%s枚が並ぶ" % v(N.sheets), "「間接部門見込み」の年度見込みが%s" % PL("8,523.0"), "「全社の着地見込み」の全社の営業利益が%s" % PL("6,060.0"))) +
      TRAP("「Store new Plan items in OneLake」がオフだと、前のエンジンで作られます。変更の履歴（Cell History）が使えません", "画面で開いた人は、30日分の利用が数えられます（[費用](#capacity)）"),
      FIG("s2_01", "作った直後の「間接部門見込み」。4〜11月は実績で灰色、12〜3月が入力できる", look=[(896, 166, 1150, 904)]) + P("1枚ずつの設定は、付録にあります：[費用と予算](#a-sheets1)、[拠点の見込みと案](#a-sheets2)、[全社と子会社](#a-sheets3)、[年次予算](#a-budget)", "small")), step=6, side=TIME(6), src=R_P + " の2章、8章、`fabric/planning/build_plan.py`")


def links():
    d = Draw(1070, 660, "4枚の計画シートの数字が、全社の着地見込みに集まる", glow=(.75, .3, .5)); st = scene["step"]["前回"]
    for i, (n, k, x, turn, to) in enumerate((("月次見込み", "拠点の利益", st["site"], 562, 170), ("間接部門見込み", "間接部門の費用", st["hq"], 520, 198), ("直接部門見込み", "直接部門の費用", st["bu"], 520, 226), ("子会社見込み", "海外子会社の利益", st["sub"], 562, 254))):
        y = 20 + i * 100; d.flow([(432, y + 42), (turn, y + 42), (turn, to), (636, to)]).card(20, y, 412, 84, "plan", n, k, size=25, sub=21).text(414, y + 52, V("{:,.0f}".format(x).replace("-", "−")), 27, TEAL, 700, "end")
    d.box(644, 122, 408, 188, "#000", r=17, more=' fill-opacity=".28"').box(640, 116, 408, 188, "#fff", MINT, 17, 6).icon(656, 134, 62, "plan").text(732, 160, "全社の着地見込み", 26, INK, 700).text(732, 192, "全社の営業利益", 21, INK, dim=True).text(1026, 280, V("{:,.0f}".format(st["total"])), 54, TEAL, 700, "end")
    d.strip(16, 430, 1038, 214).text(36, 466, V("つながない%d枚（モデル1の数字を、そのまま使う）" % (N.sheets - N.linked - 1)), 23, weight=700)
    for i, (n, k) in enumerate((("関西支社の3つの案", "案を並べて比べる"), ("換算レート", "通貨、月、種類ごとの円"), ("統計予測", "33か月の実績から予測"), ("年次予算", "拠点が、来年度の計画を入れる"))): d.card(34 + (i % 2) * 508, 484 + (i // 2) * 78, 494, 68, "plan", n, k, "ash", size=22)
    return d.svg()


slide("s6-links", C4, "計画シートのつながり：%sの数字が、全社の1枚に集まる" % v("%d枚" % N.linked), COLS("13:9", links(),
      BOX("", "作るときの決まり", UL("つなぐシートは、つなぐ先の行（利益の区分、組織）を、すべて持つ", "列は「2026、2027 → 月」にする。年度にすると、1〜3月が前の年と読まれる", "入力の始めの値は、モデル1の「前回の見込み」を使う")) +
      TRAP("入力した値は、つないだシートに自動で伝わります。**月の締めは伝わりません。** 全社のシートにも「締め」の列を持たせ、2枚とも締めます", "開いたままの画面には、ほかの人の入力がすぐに出ません。画面の下の「Sync」を押すと、%sで新しくなります" % PL("4〜7秒"))), step=6, src=R_P + " の2.2、5章、`fabric/planning/build_plan.py`")

_all = {r[0]: r for r in re.findall(r'\| `"(\w+)"` \| (.+?) \| ([\d,.]+) \| ([\d,.]+) \|', text("fabric/planning/README.md"))}; assert set(_all) == {"s2", "s3", "dec", "site", "budget", "end"}, "計画シートの状態が、READMEと違います: %s" % list(_all)
_states = [_all[k] for k in ("s2", "s3", "dec", "site", "end")]; assert _all["budget"][2:4] == _all["site"][2:4]   # 年次予算は来年度の数字なので、今年度の合計は変わらない
_f = lambda s: float(s.replace(",", ""))


def ladder():
    d = Draw(1840, 246, "全社の営業利益が、5つの状態で変わる", glow=(.12, .2, .5)); why = ("間接部門の\n費用が増える", "12月の締めと\n子会社の見直し", "5拠点の\n見直し", "関西支社の\n採用を延ばす")
    for i, (k, n, hq, co) in enumerate(_states):
        x = 22 + i * 376.5
        if i: q = _f(co) - _f(_states[i - 1][3]); m = x - 43; d.flow([(x - 82, 94), (x - 4, 94)]).text(m, 68, V("{:+,.1f}".format(q).replace("-", "−").replace(".0", "")), 23, weight=700, at="middle").text(m, 198, why[i - 1], 21, MINT2, at="middle", lh=1.3)
        d.node(x, 18, 290, 148, "").text(x + 145, 52, ("始め", "間接部門の入力の後", "締めの後", "拠点の入力の後", "案2を反映した後")[i], 22, INK, at="middle", dim=True).text(x + 145, 106, V(co), 45, TEAL, 700, "middle").text(x + 145, 144, V("間接部門 %s　\"%s\"" % (hq, k)), 21, INK, at="middle", dim=True)
    return d.svg()


slide("s6-check", C4, "計画シートの、合うはずの数字", ladder(), COLS("12:9", FIG("s3_09", "「全社の着地見込み」。拠点の入力の後で、%s" % PL("5,952.0"), crop=(0, 90, 1790, 900), look=[(1214, 210, 1304, 241)]),
      CHECK(P("上の5つの状態は、手順14のノートブックで作れます。画面を開き、数字と比べます。"), P("当日と同じ操作で入力しても、始めの4つは、同じ数字になります。"), P("来年度の「年次予算」の数字は、[付録](#a-budget)にあります。"), title="確かめ方") +
      TRAP("子会社の見直しを省くと、全社は%sになります" % PL("5,982.7"), "「間接部門見込み」のシートは締めないので、合計は%sのままです。全社のシートでは%sになります" % (PL("8,564.0"), PL("8,568.0")))), step=6, src=R_P + " の2.1、3.1。月の締めの操作は2.4")

_act = sum(int(r["amount_jpy"]) for r in rows_of("fact_cost_lines") if r["posting_date"] >= "2026-04-01") / 1e6; _bud = sum(int(r["amount_jpy"]) for r in rows_of("fact_cost_budget") if r["month"] <= "2026-12") / 1e6
slide("s7", C4, "部門別コストレポートを作る", COLS("9:11", AIM("部門ごとの実績と予算を、Excelを配らずに見られるようにします。") + BOX("", "すること", CMD("cost_report"), P("モデル1を読む、2ページのレポートです。「部門別の実績と予算」と「明細」があります。")) +
      CHECK(TABLE(None, [["明細の行数", PL("17,269行")], ["明細の合計", PL("20,421,121,120円")], ["FY27の実績", num(_act, 1)], ["同じ期間の予算", num(_bud, 1)], ["差", v("{:+,.1f}（{:+.1f}%）".format(_act - _bud, (_act / _bud - 1) * 100))]], "", [48, 52], "lr"), P("部門を選ぶと、その部門だけの数字に変わります。")), FIG("s4_01_部門別", "「部門別の実績と予算」のページ。単位は百万円", icon="report", look=[(17, 165, 1053, 265)]) +
      TRAP("このレポートを送る処理は、`fabric/` のスクリプトではなく、`steps.py` の中にあります")), step=7, side=TIME(7), src=R_P + " の1章、`fabric/planning/build_report.py`")

# ================================================================ 5 照合とPL
slide("s8", C5, "モデル2（子会社）を作る", AIM("照合の一覧とPLの計算式を、1か所にまとめます。"),
      COLS("12:9", BOX("", "すること", CMD("model"), P("**Direct Lake** という形で作ります。表をモデルに写さず、元の場所から直接読む方式です。直した数字が、更新の操作をしなくても届きます。"),
          TABLE(["読む場所", "表の数", "使い道"], [["レイクハウスの `mart`", v(sum(t[:2] == ("lakehouse", "mart") for t in __import__("facts").model2.TABLES.values())), "照合、PL、部門別の費用"], ["レイクハウスの `onto`", v(sum(t[:2] == ("lakehouse", "onto") for t in __import__("facts").model2.TABLES.values())), "差の理由の答え、組織変更の影響"], ["SQLデータベースの `dbo`", v(N.m2_sql), "配賦率、対応表、差の理由、KPI"]], "", [38, 16, 46], "lrl")),
           CHECK(UL("`model` の後ろに、できたモデルのIDが出る", "その前に出る `in OneLake: kpi_adjust …s` は、SQLデータベースの表がOneLakeに写るのを待った時間", "数字は、表ができた後、手順9と11で確かめる"), TABLE(None, [["表", v("%d個" % N.m2_tables)], ["表のつながり", v("%d本" % N.m2_rel)], ["計算式", v("%d個" % N.m2_measures)]], "", [60, 40], "lr")) +
           TRAP("取り込みのノートブックより先に作ります。ノートブックが、このモデルのIDを使うためです", "事業ごとの利益は、画面に出ている小数第1位の数字どうしで引きます。会社の合計は、丸める前の金額で計算します。内訳の和と合計が、0.1ずれることがあります")), P("表の一覧は、[付録](#a-model2)にあります。", "small"), step=8, side=TIME(8), src="`fabric/subsidiaries/build/model_def.py`、" + R_D + " の2.3")


def layers():
    d = Draw(980, 272, "ファイルから、dbo、mart、ontoの表を作る", "gold", (.2, .3, .5))
    d.flow([(248, 70), (328, 70)], "gold").flow([(562, 70), (642, 70)], "gold").flow([(602, 70), (602, 200), (642, 200)], "sky")
    for x, y, w, t, s, c in ((18, 22, 228, "Files/tables", V("%d個のファイル" % N.tables), "ash"), (332, 22, 228, "dbo", V("%dの表。元の形" % N.dbo), "gold"), (646, 22, 314, "mart", V("画面で使う表　%d" % N.mart), "gold"), (646, 152, 314, "onto", V("Ontologyで使う表　%d" % N.onto), "sky")): d.node(x, y, w, 96, t, s, c, 25, 21.5)
    return d.svg()


slide("s9", C5, "ノートブックを作り、表を作る", AIM("取り込みの処理と、表を作る処理を置き、%sのファイルから表を作ります。" % v(N.tables)),
      COLS("12:9", BOX("", "すること", CMD("notebooks", "tables"), P("%sのノートブックを送り、`nb_sample_setup` を `tables` で動かします。全体で%sです。" % (v("3つ"), RUN("約2分20秒"))), layers(), P("`mart` のうち3つ（%s）は、取り込みのたびに作り直します。" % "、".join("`%s`" % t for t in __import__("facts").LOAD))),
           CHECK(P("次を実行し、「--」の行を除いて、すべての行が `OK` で始まることを見ます。「--」は、手順10で作るコピーのモデルです。"), CODE("check.tables(); check.start()"), UL("%sの表の行数が、正解と同じ" % v(N.dbo), "12月のファイルは届いていない。配賦率は変更前、対応表の空欄は%s" % v(sum(r["account_id_at_start"] == "" for r in rows_of("new_company_account_map"))))) +
           TRAP("ノートブックを画面で開いたまま送ると、画面の自動保存で、前の中身に戻ることがあります。先にタブを閉じます", "前の中身が出たら、「History」で、いちばん新しい「Saved from Public API」を選び、「Restore」を押します")), step=9, side=TIME(9), src=R_S + " の3章、5章、10章")

slide("s10", C5, "照合とPLのレポートを作る", AIM("照合の一覧と、事業別、BU別のPLを見る画面を作ります。"),
      COLS("9:12", BOX("", "すること", CMD("report", "copies"), P("%sページのレポートができます。予備の3ページは、Ontologyの答えと同じ道筋を、決まった一覧で見せるものです。" % v(N.r2_pages)), P("`copies` は、[計算式と様式の変え方](#a-copy)を見せるための、コピーです。")) +
           CHECK(UL("「照合」：届いたファイルが「0 / 4社」で、一覧が空", "「フィリピン社のPL」：3つの科目が「（未登録）」で、営業利益が空")) +
           TRAP("数字が古いときは、上の「Refresh visuals」を押します。「Reset to default」の右にある、グラフと矢印の絵のボタンです"),
           TABLE(["ページ", "見るもの"], [[t, w] for (_, t, _), w in zip(__import__("facts").report2.PAGES, ("見込みと連結会計の差が100万円以上の行だけを並べる", "マレーシア社、タイ社。配賦率を直した影響も並べる", "インドネシア社、ベトナム社", "現地の科目と、共通の科目の対応。5社のPL", "FTE（人数の数え方）をそろえる前と後の、1人あたり売上", "会社と科目を選ぶと、理由と記録した人が出る", "統合や分割で直すもの（予算、見込み、担当者、帳票）", "過去の実績を、前の組織と新しい組織の両方で集計する"))], "", [34, 66])), step=10, side=TIME(10), src=R_S + " の4章、`fabric/subsidiaries/build/report_def.py`")


def flow():
    d = Draw(1840, 146, "取り込みの5つの処理", "gold", (.12, .2, .5))
    for i, (t, s) in enumerate((("ファイルを読む", "列、会社、月、通貨を検査"), ("円に換算する", "期中平均レートを使う"), ("見込みと比べる", "小数第1位に丸めて差を出す"), ("理由の行を作る", "差が1.0以上の科目だけ"), ("モデルを更新する", "画面の数字が新しくなる"))):
        x = 20 + i * 370.5; d.node(x, 18, 318, 108, t, s, "gold", 25, 21.5)
        if i: d.flow([(x - 50, 72), (x - 4, 72)], "gold")
    return d.svg()


slide("s11", C5, "パイプラインで取り込み、照合する", AIM("連結会計システムから取り出した4社のファイルを置くと、見込みとの差が一覧に出るようにします。"), flow(),
      COLS("11:10", BOX("", "すること", CMD("pipeline", "trigger"), P("パイプライン2つと、ファイルが届くと動くルールができます。ルールは**止めた状態**で作ります。4社のファイルを置いて、1つ目を動かします。2つ目は、[登録用のファイル](#s12-kpi)で使います。"), CODE('measure.files("button")'), P("画面から動かすときは、`Files` → `ledger` → `2026-12` にファイルを置き、`pl_sample_monthly` の「Run」を押します。**右に出る「OK」も押さないと、始まりません。**")),
           CHECK(UL("8行が出るまで、%s" % S("約45秒、長いと2〜3分"), "パイプラインが終わるまで、%s" % S("約1分、長いと3分")), title="終わりの確認") + BOX("trap", "ルールを止めておく理由", P("ファイル1つにつき1回動きます。4つ置くと4回続けて動き、終わるまで%sかかります。" % S("3分半から4分")), P("動かすときは `run(\"trigger_on\")`、止めるときは `run(\"trigger_off\")` です。見る場所は、`Files/ledger/` の中だけです。")) + P("ファイルの検査の中身は、[付録](#a-load)にあります。　{try} ファイルを選ぶ画面からのアップロードと、かかる時間。", "small")), step=11, side=TIME(11, "", "始めの取り込み"), src=R_S + " の2.2、5章、`nb_sample_load`")

_pl = [r.split("|") for r in text("fabric/subsidiaries/README.md").split("| 子会社 | 事業・BU | 営業利益（変更前）")[1].split("\n")[2:6]]
S("「理由が未記入の行」が0のときは、2分ほど待って、もう一度「Refresh visuals」を押す")
slide("s11-check", C5, "照合とPLの、合うはずの数字", COLS("12:9", FIG("s4_07", "「照合」のページ。4社の%s行を比べ、差が100万円以上の%s行だけが出る" % (v(scene["recon_items"]), v(len(scene["recon"]))), crop=(74, 0, 1580, 700), icon="report", look=[(463, 110, 1193, 232)]) +
      TRAP("理由を書く行は、%s行です。営業利益の2行は、科目の差から生まれるので、書く行を作りません" % v(sum(r[1] != "営業利益" for r in scene["recon"])), "「理由が未記入の行」が0のときは、2分ほど待って、もう一度「Refresh visuals」を押します"),
      CHECK(TABLE(["会社", "事業・BUごとの営業利益", "合計"], [[v(r[1].strip()), v(r[3].strip().replace("／", " ／ ")), v(r[5].strip())] for r in _pl], "", [36, 44, 20], "llr"), P("配賦率を直す前の数字。並びは、画面の左から。丸めのため、内訳の和と合計が0.1ずれる会社があります。", "small"), title="PLの営業利益（12月）") +
      BOX("", "差の理由は4種類", UL(*["%s（%s）" % (v(k), "、".join(dict.fromkeys(r[0] for r in scene["recon"] if r[6] == k))) for k in dict.fromkeys(r[6] for r in scene["recon"])]), P("8行の数字と理由は、[付録](#a-recon)にあります。", "small"))), step=11, src=R_S + " の4章、`data/scene.json`")

# ================================================================ 6 変更の表
X("fabric/subsidiaries/build/plan_def.py", "connectionName")
slide("s12", C6, "変更の表が使う、データベースへの接続を作る", AIM("変更の表が、データベースを読み書きするための**接続**（誰の権限で使うかの設定）を作ります。同じワークスペースで作った接続があれば、**4つ目だけ**を行います。"),
      SAME("1:1:1:1", BOX("", "1　空のPlanを作る", P("作るフォルダーで「New item」を押し、「plan」と入れて「**Plan**」を選ぶ。名前は、英字、数字、「-」「_」だけにする（例 `plan_connection`）。"), FIG("make-plan/new-item.jpg", "「New item」で、右の「Plan」を選ぶ", crop=(736, 104, 1322, 262), look=[(1032, 107, 1318, 259)])),
           BOX("", "2　接続の画面を出す", P("開いたら「PowerTable」→「Create」→「Create a New App」と進み、「**Create Connection**」を押す。"), FIG("b12_01", "右の「Create a New App」", crop=(0, 91, 535, 310), look=[(275, 95, 524, 307)]), FIG("b12_02", "「Create Connection」", crop=(0, 131, 400, 203), look=[(230, 136, 380, 167)])),
           BOX("", "3　名前と認証を決める", P("一覧で「Create new connection」を選ぶ。名前は、`plan_def.py` の `connectionName` と同じにする。「**Organizational account**」であることを見て「Create」。元の画面は「Cancel」で閉じる。"), FIG("b12_03", "名前と認証を入れて、「Create」", crop=(0, 106, 420, 264), icon="sql_database", look=[(13, 156, 389, 259)])),
           BOX("", "4　接続のIDを写す", P("右上の歯車 →「Manage connections and gateways」→ この接続の「…」→「Settings」で、「**Connection ID**」を写す。見たら「Close」。"), FIG("b12_04", "「Connection ID」の場所。灰色は、値を隠した部分", crop=(0, 370, 470, 580), icon="sql_database", look=[(16, 439, 458, 509)]))),
      TRAP("前に作った接続は、データベースを作り直した後も、そのまま使えます。消さずに残します。始めから、別の接続が選ばれていることがあるので、必ず名前を見ます", "名前の後ろに、自分のアカウント名が自動で付きます。同じ名前の接続が残っていると、「(2)」も付きます。付いたままで、変更の表は動きます", "画面が狭いときは、右上の「Settings」を押し、開いた一覧の「Settings」をもう一度押します。Planを開き直すと「Reading」になるので、右上を「Editing」に変えます"), step=12, src=R_S + " の8章、`docs/build-guide/README.md` の4章")

slide("s12-make", C6, "変更の表を作る", AIM("差の理由、配賦率、対応表、KPIを、経営管理の担当者が画面で直せるようにします。直した内容は、SQLデータベースに保存されます。"),
      COLS("12:9", BOX("", "すること", OL("写した接続のIDをファイルに書いてから、作る" + CMD(nb='open("/tmp/sample/fabric/subsidiaries/build/connection_id.txt", "w").write("〈接続のID〉")\nrun("plan")', pc="python docs/build-guide/steps.py plan"), "接続を作るために、空のPlanを作ったときは、消す", "`変更の表` を開き、表が出ることを見る")) +
           FIG("s4_C01", "できた「変更の表」。左の一覧に、4つのシートが並ぶ", crop=(0, 0, 1302, 360), look=[(9, 185, 217, 319)]),
           CHECK(UL("左に「差の理由」「配賦率」「対応表」「KPIの調整」が並ぶ", "表が出るまで%s" % S("20〜30秒"), "「部門の対応表」は隠してある。右上を「Editing」にすると見える")) +
           TRAP("接続の名前を変えたら、`plan_def.py` の `connectionName` も変えて、`plan_def.py` を動かします", "接続は、変更の表がずっと使います。環境を作り直すときも、消しません")), P("シートごとの列は、[付録](#a-tables)にあります。", "small"), step=12, side=TIME(12), src=R_S + " の8章")

_seg = lambda k: " ／ ".join("%.0f" % (100 * s["rate"]) for s in scene["seg"][k])
slide("s12-use", C6, "変更の表を直すと、PLが変わることを確かめる", COLS("1:1", FIG("s4_C08", "配賦率を直したところ。直したマスは薄い緑になる。このあと「Save to Database」→「Proceed」", crop=(218, 85, 1250, 498), look=[(220, 89, 386, 130), (557, 165, 677, 232)]), FIG("s4_12", "「照合とPL」の事業別PL。合計は変わらず、事業ごとの利益だけが変わる", crop=(74, 505, 1580, 765), icon="report", look=[(998, 594, 1294, 673)]) + FIG("s4_C15", "変更の表の「Audit」。直した記録が残る（氏名は隠してある）", crop=(0, 145, 1290, 280), look=[(565, 181, 776, 278)])),
      COLS("15:10:12", CHECK(TABLE(["", "直す前", "直した後"], [["配賦率 %", v(_seg(0)), v(_seg(1))], ["営業利益", S("11.3／9.4／11.8", "11.3 ／ 9.4 ／ 11.8"), S("14.7／6.0／11.8", "14.7 ／ 6.0 ／ 11.8")], ["合計", S("32.5"), v("32.5")]], "s", [24, 38, 38]), P("「Proceed」から、PLに出るまで%s。" % S("24〜46秒")), title="終わりの確認（マレーシア社）"),
           BOX("", "直した記録が残る", P("「PowerTable」→「Audit」で、行、列、前の値、新しい値、日時、直した人が出ます。ノートブックで戻した分は、残りません。")),
           TRAP("保存は、シートごとに行います。保存しないで別のシートを開くと、入力が消えます", "画面は、前に読んだ値を覚えています。取り込みの後と、戻した後は、いちばん下の「Refresh」を押します")), P("{try} 経営管理のアカウントで開いて、直すこと。手順は、[付録](#a-rights)にあります。　直す値の一覧も、[付録](#a-answers)にあります。", "small"), step=12, src=R_S + " の2.4、4章、5章、8章")

_kpi = rows_of("kpi_adjust"); _per = {r["org_name"]: S(x) for r, x in zip(_kpi, ("1.92 → 2.00", "1.40 → 1.40", "0.74 → 0.93", "0.68 → 0.68"))}; _changed = [r for r in _kpi if r["reported_value"] != r["adjusted_value_answer"]]; _why = {r[0]: r[5] for r in scene["kpi"]}
slide("s12-kpi", C6, "KPIを直し、連結会計システムに登録するファイルを作る", COLS("11:10", AIM("会社ごとに違うFTE（人数の数え方）をそろえ、直した行だけをファイルにします。") +
      BOX("", "すること", OL("「変更の表」の「KPIの調整」で、%s社の値と理由を、次のとおりに直し、保存する" % v(len(_changed)) + TABLE(["会社", "調整後の値", "調整の理由"], [[v(r["org_name"]), v(r["adjusted_value_answer"]), v(_why[r["org_name"]])] for r in _changed], "s", [24, 19, 57], "nr"), "1分ほど待ち、「照合とPL」の「KPI」を開く", "`pl_sample_upload` を開き、「Run」→ `month` が `2026-12` であることを見る →「OK」を押す", "`Files` → `ledger_upload` → `2026-12` の `adjust_2026-12.csv` を開く")) +
      CHECK(TABLE(["会社", "報告の値", "調整後の値", "1人あたり売上"], [[v(r["org_name"]), v(r["reported_value"]), ("**%s**" if r in _changed else "%s") % v(r["adjusted_value_answer"]), _per[r["org_name"]]] for r in _changed], "s", [30, 20, 22, 28], "lrrr"), P("ほかの%s社の値は、変わりません。ファイルには、直した%s行だけが入ります。できるまで、%sです。" % (v(len(_kpi) - len(_changed)), v(len(_changed)), S("約45秒、長いと70秒")))),
      FIG("s4_16", "「KPI」のページ。調整の前と後の、FTEと1人あたり売上", crop=(40, 0, 1580, 470), icon="report", look=[(51, 244, 1572, 314), (51, 360, 1572, 430)]) + FIG("s4_17", "できたファイル。報告の値、調整後の値、差、理由が並ぶ", crop=(330, 114, 1302, 230), mask=[(330, 114, 424, 140)], icon="lakehouse", look=[(349, 176, 1076, 217)]) +
      TRAP("連結会計システムへのアップロードは、人が行います。列は**仮の形**です。形がわかったら、`nb_sample_upload` の `COLUMNS` を直します", "「調整の理由」が空のままでも、ファイルはできます")), step=12, src=R_S + " の2.4、2.5、4章、5章")
