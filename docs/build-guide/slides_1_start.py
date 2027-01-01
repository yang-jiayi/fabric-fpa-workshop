# -*- coding: utf-8 -*-
"""本編の1：はじめに、全体像、準備。1つの slide(...) が1枚。数字は v()、num()、S() などを通して書く（facts.py）。"""
import math

from facts import N, D, RUN, TOTAL, X, v
from parts import *


# ================================================================ はじめに
_orbit = (("plan", "Plan"), ("semantic_model", "セマンティックモデル"), ("report", "Power BIレポート"), ("lakehouse", "レイクハウス"), ("pipeline", "パイプライン"), ("notebook", "ノートブック"), ("sql_database", "SQLデータベース"), ("ontology", "Ontology"))
slide("cover", C0, "表紙", CLOTH(GLOW("mint", 78, 46, 36, 92)), CLOTH(RIBBON("mint")),
      '<div class="logos"><svg class="ms" role="img" aria-label="Microsoft"><use href="#ic-microsoft"/></svg><i></i><span class="fb">%sMicrosoft Fabric</span></div>' % IC("fabric"),
      "<h1><span>Fabric Planning Workshop</span>環境の構築手順</h1>", '<p class="sub">計画シート、照合とPL、変更の表、Ontologyを、始めから作るための手順書</p>', '<p class="author">%s</p>' % AUTHOR, '<div class="pills"><span>経営管理の仕事を題材にしたWorkshop</span><span>2026年12月時点の画面と仕様</span></div>',
      '<div class="hub"><i class="r2"></i><i class="r1"></i><i class="r3"></i><i class="glow"></i><i class="core">%s</i><b class="moons">%s</b>%s</div>' % (
          IC("fabric"), "".join('<i style="left:%.0fpx;top:%.0fpx;background:%s"></i>' % (186 * math.cos(t), 186 * math.sin(t), c) for t, c in ((0, GOLD), (2.1, MINT2), (4.2, SKY))),
          "".join('<div class="moon" style="left:%.0fpx;top:%.0fpx">%s<span>%s</span></div>' % (282 * math.cos(math.radians(45 * i - 67.5)), 282 * math.sin(math.radians(45 * i - 67.5)), IC(ic), t) for i, (ic, t) in enumerate(_orbit))), cls="cover")

slide("howto", C0, "この資料の使い方",
      LEAD("Workshopの環境を作る、技術者のための手順書です。空のフォルダーから始めて、15の手順で最後まで作る順番に並べました。"),
      COLS("10:9:10",
           BOX("", "読み進め方", UL("始めから作る人は、手順1から15までを順に進めます。目次は M キーで開き、「手順だけ」に絞れます", "細かい一覧は、付録にあります。知らない言葉は「[言葉の説明](#a-words)」、止まったときは「[つまずいたとき](#a-trouble)」を見ます", "IDやURLは載せていません。`〈ワークスペースのID〉` のように書いた所は、[自分の環境の値](#values)に置きかえます", "会社、人、金額は、すべて架空の「サンプル社」のものです。金額の単位は、断りがなければ百万円です")),
           BOX("", "画面の動かし方", TABLE(None, [["→、PageDown、Space", "次の画面"], ["←、PageUp", "前の画面"], ["M", "目次"], ["Home、End", "始め、本編の終わり"], ["写真を押す", "拡大。Escで閉じる"], ["「コピー」", "コマンドを写す"], ["Ctrl + P", "1画面ずつ印刷する"]], "", [56, 44])),
           BOX("", "印の意味", P("{try}　使う人が、開く前に、自分の環境で試すこと。[最後の画面](#before-open)にまとめました"), P("{made}　この環境にあるもの"), P("{todo}　この環境にはなく、使う人が、必要なときに作るもの"))),
      BOX("", "よく出る言葉", COLS("9:12", TABLE(None, [["**経営管理**", "計画、集計、確認をする仕事"], ["**間接部門**", "管理と支援の部門"], ["**直接部門**", "お客様を担当する部門"]], "", [22, 78]), TABLE(None, [["**連結会計**", "海外子会社の数字を登録する会計システム"], ["**着地見込み**", "年度の終わりに、いくらになるかの見込み"], ["**配賦率**", "共通の費用を、事業やBU（事業の単位）に分ける割合"]], "", [20, 80]))),
      BOX("trap", "本番で使う前に", P("練習用のワークスペースで、手順1から15まで作り、[合うはずの数字](#s15)と比べてください。画面の写真は、説明用に加工してあります。")))


# ================================================================ 1 全体像
def arch():
    d = Draw(1840, 830, "全体の構成。サンプルデータと連結会計のファイルが、レイクハウス、SQLデータベース、2つのモデル、Ontologyを通って、計画シート、レポート、変更の表、質問につながる")
    A, B, C, D = (24, 254), (382, 380), (984, 366), (1450, 366); h = 72; r1, r2, r3, r4, r5, r6, ym, xm = 94, 198, 320, 432, 544, 666, 146, 1400
    for (x, w), t in zip((A, B, C, D), ("元のデータ", "ためる・処理する", "数字と言葉の意味を決める", "見る・入力する・質問する")): d.strip(x, 14, w, 42, .14).text(x + w / 2, 43, t, 22, weight=700, at="middle")
    d.region(10, 68, 1820, 216, "mint").region(10, 294, 1820, 336, "gold").region(10, 640, 1820, 112, "sky")
    d.pill(24, 80, "計画を集める").pill(24, 306, "照合して、直す", c="gold").pill(24, 652, "理由と影響をたずねる", c="sky")   # 色の意味。READMEの図と同じ言葉
    d.flow([(278, 182), (982, 182)]).flow([(1350, 182), (xm, 182), (xm, 130), (1448, 130)]).flow([(1350, 182), (xm, 182), (xm, 234), (1448, 234)])
    d.flow([(250, 218), (250, 342), (380, 342)], "gold").flow([(278, 468), (322, 468), (322, 364), (380, 364)], "gold").flow([(572, 394), (572, 430)], "gold", True).flow([(572, 504), (572, 542)], "gold").flow([(762, 344), (982, 344)], "gold").flow([(1350, 356), (1448, 356)], "gold")
    d.flow([(762, 558), (950, 558), (950, 376), (982, 376)], "lime").flow([(762, 580), (xm, 580), (xm, 468), (1448, 468)], "lime").flow([(764, 602), (1448, 602)], "lime", True)
    d.flow([(382, 384), (356, 384), (356, 702), (982, 702)], "sky").flow([(1350, 702), (1448, 702)], "sky")
    d.tag(630, 182, "データを、定義の中に入れる").tag(250, 289, "置く").tag(846, 344, "直接読む\n（Direct Lake）").tag(552, 523, "差の理由の行", at="end").tag(1176, 602, "画面で直す").tag(670, 702, V("ontoの%dの表" % N.onto))
    d.card(A[0], ym, A[1], h, None, "サンプルデータ", V("%dの表、元のファイル%dつ" % (N.tables, N.raw))).card(A[0], r4, A[1], h, None, "連結会計のファイル", "12月分、4社", "gold")
    d.card(B[0], r3, B[1], h, "lakehouse", "lh_sample_workshop", "レイクハウス", "gold", "手順3").card(B[0], r4, B[1], h, "pipeline", "pl_sample_monthly", "取り込みのパイプライン", "gold", "手順11").card(B[0], r5, B[1], h, "sql_database", "sqldb_sample_workshop", "SQLデータベース", "lime", "手順3")
    d.card(C[0], ym, C[1], h, "semantic_model", "sm_sample_cost_plan", "モデル1　コスト・見込み", "mint", "手順5").card(C[0], r3, C[1], h, "semantic_model", "sm_sample_subsidiary", "モデル2　子会社", "gold", "手順8").card(C[0], r6, C[1], h, "ontology", "ont_sample_mgmt", "Ontology（プレビュー）", "sky", "手順13")
    for y, i, n, k, s, c in ((r1, "plan", "計画シート", "9枚。入力と承認", "手順6", "mint"), (r2, "report", "部門別コストレポート", "実績と予算", "手順7", "mint"), (r3, "report", "照合とPL", "照合の一覧、PL、KPI", "手順10", "gold"), (r4, "pipeline", "登録用のファイル", "pl_sample_upload が作る", "手順11", "lime"), (r5, "plan", "変更の表", "PowerTable", "手順12", "lime"), (r6, "chat", "質問と答え", "Ontologyのエージェント", None, "sky")): d.card(D[0], y, D[1], h, i, n, k, c, s)
    d.strip(10, 764, 1820, 54, .12).text(30, 798, "ほかに使うもの", 21, MINT2, 700); x = 200
    for i, t in (("notebook", "nb_sample_setup（表を作る、始めに戻す）"), ("notebook", "計画シートを元に戻す"), ("real_time_intelligence", "act_sample_files（届くと動くルール。止めてある）"), ("report", "PLのコピー2つ")): d.icon(x, 773, 36, i).text(x + 44, 798, t, 21); x += 44 + width(t, 21) + 30
    assert x < 1850, x
    return d.svg()


slide("arch", C1, "全体の構成：1つのデータを、入力、照合、質問に使う", arch(), src="`fabric/README.md` の2章、" + R_S + " の3章")

_fit = "28の工程を、何で作るか。Fabric Planningで作るのは11（部門別コスト3、子会社の月次報告3、子会社のPL作成0、予算と見込みの管理5）、Data Factory、Power BIなどで作るのは16、人が決めるのは1"; X("README.md", _fit)
slide("suit", C1, "Fabric Planningの向き・不向き：向いているのは、4つの業務の一部だけ",
      LEAD((X("README.md", "4つの業務を、すべてFabric Planningで作ることは、お勧めしません。向いているのは、人が数字を入れて、確認して、決めるところです。数字を取り込む、加工する、見るだけのところは、Data FactoryとPower BIで作ります。組み合わせれば、4つの業務は、どれも改善を見込めます。") +
            D("28の工程のうち、Fabric Planningで作るのは11、Data Factory、Power BIなどで作るのは16、人が決めるのは1です。")).replace("人が数字を入れて、確認して、決めるところ", "**人が数字を入れて、確認して、決めるところ**")),
      COLS("1400:412", ART("fit", _fit),
           BOX("", "Fabric Planningで作るもの", UL("計画シート（[手順6](#s6)）", "変更の表（[手順12](#s12)）"), tone="mint") +
           BOX("", "Data Factory、Power BIなどで<span class=\"nb\">作るもの</span>", UL("パイプライン（[手順11](#s11)）", "部門別コストレポート（[手順7](#s7)）", "照合とPL（[手順10](#s10)）", "Ontology（[手順13](#s13)）"), tone="gold") +
           BOX("", "", P("すべてをFabric Planningで作らない理由と、出典は、[付録](#a-suit)にあります。"))), src=R_D + " の1.8、`README.md`")

_items = [("lakehouse", "lh_sample_workshop", "レイクハウス。ファイルと表を、1か所にためる入れ物", "%sの表、画面とOntologyで使う表、届いたファイルを置く" % v(N.tables), 3),
          ("sql_database", "sqldb_sample_workshop", "SQLデータベース", "人が直す表（差の理由、配賦率、対応表、KPI、部門の対応表）を置く", 3),
          ("semantic_model", "sm_sample_cost_plan", "セマンティックモデル。表のつながりと、計算式を決めたもの", "モデル1。計画シートと、部門別コストレポートの数字の元", 5),
          ("plan", "計画シート", "Plan。計画を入力し、集計する画面", "%s枚。間接部門、拠点、子会社の見込みから、全社の着地を出す" % v(N.sheets), 6),
          ("report", "部門別コストレポート", "Power BIレポート", "部門ごとの実績と予算を比べる", 7),
          ("semantic_model", "sm_sample_subsidiary", "セマンティックモデル", "モデル2。照合とPLの数字の元", 8),
          ("notebook", "nb_sample_load", "ノートブック。処理をPythonで書いて動かすもの", "届いたファイルを読み、円に直し、見込みと比べる", 9),
          ("notebook", "nb_sample_upload", "ノートブック", "直したKPIの行だけを、連結会計システムに登録するファイルにする", 9),
          ("notebook", "nb_sample_setup", "ノートブック", "表を作る。始めの状態に戻す", 9),
          ("report", "照合とPL", "Power BIレポート", "照合の一覧、事業別PL、BU別PL、KPIなど、%sページ" % v(N.r2_pages), 10),
          ("semantic_model", "sm_sample_subsidiary_copy", "セマンティックモデル", "モデル2のコピー。計算式の変え方を見せる", 10),
          ("report", "事業別PLのコピー", "Power BIレポート", "帳票の様式の変え方を見せる", 10),
          ("pipeline", "pl_sample_monthly", "パイプライン。処理を決まった形で動かすもの", "`nb_sample_load` を動かす。同時に2つは動かない", 11),
          ("pipeline", "pl_sample_upload", "パイプライン", "`nb_sample_upload` を動かす", 11),
          ("real_time_intelligence", "act_sample_files", "Activator。合図が来ると動くルール", "ファイルが届いたら、パイプラインを動かす。**止めてある**", 11),
          ("plan", "変更の表", "Plan（PowerTable）。データベースの表を、画面で直すもの", "差の理由、配賦率、対応表、KPIを、経営管理の担当者が直す", 12),
          ("ontology", "ont_sample_mgmt", "Ontology（プレビュー）。業務の言葉と関係を決めたもの", "見込みや差の理由についての質問に、根拠つきで答える", 13),
          ("notebook", "計画シートを元に戻す", "ノートブック", "計画シートを、6つの状態のどれかに戻す", 14)]
slide("items", C1, "作るものは%s個" % v(len(_items)), TABLE(["名前", "種類", "役割", "手順"], [[IC(i) + "`%s`" % n, k, r, '<a href="#s%d">%d</a>' % (s, s)] for i, n, k, r, s in _items], "s", [22, 33, 39.5, 5.5], "nllc"),
      P("ほかに、Ontologyを作ると `ont_sample_mgmt_eh_…` と `ont_sample_mgmt_graph_…` が自動でできます。エージェントが使うので、消しません。", "small"), src="`fabric/README.md` の2章")


def order():
    d = Draw(1840, 530, "作る順番。土台の手順1から4の後、計画シートの手順5から7と、照合の手順8から11に分かれ、変更の表、Ontology、戻す手順に続く", glow=(.1, .3, .5))
    d.flow([(362, 130), (474, 130)]).flow([(362, 246), (1094, 246)], "lime").flow([(362, 350), (474, 350)], "gold").flow([(880, 460), (1094, 460)], "sky").flow([(880, 60), (1682, 60), (1682, 126)]).flow([(1482, 246), (1544, 246)], "gold").flow([(1482, 460), (1682, 460), (1682, 334)], "gold")
    d.tag(720, 246, "SQLデータベースの表を使う").tag(1281, 60, "計画シートを使う").tag(979, 460, "手順9の表\n（onto）を使う")
    def group(x, y, w, h, icon, t, c, items):
        d.panel(x, y, w, h, c).tile(x + 15, y + 14, 46, icon).text(x + 73, y + 46, t, 25, weight=700)
        for i, (n, s) in enumerate(items): yy = y + 87 + i * 40; (d.num(x + 34, yy, n, c) if n else d).text(x + 62, yy + 8, s, 22)
    group(22, 96, 340, 304, "lakehouse", "土台", "mint", [("1", "道具とデータの用意"), ("2", "環境の値"), ("3", "レイクハウスと"), ("", "SQLデータベース"), ("4", "データを置く")])
    group(476, 16, 402, 196, "plan", "計画シートとレポート", "mint", [("5", "モデル1（コスト・見込み）"), ("6", "計画シート9枚"), ("7", "部門別コストレポート")])
    group(476, 280, 402, 236, "pipeline", "照合とPL", "gold", [("8", "モデル2（子会社）"), ("9", "ノートブックと、表"), ("10", "照合とPLのレポート"), ("11", "パイプラインで取り込み、照合")])
    group(1096, 188, 384, 118, "sql_database", "変更の表", "lime", [("12", "接続を作り、画面を作る")]); group(1096, 398, 384, 118, "ontology", "Ontology", "sky", [("13", "言葉と関係を決めて、作る")]); group(1546, 128, 276, 204, "notebook", "始めの状態に戻す", "gold", [("14", "戻す仕組み"), ("15", "戻して、全体を"), ("", "確かめる")])
    return d.svg()


slide("order", C1, "作る順番と、依存関係", order(),
      COLS("1:1", BOX("trap", "順番を変えられないところ", UL("**モデル2（手順8）は、ノートブック（手順9）より先。** 取り込みのノートブックが、モデル2のIDを中に持つためです。先に作ろうとすると止まります", "**表（手順9）は、Ontology（手順13）より先。** Ontologyは、`onto` の表に結び付けます", "**パイプライン（手順11）は、ノートブック（手順9）より先に作れません**")),
           BOX("", "分けて進められるところ", UL("手順5〜7と、手順8〜13は、互いに使うものがありません。2人で分けられます", "同じ名前のものがあれば、作らずに直します。途中で止まっても、同じ手順をもう一度動かせます"))), src="`fabric/subsidiaries/build/deploy.py`、`fabric/tools/fabapi.py`")

# ================================================================ 2 準備
slide("capacity", C2, "容量は、F32かF64を使う", LEAD("容量は、Fabricを動かす計算の力です。大きさをCU（Capacity Unit）で表し、F32なら32 CUを使えます。"),
      COLS("11:9", TABLE(["", "F32", "F64"], [["Workshopの利用者の分が占める割合", D("| 14% | 7% |", "14%"), v("7%")], ["レポートを見るだけの人のPower BI Pro", D("| レポートを見るだけの人のPower BI Pro | 必要 | 不要 |", "必要"), v("不要")], ["1日動かした料金（米国西部2、従量）", D("約2.2万円"), D("約4.4万円")], ["1日動かした料金（東日本、従量）", D("約2.6万円"), D("約5.1万円")], ["1か月動かした料金（米国西部2、従量）", D("約67万円"), D("約134万円")], ["1か月動かした料金（東日本、従量）", D("約78万円"), D("約156万円")]], "", [58, 21, 21], "lrr") +
           P("料金は、2026年12月24日の公開単価（1 CU時間あたり、米国西部2が%s、東日本が%s）で計算しました。画面や手順は、F32でもF64でも変わりません。" % (D("28.64円"), D("33.41円")), "small") + P("この手順書の時間の目安は、F32（米国西部2）でのものです。日本の容量で使うときは、[管理者の設定](#tenant)が1つ増えます。", "small"),
           BOX("", "Planを使う人の分（30日ごと）", TABLE(None, [["計画シートを設計する人　1名", D("847 + 10 × 168", "847 CU時間")], ["入力、承認する人　10名", v("10 × 168 CU時間")], [SUM, "合計", D("2,527 CU時間")]], "", [62, 38], "lr"), P("シートをつなぐ処理は、これとは別に、1回につき%sかかります。" % D("2 CU時間"))) +
           TRAP("Planを画面で開くか作ると、その人の30日の利用が始まります。途中で終わらせられません。スクリプトで作るだけなら、始まりません", "容量を止めると、残りの日数の分が、その時点で計上されます", "設計できる人（Planner）は、入力だけの人の約5倍の費用です。作る人だけにします", title="費用で気をつけること")), src=R_D + " の1.6、5.3")

slide("tenant", C2, "管理者にお願いする設定", LEAD("Fabricの管理ポータルにある設定です。反映まで、1時間ほどかかることがあります。PlannerとStakeholderの設定は、容量ごとに上書きできるので、使う容量の側も見ます。"),
      TABLE(["設定の名前（画面の表示どおり）", "使うもの", "気をつけること"], [
          ["`%s`" % n, u, c] for n, u, c in (
              ("Users can create Fabric items", "すべて", "作る人に許可する"),
              ("Users can upgrade to a Planner session", "計画シートの設計", "作る人だけを入れる。入力する人を入れると、1人の費用が約5倍になる"),
              ("Users can upgrade to a Stakeholder session", "計画シートと変更の表への入力、承認", "入力、承認する人を入れる。入っていないと、見ることしかできない"),
              ("Allow XMLA endpoints and Analyze in Excel with on-premises semantic models", "計画シートと変更の表", "「Integration settings」にある"),
              ("Embed content in apps", "計画シートと変更の表", "「Developer settings」にある"),
              ("XMLA Endpoint", "計画シートと変更の表", "**容量の設定。** 「Read Only」か「Read Write」にする"),
              ("Store new Plan items in OneLake", "計画シートと変更の表（新しいエンジン、プレビュー）", "オンにして、**ワークスペースに委任する**（直接か、容量かドメインを通して）。その後、ワークスペースの「管理者」も、[手順2](#s2)でオンにする"),
              ("Users can create ontology (preview) items", "Ontology", "作る人に許可する"),
              ("Users can use Copilot and other features powered by Azure OpenAI", "Ontologyのエージェント", "質問する人に許可する"),
              ("Data sent to Azure OpenAI can be processed outside your capacity's geographic region, compliance boundary, or national cloud instance", "Ontologyのエージェント", "**日本の容量で使うときに要る。** 米国の容量では要らない見込み"))], "s", [44, 23, 33]),
      P("設定の名前と条件は、2026年12月の公式の説明にもとづきます。作る前に、[公式の前提条件](https://learn.microsoft.com/en-us/fabric/iq/plan/overview-prerequisites)を見てください。ほかの公式の説明は、[付録](#a-links)にあります。"), src=R_D + " の5.4")


def two_ws():
    d = Draw(1840, 468, "データ用と参加者用の、2つのワークスペース", glow=(.62, .4, .5))
    for x, w, t, s, c in ((16, 1042, "データ用のワークスペース", "参加者は入れない。始めに、すべてここに作る", "gold"), (1226, 598, "参加者用のワークスペース", "参加者は「閲覧者」。同じ容量に割り当てる", "mint")): d.panel(x, 16, w, 436, c).tile(x + 16, 30, 56, "workspace").text(x + 88, 54, t, 26, weight=700).text(x + 88, 82, s, 21)
    left = (("lakehouse", "lh_sample_workshop", "全部門の数字がある", "gold"), ("sql_database", "sqldb_sample_workshop", "人が直す表", "lime"), ("pipeline", "pl_sample_monthly", "取り込みと、準備の処理", "gold"), ("semantic_model", "sm_sample_subsidiary", "モデル2", "gold"), ("report", "照合とPL", "進行役が見せる", "gold"), ("plan", "変更の表", "経営管理にだけ共有する", "lime"), ("ontology", "ont_sample_mgmt", "質問は進行役だけ", "sky"))
    for i, (ic, n, k, c) in enumerate(left): d.card(34 + (i % 2) * 338, 102 + (i // 2) * 86, 326, 74, ic, n, k, c, size=21)
    both = (("semantic_model", "sm_sample_cost_plan", "モデル1"), ("plan", "計画シート", "9枚"), ("report", "部門別コストレポート", "自部門だけが見える"), ("notebook", "計画シートを元に戻す", "そのワークスペースの分だけを戻す"))
    for i, (ic, n, k) in enumerate(both): y = 102 + i * 86; d.card(714, y, 326, 74, ic, n, k if i < 3 else "始めの状態に戻す", size=22).card(1250, y, 550, 74, ic, n, k, size=24).flow([(1040, y + 37), (1248, y + 37)])
    d.tag(1144, 268, "同じスクリプトで\nもう一度作る", 21)
    return d.svg()


slide("workspaces", C2, "ワークスペースは2つに分け、数字の元は参加者から離す", two_ws(),
      COLS("1:1", BOX("", "分ける理由", UL("ワークスペースの閲覧者は、同じワークスペースのSQLデータベースとレイクハウスのデータを、すべて読めます。計画シートで部門を絞っても、元の数字が見えてしまいます", "フォルダーには、個別の権限を付けられません。ワークスペースの権限が、そのまま引き継がれます")),
           BOX("trap", "参加者用の作り方", P("手順5、6、7、14を、参加者用のワークスペースで、もう一度行います。[くわしい手順](#a-participants)は、付録にあります。"), P("手順1から15では、データ用のワークスペースの、1つのフォルダーに、すべてを作ります。"), P("{try} 参加者用を作る所から、始めの状態に戻す所まで。参加者のアカウントでの見え方。"))), src=R_D + " の5.1、[ワークスペースのロール](https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces)、[フォルダー](https://learn.microsoft.com/en-us/fabric/fundamentals/workspaces-folders)")

slide("accounts", C2, "アカウントと権限", TABLE(["アカウント", "数", "参加者用のワークスペース", "データ用のワークスペース", "モデル1で見える範囲", "Planの区分"], [
    ["作る人、進行役", v(1), "メンバー", "メンバー", "すべて（作成者）", "Planner"],
    ["担当者", v(5), "閲覧者", "なし", "自分の部門と拠点だけ（ロール「担当者」）", "Stakeholder"],
    ["経営管理", v(5), "閲覧者", "なし。変更の表だけを、個別に共有する", "すべて（ロール「経営管理」）", "Stakeholder"],
    ["直接部門の担当者（レポートを見る）", v(1), "閲覧者", "なし", "自分の部門だけ（ロール「担当者」）", "なし"],
    ["予備", v(2), "閲覧者", "経営管理と同じ", "すべて（ロール「経営管理」）", "Stakeholder"],
    [SUM, "合計", D("合わせて14個", "14"), "", "", "", ""]], "s", [18, 6, 17, 25, 22, 12], "lrllll"),
      COLS("1:1", BOX("", "守ること", UL("ロール（見える範囲を決める役割）を、経営管理にも必ず割り当てます。ないと、エラーになって開けません", "担当者と経営管理に、モデルのビルド権限を付けません。付けると、全部門が見えます", "権限は、前日までに付けます。反映に%sかかることがあります" % D("120分以上"), "F32では、レポートだけを見る人にも、Power BI Proが要ります", "計画シートの保存先（OneLake）の設定は、ワークスペースの「管理者」だけが変えられます。作る人が「メンバー」なら、[管理者に頼みます](#tenant)")),
           BOX("trap", "人を入れる前に", P("ロール「担当者」では、自分の部門と拠点だけが見えるように作ってあります。"), P("{try} 担当者、経営管理、直接部門の担当者の、それぞれのアカウントで開き、見え方と操作が、表のとおりかを見る。"), P("変更の表の共有のしかたは、[付録](#a-rights)にあります。"))), src=R_D + " の1.5、" + R_P + " の3.5")

_env = [("テナントのID", "`fabric/tools/fabapi.py` の `TENANT`", "PCから動かすときだけ使う"), ("ワークスペースのID", "`fabric/tools/fabapi.py` と `fabric/planning/build_plan.py` の `WORKSPACE`", "ワークスペースを開いたときのURLの、`groups/` の後ろ"),
        ("ワークスペースの名前", "`build_plan.py` の `semanticModelWorkspaceName`、`plan_def.py` の `workspaceName`", "画面の表示どおり。**`plan_def.py` は、書きかえたら動かす**"), ("置くフォルダー", "`fabric/tools/fabapi.py` の `FOLDER_PATH`", "2段の名前。先に画面で作っておく。`Fabric Plan` と `Workshop` で作れば、書きかえない"),
        ("SQLデータベースへの接続のID", "`fabric/subsidiaries/build/connection_id.txt`（自分で作る）", "手順12で作る接続の設定に出る。リポジトリに入れない"), ("接続の名前", "`fabric/subsidiaries/build/plan_def.py` の `connectionName`", "手順12で付けた名前と同じにする。書きかえたら、`plan_def.py` を動かす"),
        ("担当者のアドレス", "`%LOCALAPPDATA%\\sample-fabric-build\\users.csv`（自分で作る）", "列は `placeholder,address`。リポジトリに入れない"), ("経営管理のアカウント", "`fabric/subsidiaries/sql/03_permissions.sql` と `05_groups.sql` の `<経営管理1のアカウント>` など", "実行するときだけ書き、保存しない")]
slide("values", C2, "環境ごとに変わる値は、この表のとおりに置きかえる", TABLE(["値", "書く場所", "見つけ方、気をつけること"], [["**%s**" % a, b, c] for a, b, c in _env], "s", [18, 47, 35]),
      SAME("8:13:8", BOX("check", "自動で入る値", P("レイクハウス、SQLデータベース、モデル、ノートブックのIDと、接続先の名前は、スクリプトが入れます。定義の中の `{{lakehouse_id}}` のような印の所です。")),
           BOX("trap", "`plan_def.py` は、書きかえたら動かす", P("書きかえただけでは効きません。動かすと、「変更の表」の定義に、新しい名前が入ります。") + CODE("python fabric/subsidiaries/build/plan_def.py")),
           BOX("trap", "書きかえを忘れたとき", P("リポジトリの中では、`〈ワークスペースのID〉` のような印です。残したまま動かすと、**Fabricにつなぐ前に止まり、足りない値を表示します。** 入れた後も、手順2で、つながる先の名前を必ず見ます。"))), src="`fabric/tools/fabapi.py`、`fabric/planning/build_plan.py`、`fabric/subsidiaries/build/deploy.py`")

slide("howrun", C2, "スクリプトは、Fabricのノートブックに貼って動かす",
      COLS("13:8", BOX("", "ノートブックで動かす", OL("ワークスペースのフォルダーにノートブックを作り、言語を「**Python**」に変える", "PCで、貼り付ける文字を作る。出力先は、リポジトリの外にする" + CODE("python docs/build-guide/notebook_cells.py 〈出力先のフォルダー〉"), "始めからある%sを消し、`cell_01.txt` を貼って、「Shift」＋「Enter」で実行する。次のセルに、続きを貼る。最後に「準備ができました」と出る" % RUN("2行"), "次のセルで、手順の名前を呼ぶ" + CODE('run("show")')), P("画面の操作、セッションが切れたとき、後片付けは、[付録](#a-notebook)にあります。手順の名前と時間の一覧も、[付録](#a-commands)にあります。")),
           BOX("", "PCから動かす", P("同じことを、PCのコマンドでもできる作りです。始めに1回、サインインの記録を作ります（[付録](#a-pc)）。{try} 練習用のワークスペースで、最後まで。") + CODE("python docs/build-guide/steps.py show")) +
           BOX("check", "時間の目安", P("手順1から15まで、%sです。" % RUN(TOTAL)), P("手順の画面の右上にある「**処理の時間**」も、目安です。画面を操作する時間は、入っていません。")) +
           P("貼り付ける文字には、IDやアドレスが入ります。人に渡さず、使い終わったら消します。", "small")), src=R_P + " の8章、" + R_S + " の10章、`docs/build-guide/README.md` の4章")

