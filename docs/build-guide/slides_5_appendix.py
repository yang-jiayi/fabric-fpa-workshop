# -*- coding: utf-8 -*-
"""付録：細かい一覧。本編から移動できる。できるだけ、定義とデータから作る。"""
import re

import build_model as m1   # 読むだけ。モデル1の表を、データから組み立てる
from facts import ENT, LAKE, LOAD, N, REL, RULES, RUN, TOTAL, D, S, T, X, P as PL, doc_table, model2, num, plan2, scene, table as rows_of, text, took, v
from parts import *
from slides_3_ontology import Q3, Q4
from slides_4_after import SHEETS_SEC, WAIT

A = "付録"
def app(id, title, *body, src=None): slide(id, A, title, *body, src=src, part="app")


# ---------------------------------------------------------------- Fabric Planningの向き・不向き。文は、設計書の1.8の表を、そのまま読む
DESIGN = "docs/workshop-design.md"
_why, _ask = doc_table(DESIGN, "**すべてをFabric Planningで作らない理由**"), doc_table(DESIGN, "**Fabric Planningを使うかどうかの、見分け方**")[0][1:4]; assert _why[0] == ["仕様", "4つの業務で困ること", "出典"] and [q[:2] for q in _ask] == ["1 ", "2 ", "3 "], (_why[0], _ask)
app("a-suit", "すべてをFabric Planningで作らない理由", P(D("入力用の表を作れば、見た目は、4つとも作れます。それでもお勧めしないのは、次の仕様があるからです。") + "仕様は、2026年12月時点の、公式の説明によります。"),
    TABLE(["Fabric Planningの仕様"] + _why[0][1:], _why[1:], "", [40, 42, 18]),
    BOX("check", "ほかの業務でも使える、3つの質問", P("　".join("**%s**　%s" % (q[0], v(q[2:])) for q in _ask)), P(D("3つとも「はい」なら、向いています。1つ目が「いいえ」の業務は、まず、Data FactoryやPower BIで作ることを考えます。"))), src=R_D + " の1.8")

# ---------------------------------------------------------------- 計画シート
PLAN = "fabric/planning/build_plan.py"
for x in ('ROUND({要員数} * {稼働率（％）} / 100 * {単価}, 0)', 'ROUND({要員数} * {1人あたり人件費}, 0)', 'ROUND({売上（自社の要員）} * 0.016, 0)', '{売上（自社の要員）} + {売上（外注）} - {人件費} - {外注費} - {プロジェクト経費}', '{拠点の利益} - {間接費用} - {直接費用} + {子会社の利益}', "{売上} * {換算レート（期中平均）} * {金額の単位} / 1000000", 'start="2024-04-01"', "till=NOV", "SETVALUE({確認状況}, '確認待ち')", "SETVALUE({提出状況}, '差し戻し')"): X(PLAN, x)
X("fabric/planning/build_model.py", "8 * [費用の予算]")
def sheet(name, use, rows): return BOX("", IC("plan", 34) + "　" + v(name), P(use, "small"), TABLE(None, [["**%s**" % a, b] for a, b in rows], "s", [25, 75]))


app("a-sheets1", "計画シートの設定（1）費用と予算", COLS("1:1:1",
    sheet("間接部門見込み", "間接部門が見込みを入れ、経営管理が確認する", [["行", "利益の区分 → 組織 → 科目グループ"], ["入力", "見込み（12〜3月）、増減の理由、提出状況、確認状況"], ["始めの値", "モデル1の「前回の見込み」"], ["計算", "年度見込み、前回との差、年度予算、予算との差"], ["上限", "0から、月の予算の%sまで。千円単位で入れた間違いを止める" % PL("8倍") if "8倍" in text("fabric/planning/README.md") else "0から、月の予算の8倍まで"], ["提出と確認", "「提出」にすると、確認状況が「確認待ち」になる。「差し戻し」にすると、提出状況も「差し戻し」になる"], ["締め", "11月まで。締めた月は実績で、灰色になる"]]),
    sheet("直接部門見込み", "直接部門の費用。全社のシートにつなぐために持つ", [["行", "利益の区分 → 組織（科目には分けない）"], ["入力", "見込み（12〜3月）。Workshopでは使わない"], ["計算", "年度見込み、前回の見込み、前回との差、年度予算、予算との差"], ["締め", "11月まで。12月は、全社のシートの締めで実績になる"]]),
    sheet("年次予算", "拠点が来年度の計画を入れ、経営管理が目標に合わせる", [["行", "組織（拠点だけ）。月の列は持たない"], ["見る列", "今年度の着地、目標、単価、1人あたり人件費、1st、目標との差"], ["入力", "要員数、稼働率、計画の根拠、提出状況、確認状況。合わせるときは、Final"], ["2nd", "売上 − 人件費 ＋（外注の利益 − 経費）。入力すると変わる"], ["割り振り", "Finalの合計に目標を入れると、拠点に分かれる。変えない拠点は、先にロックする"], ["数字", "目標%s。1st %s、2nd %s、Final %s" % (PL("19,150"), PL("18,528"), PL("19,078"), PL("19,150.0"))], ["気をつけること", "確定で守れるもの、書き出しの形など。[別の画面](#a-budget)にまとめた"]])), src="`%s`、%s の2.7" % (PLAN, R_P))

_ny = {(r["org_name"], r["version"]): r for r in rows_of("next_year_site")}; _names = [o for o, k in _ny if k == "1st"]; _lock = "北海道支社"
_site = [[o + ("（ロック）" if o == _lock else "")] + ["{:,.0f}".format(float(x)) for x in (_ny[o, "1st"]["target_profit_mil"], _ny[o, "1st"]["site_profit_mil"], _ny[o, "2nd"]["site_profit_mil"])] + ["{:,.1f}".format(float(_ny[o, "Final"]["site_profit_mil"]))] for o in _names]
for r in _site: X("fabric/planning/README.md", "| %s |" % " | ".join(r))   # 正解のデータと、READMEの表が同じ
X("fabric/planning/README.md", "列ごとの小数の桁を書くときは、空の項目も一緒に書きます"); X("fabric/planning/README.md", "守れるのは数字だけなので、根拠や承認も守るなら、本番では権限で分ける"); X("fabric/planning/README.md", "**PDF**：数字は入るが、日本語の文字が抜ける。使わない。")
app("a-budget", "年次予算の、合うはずの数字と、知っておくこと", FIG("s3_20", "確定した後の「年次予算」。入力と計算の列が灰色になり、変えられない", crop=(44, 88, 1316, 318), look=[(764, 151, 853, 312)]), COLS("10:11",
    TABLE(["拠点（百万円）", "目標", "1st", "2nd", "Final"], [[r[0]] + [v(x) for x in r[1:]] for r in _site] + [[SUM, "合計", PL("19,150"), PL("18,528"), PL("19,078"), PL("19,150.0")], ["目標との差", "", PL("−622.0"), PL("−72.0"), v("0.0")]], "", [32, 17, 17, 17, 17], "lrrrr"),
    TRAP("確定（全部の行のロック）で守れるのは、**数字だけ**です。「計画の根拠」「提出状況」「確認状況」は、確定の後も変えられます", "変更の履歴（Cell History）は、**1回目の変更では、直した後の数字だけ**が出ます。前の数字が並ぶのは、2回目からです", "書き出しは、**Excel**を使います。PDFは、日本語の文字が抜けます", "`build_plan.py` の並べ方に「Default」と書くと、書き出しが止まります")), src=R_P + " の2.7、5章、8章、`data/tables/next_year_site.csv`")

app("a-sheets2", "計画シートの設定（2）拠点の見込みと案", COLS("1:1:1",
    sheet("月次見込み", "拠点が、人数と稼働率を入れる", [["行", "利益の区分 → 組織。その下に、項目を並べる"], ["入力", "要員数、中途採用、稼働率（%）。1〜3月"], ["売上（自社）", "要員数 × 稼働率 ÷ 100 × 単価。百万円で四捨五入"], ["人件費", "要員数 × 1人あたり人件費。百万円で四捨五入"], ["経費", "売上（自社の要員）の1.6%。百万円で四捨五入"], ["利益", "2つの売上から、人件費、外注費、プロジェクト経費を引く"], ["締めた月", "計算をやめて、実績を出す"], ["年度の列", "金額は合計、要員数と稼働率は平均"]]),
    sheet("関西支社の3つの案", "基準案、案1、案2を並べて比べる", [["行", "項目%s（稼働率、要員数、売上、利益など）" % v("%dつ" % len(m1.CASE))], ["列", "基準案、案1、案2"], ["入力", "なし。モデル1の「案の値」を見せる"], ["案1", "1〜3月の稼働率が5ポイント下がる"], ["案2", "案1に加え、1〜3月の中途採用14名を、4月以降に延ばす"], ["合うはずの数字", "全社の営業利益 %s、%s、%s" % tuple(num(scene["step"][k]["total"]) for k in ("拠点の入力", "案1", "案2"))]]),
    sheet("統計予測", "33か月の実績から、3か月先を予測する", [["行", "組織（拠点）"], ["期間", "2024年4月から2027年3月。2026年12月まで締めた形"], ["入力", "「売上（統計の予測）」。「Model」→「Predict」の結果を入れる"], ["比べる列", "担当者の見込み"], ["設定", "初期値のまま（Trend Decomposition with MSTL、Confidence 90%）"], ["合うはずの数字", "1〜3月の予測 %s、%s、%s" % (PL("3,869"), PL("3,985"), PL("4,048"))]])), P("案は、別のシートに並べます。Scenario（案を切り替える機能）は、作っても、画面に案が出ないことがあるので、使いません。", "small"), src="`%s`、%s の2.6、5章" % (PLAN, R_P))

app("a-sheets3", "計画シートの設定（3）全社と子会社", COLS("1:1:1",
    sheet("全社の着地見込み", "%sのシートの数字を集める" % v("%d枚" % N.linked), [["行", "利益の区分 → 組織"], ["つなぐ列", "月次見込みの「利益」、間接部門見込みと直接部門見込みの「見込み」、子会社見込みの「利益（百万円）」"], ["見込み", "締めた月は実績。ほかの月は、拠点の利益 − 間接費用 − 直接費用 ＋ 子会社の利益"], ["締め", "隠した列「締め」を持つ。月次見込みと、このシートの2枚を締める"], ["入力", "なし"], ["子会社の12月", "締めた後も、見込み（最終見込み）の値を使う"]]),
    sheet("子会社見込み", "子会社が、現地通貨で入れる", [["行", "利益の区分 → 組織。その下に、項目を並べる"], ["入力", "売上、直接費、共通費（12〜3月）。MYRとTHBは千、IDRとVNDは百万の単位"], ["円への換算", "売上 × 期中平均レート × 金額の単位 ÷ 1,000,000"], ["見直しの反映", "「Model」→「Reforecast」で、3つの項目に「今回」を写す"], ["締め", "11月まで。12月は締めない"], ["合うはずの数字", "マレーシア社の12月の売上 %s" % PL("282.3 → 284.3")]]),
    sheet("換算レート", "使っているレートを見る", [["行", "通貨 → 種類（期中平均、月末、予算）"], ["値", "1通貨あたりの円。小数第%s位まで" % X(PLAN, "ごとに1つです。\", decimals=4)", "4")], ["入力", "なし"], ["使い方", "円への換算は、モデル1の計算式が、通貨と月を合わせて行う。このシートの値を読むのではない"]])), P("つなぐシートを作り直すと、見えない番号が変わります。1枚だけを作り直さず、9枚をまとめて作り直します。", "small"), src="`%s`、%s の2.4、5章" % (PLAN, R_P))

# ---------------------------------------------------------------- モデルとデータベース
_m1 = (("日付", m1.date, "dim_date", "年度は4月に始まり、終わる年で呼ぶ"), ("組織", m1.org, "dim_org", "間接部門、直接部門、拠点、子会社を1つにまとめる"), ("科目", m1.account, "dim_account、dim_sub_account ほか", "拠点と子会社の項目も、科目として持つ"), ("コスト明細", m1.lines, "fact_cost_lines", "SAPの明細。2025年4月〜2026年12月"), ("コスト計画", m1.cost, "fact_cost_budget、fact_cost_forecast", "予算、前回と今回の見込み"), ("拠点の数字", m1.site, "fact_site_actual、fact_site_plan", "実績、予算、見込み、案。項目を縦に並べる"),
       ("子会社の数字", m1.sub, "sub_pl、sub_plan", "現地通貨"), ("換算レート", m1.fx, "fx_rate", "通貨、月、種類ごとに1つ"), ("来年度の予算", m1.nb, "next_year_site", "拠点の計画。今年度の着地、1st、2nd、Final"), ("案", m1.cases, "（計算で作る）", "3つの案と、項目の組み合わせ"), ("利用者", m1.users, "（仮のアドレス）", "ロール「担当者」で見える組織"), ("数字", None, "（計算式だけ）", "メジャー%d個" % N.m1_measures))
assert {t[0] for t in _m1} == set(m1.NAMES.values())
_read = {n for n in (f[:-4] for f in __import__("os").listdir(__import__("os").path.join(m1.ROOT, "data", "tables"))) if '"%s"' % n in text("fabric/planning/build_model.py")}; _said = {w for t in _m1 for w in re.findall(r"[a-z]\w+", t[2])}; assert _read == _said, _read ^ _said   # 元のファイルの名前が、作るスクリプトの読むものと同じ
app("a-model1", "モデル1（sm_sample_cost_plan）の表", COLS("14:8", TABLE(["表", "行数", "元のファイル（`data/tables`）", "中身"], [["**%s**" % v(n), num(len(d)) if d is not None else "―", s, a if n != "数字" else "計算式（メジャー）%s個" % v(N.m1_measures)] for n, d, s, a in _m1], "s", [16, 11, 36, 37], "lrll"),
    BOX("", "計算式のまとまり", UL(*["%s" % v(re.sub(r"^\d+ ", "", c)) for c in dict.fromkeys(re.findall(r"displayFolder: (.*)", text("fabric/planning/model/definition/tables/numbers.tmdl")))])) + BOX("", "作りの要点", UL("データは定義の中に、圧縮して入れてある", "金額は円で持ち、計算式で百万円にする", "表のつながりは%s本。どれも、明細や計画から、日付、組織、科目へ向かう" % v(N.m1_rel)))), src="`fabric/planning/build_model.py`、`fabric/planning/model/`")

_use = {"子会社": "会社、通貨、PLの種類", "科目": "共通の科目と区分", "事業・BU": "事業かBUと、変更前の配賦率", "月": "月の並び、年度", "連結会計のPL": "取り込んだPL（円）", "フィリピン社のPL": "現地の科目のままの金額", "照合": "見込みと連結会計の差", "取り込みの記録": "届いたファイルと時刻", "配賦率": "変更の表で直す", "対応表": "変更の表で直す", "差の理由": "変更の表で書く", "差の理由（完成版）": "予備1で使う答え", "組織変更の一覧": "予備2、3で選ぶ", "組織変更": "元の部門と新しい部門", "来年度の予算": "予備2", "今年度の見込み": "予備2", "担当の割り当て": "予備2", "帳票と部門": "予備2", "部門別の費用": "予備3", "KPIの調整": "変更の表で直す。KPI"}
assert set(_use) == set(model2.TABLES); _t2 = [["**%s**" % v(n), "`%s.%s`" % (t[1], t[2]) + ("（SQL）" if t[0] == "sqldb" else ""), _use[n]] for n, t in model2.TABLES.items()]
app("a-model2", "モデル2（sm_sample_subsidiary）の表", COLS("1:1", TABLE(["表", "元の表", "使い道"], _t2[:10], "s", [30, 38, 32]), TABLE(["表", "元の表", "使い道"], _t2[10:], "s", [30, 38, 32])), COLS("1:1", BOX("", "計算の決まり", UL("差は、見込みと連結会計を、それぞれ小数第1位に丸めてから引く", "共通費は、会社の合計に配賦率を掛けて、事業やBUに分ける", "営業利益の差の理由は、同じ会社の科目の理由から出す")), BOX("", "表の数", P("レイクハウスから%s、SQLデータベースから%s、合わせて%sです。計算式は%s、表のつながりは%sあります。" % (v(N.m2_lake), v(N.m2_sql), v(N.m2_tables), v("%d個" % N.m2_measures), v("%d本" % N.m2_rel))))), src="`fabric/subsidiaries/build/model_def.py`")


def sql_columns():
    s = text("fabric/subsidiaries/sql/01_tables.sql") + text("fabric/subsidiaries/sql/04_org_map.sql") + text("fabric/subsidiaries/sql/05_groups.sql"); out = {}
    for t, b in re.findall(r"CREATE TABLE dbo\.(\w+) \((.*?)\n\);", s, re.S): out[t] = re.findall(r"^\s+(\w+)\s+(?:nvarchar|int|decimal|date|bit)", b, re.M)
    return out


_sql = sql_columns(); _about = {"account_list": ("共通の科目", "―", "SELECT"), "sub_allocation": ("1社の、1つの事業かBU", "`allocation_pct`", "SELECT、UPDATE"), "account_map": ("フィリピン社の、1つの現地の科目", "`account_id`", "SELECT、UPDATE"), "diff_reason": ("差が大きい、1つの科目", "`reason`、`reason_type`", "SELECT、UPDATE"), "kpi_adjust": ("1社の、1つのKPI", "`adjusted_value`、`reason`", "SELECT、UPDATE"), "org_map": ("1つの部門の、1つの期間", "（進行役が直す）", "なし"), "mgmt_group": ("1つのアカウント", "―", "SELECT（使うときだけ）")}
for g in ("GRANT SELECT, UPDATE ON dbo.sub_allocation TO mgmt_editor", "GRANT SELECT, UPDATE ON dbo.account_map    TO mgmt_editor", "GRANT SELECT, UPDATE ON dbo.diff_reason    TO mgmt_editor", "GRANT SELECT, UPDATE ON dbo.kpi_adjust     TO mgmt_editor", "GRANT SELECT         ON dbo.account_list   TO mgmt_editor"): X("fabric/subsidiaries/sql/03_permissions.sql", g)
app("a-sql", "SQLデータベースの表と、経営管理の権限", TABLE(["表", "1行が表すもの", "列", "経営管理が直す列", "役割 `mgmt_editor` の権限"], [["`%s`" % t, _about[t][0], "、".join("`%s`" % c for c in _sql[t]), _about[t][1], _about[t][2]] for t in _about], "s", [14, 17, 40, 14, 15]),
    COLS("1:1", BOX("", "作るときの決まり", UL("表と列の名前は英字。画面に出す日本語は、変更の表の側で付ける", "日本語が入る列は `nvarchar` にする", "配賦率は、%%の数（52は52%%）で持つ。%sの外は、入らない" % X("fabric/subsidiaries/sql/01_tables.sql", "allocation_pct BETWEEN 0 AND 100", "0から100"))), BOX("trap", "気をつけること", UL("行を足す権限と、消す権限は付けない。差の理由の行は、取り込みの処理が作る", "`db_datareader` と `db_datawriter` は使わない。すべての表に効いてしまう", "`mgmt_group` は、会社ごとに直せる行を分けるときだけ作る"))), src="`fabric/subsidiaries/sql/`")

_kind = {1: "文字", 2: "選ぶ", 4: "日付", 6: "数字", 11: "チェック", 13: "小数"}
def _cols(n): t, cs = plan2.SHEETS[n]; return ["**%s**%s" % (v(n), "　隠してある" if n in plan2.HIDDEN else ""), "`%s`" % t, "、".join(v(c[3]) for c in cs if c[4]), "、".join("%s（%s）" % (v(c[3]), _kind[c[2]]) for c in cs if c[5]), "、".join("`%s`" % c[0] for c in cs if not c[4])]
app("a-tables", "変更の表のシートと列", TABLE(["シート", "元の表", "見える列", "直せる列", "隠した列"], [_cols(n) for n in plan2.SHEETS], "s", [13, 12, 28, 23, 24]),
    COLS("1:1:1", BOX("", "選択肢", P("**理由の種類**：%s" % "、".join(v(r) for r in plan2.REASONS)), P("**共通の科目**：`account_list` の%s科目" % v(N.seed["account_list"]))), BOX("", "行の追加と削除", P("できない設定です。部門の対応表だけは、追加できます。「Insert Row」のボタンは見えますが、押しても、行は増えません。")),
         BOX("trap", "定義を直すとき", UL("見た目の設定（`globalStyles`、`gridStyles`）は、全部を書く", "日付の書式は `DEFAULT_LOCALE` にする。`YYYY/MM/DD` と書くと、空に見える", "送り直しても、監査ログと、データベースの中身は消えない"))), src="`fabric/subsidiaries/build/plan_def.py`、" + R_S + " の8章")

# ---------------------------------------------------------------- 数字
_al = rows_of("sub_allocation"); _r = lambda s, k: next("%.0f" % (100 * float(r["allocation_rate"])) for r in _al if (r["org_id"], r["segment_id"], r["version"]) == (s, k, "変更後"))
_first = [r for r in _al if r["version"] == "変更前"]; _map = rows_of("new_company_account_map")
_sum100, = {round(sum(100 * float(r["allocation_rate"]) for r in _al if (r["org_id"], r["version"]) == k)) for k in {(r["org_id"], r["version"]) for r in _al}}   # どの会社も、変更の前と後で、合計は同じ
_vn = abs(round(sum(r[4] for r in scene["recon"] if r[0] == "ベトナム社" and r[1] != "営業利益"), 1))
app("a-answers", "変更の表に入れる値（配賦率、対応表）", COLS("1:1", BOX("", "配賦率（%）", TABLE(["会社", "事業・BU", "始め", "直した後"], [[v(r["org_name"]) if i % 3 == 0 else "", v(r["segment_name"]), v("%.0f" % (100 * float(r["allocation_rate"]))), v(_r(r["org_id"], r["segment_id"]))] for i, r in enumerate(_first)], "s", [30, 36, 16, 18], "llrr"), P("会社ごとに、合計は%sです。" % v("%d" % _sum100), "small")),
    BOX("", "対応表（フィリピン社）", TABLE(["コード", "現地の科目名", "始め", "入れる科目"], [[v(r["local_account"]), v(r["local_account_name"]), "空欄" if not r["account_id_at_start"] else "登録ずみ", v(r["account_name_answer"]) if r["account_id_at_start"] else "**%s**" % v(r["account_name_answer"])] for r in _map], "s", [14, 38, 18, 30]))), P("差の理由に入れる文は、[照合の8行と、差の理由](#a-recon)にあります。`nb_sample_setup` を `end` で動かすと、この値が全部入ります。", "small"), src="`data/tables/sub_allocation.csv`、`data/tables/new_company_account_map.csv`")

app("a-copy", "計算式と様式の変え方を見せる（モデルとPLのコピー）", COLS("9:12", BOX("", "コピーを使うわけ", P("「PLに、営業利益率を出してほしい」と言われたときに、画面だけで直せることを見せます。本番のモデルとレポートは、変えません。")) +
      BOX("", "すること", OL("`sm_sample_subsidiary_copy` を開き、右上を「Editing」にする", "「連結会計のPL」を右クリック →「New measure」。次の式を入れる" + CODE("営業利益率 = DIVIDE([営業利益], [売上])", "s"), "「Percentage format」を「Yes」、「Decimal places」を `1` にする", "`事業別PLのコピー` を「Editing」で開き、「PL」の表を押す", "「Data」で「営業利益率」に印を付け、「Move」→「Up」で並べる", "左上の「Save」を押す")) +
      CHECK(P("マレーシア社は、製造業向け%s、流通・サービス向け%s、保守運用%s、合計%s（配賦率を直した後）。" % (S("10.3%"), S("6.4%"), S("24.6%"), S("11.4%")))),
      FIG("s4_19", "PLのコピー。「営業利益」の下に「営業利益率」が並ぶ", crop=(0, 0, 1130, 600), width="97%", icon="report", look=[(29, 513, 860, 554)]) +
      TRAP("`nb_sample_setup` を `start` で動かすと、2つのコピーも始めの形に戻ります", "モデルかコピーの定義を直したら、`run(\"copies\")` をもう一度動かします。戻すときに使う控えも、新しくなります", "本番の「PL」の表は、科目の内訳を開ける形なので、この方法では行を足せません")), src=R_S + " の2.6、4章、10章、11章")

app("a-recon", "照合の8行と、差の理由", TABLE(["会社", "科目", "見込み", "連結会計", "差", "理由", "理由の種類"], [[v(r[0]), v(r[1]), num(r[2], 1), num(r[3], 1), v("{:+.1f}".format(r[4]).replace("-", "−")), v(r[5]) if r[1] != "営業利益" else "（科目の差による）", v(r[6]) if r[1] != "営業利益" else ""] for r in scene["recon"]], "", [12, 19, 8, 8, 7, 29, 17], "llrrrll"),
    COLS("1:1:1", BOX("", "インドネシア社", P("見込みを、月末のレートで換算していました。換算を画面の側で行えば、起きない差です。")), BOX("", "ベトナム社", P("外注費から人件費への振り替えです。合計では差が%sなので、合計だけを見ていると気づけません。" % v("%.0f" % _vn))), BOX("", "営業利益の2行", P("同じ会社の科目の差から生まれます。変更の表には、書く行を作りません。"))), P("単位は百万円、12月の数字です。差は、見込みから連結会計を引いた金額です。", "small"), src="`data/scene.json`、" + R_D + " の2.5")

LD = "fabric/subsidiaries/definitions/nb_sample_load.Notebook/notebook-content.py"
_need = sorted(re.search(r"expected = \{(.*?)\}", text(LD))[1].replace('"', "").split(", ")); X(LD, "threshold = 1.0"); X(LD, "すでに書いてある理由は、そのまま残します"); X(LD, 'if set(d.columns) != expected')
app("a-load", "取り込みのノートブック（nb_sample_load）がすること", COLS("1:1", BOX("", "ファイルを読むときの検査", P("1つでも合わないと、そこで止まります。どのファイルの何が違うかが、文で出ます。"), UL("列が、決めた%sと同じ：%s" % (v("%dつ" % len(_need)), "、".join("`%s`" % c for c in _need)), "1つのファイルに、1つの会社だけ。取り込む月の行だけ", "同じ科目と区分の組み合わせが、重ならない", "通貨と単位が、その会社の決まりと同じ", "見込みと連結会計で、科目の組み合わせが同じ")),
    BOX("", "計算と保存", OL("連結会計の金額を、**期中平均レート**で円に直す。見込みは、会社が使ったレートで直す", "科目ごとに、小数第1位に丸めてから、差を出す。営業利益の行も足す", "差が%s（百万円）以上で、営業利益ではない行を、`diff_reason` に入れる。**書いてある理由は消さない**" % v("1.0"), "`mart` の3つの表（%s）を作り直す" % "、".join("`%s`" % t for t in LOAD), "モデル2を更新する"))), COLS("1:1", BOX("", "変えられる値", TABLE(None, [["`month`", "取り込む月。始めは `2026-12`。パイプラインから渡す"], ["`threshold`", "理由を書いてもらう差の大きさ。始めは `1.0`"]], "s", [22, 78])), BOX("check", "何回動かしても同じ", P("同じファイルなら、同じ結果になります。ファイルが足りない間は、届いた会社の分だけを照合します。"))), src="`fabric/subsidiaries/definitions/nb_sample_load.Notebook/`")

for p, x in (("fabric/subsidiaries/build/report_def.py", 'first, 2, [only("k")]'), ("fabric/subsidiaries/build/model_def.py", "n < 4"), ("fabric/subsidiaries/build/model_def.py", "/ 4社"), (PLAN, "YEARS = ("), (PLAN, "NOV, DEC"), ("fabric/planning/build_model.py", "NOV = "), ("fabric/planning/build_model.py", "DEC = "), ("fabric/subsidiaries/build/report_def.py", "2026-12"), ("fabric/subsidiaries/build/ontology_def.py", "FY27"), ("fabric/subsidiaries/definitions/nb_sample_setup.Notebook/notebook-content.py", 'MONTH, FILES = "2026-12"'), ("fabric/subsidiaries/definitions/pl_sample_monthly.DataPipeline/pipeline-content.json", '"defaultValue": "2026-12"')): X(p, x)
app("a-change", "会社、組織、年度が変わるときに直す所", COLS("1:1", BOX("", "連結会計システムからファイルが届く会社を増やす", TABLE(None, [["会社、通貨、レート", "`dim_org`、`fx_rate`"], ["金額の単位", "`UNIT`（`nb_sample_setup` と `build_model.py`）"], ["事業かBUと、配賦率", "`sub_allocation`（データと、SQLの表の両方）"], ["見込み", "`sub_estimate`"], ["画面の文と計算式", "`model_def.py` の「届いたファイル」「照合の説明」"], ["会社を選ぶボタン", "`report_def.py`。1ページに2社分の幅"], ["Ontology", "表に行が増えるだけなら、直さない"]], "s", [35, 65])) +
      BOX("", "組織が変わる", TABLE(None, [["来年度の予算", "新しい部門にまとめる"], ["見込みと実績", "新旧の対応をもとに、集計し直す"], ["入力する人、承認する人", "新しい部門に割り当て直す"], ["帳票", "対応表を直すと、部門の行が変わる"], ["見える範囲", "部門と利用者の対応を直す"]], "s", [35, 65])),
    BOX("", "年度と月が変わる", TABLE(None, [["データ", "`gen_data.py` の `FY27`、`NOV`、`DEC`"], ["モデル1", "`build_model.py` の `NOV`、`DEC` と、日付を書いた計算式"], ["計画シート", "`build_plan.py` の `NOV`、`DEC`、`YEARS`、期間の始めと終わり"], ["表を作る処理", "`nb_sample_setup` の `MONTH`"], ["パイプライン", "`month` の始めの値"], ["照合とPL", "`report_def.py` の `2026-12` と、題名の年月"], ["Ontology", "`ontology_def.py` の説明の、FY27、FY28、年月"]], "s", [25, 75])) +
    TRAP("`build_plan.py` の `YEARS` は、%sを表す内部の番号です。新しい年にするときは、画面で計画シートを作り、その定義を取り出して、番号を調べます" % X(PLAN, "# ids of the column members 2026 and 2027", "2026と2027"), "SQLデータベースの表は、値があると変わりません。表を消すか、空のフォルダーで始めます") + P("{try} どれも、変えた後は、練習用のワークスペースで、最後まで作る。")), src="`fabric/`、`data/generate/`、" + R_D + " の2.5")

# ---------------------------------------------------------------- Ontology
def props(e): t, key, _, _, ps = ENT[e]; return BOX("", "%s　<small>`onto.%s`</small>" % (v(e), t), TABLE(None, [[("**%s**　キー" if p == key else "%s") % v(p), "`%s`" % c, {"string": "文字", "double": "小数", "dateTime": "日付"}[k]] for p, c, k, *_ in ps], "xs", [46, 42, 12]))
_e = list(ENT); _g1 = (("組織", "科目"), ("組織変更",), ("見込み", "連結会計の数字")); _g2 = (("差の理由",), ("担当の割り当て", "担当者"), ("組織変更で直すもの", "来年度の予算", "帳票")); assert {x for g in _g1 + _g2 for x in g} == set(_e)
app("a-props1", "Ontologyの要素と項目（1）", COLS("1:1:1", *["".join(props(e) for e in g) for g in _g1]), P("項目は、全部で%sです。右は、元の表の列と、型です。" % v(N.props), "small"), src="`fabric/subsidiaries/build/ontology_def.py`")
app("a-props2", "Ontologyの要素と項目（2）", COLS("1:1:1", *["".join(props(e) for e in g) for g in _g2]), src="`fabric/subsidiaries/build/ontology_def.py`")
app("a-relations", "Ontologyの関係%d" % N.relations, TABLE(["関係の名前", "から", "へ", "意味", "結び付ける列（`onto` の表）"], [["**%s**" % v(n), v(a), v(b), v(w), "`%s.%s` → `%s.%s`" % (ft, fc, tt, tc) if n != "組織が載る帳票" else "間の表 `org_report` の `org_id` と `report_id`"] for n, (a, b, w, ft, fc, tt, tc) in REL.items()], "s", [23, 13, 13, 25, 26]), src="`fabric/subsidiaries/build/ontology_def.py`")
_names = {r["org_name"] for r in rows_of("dim_org")} | {r["new_org_name"] for r in rows_of("org_change")}   # 「組織」の同義語には、組織の名前も全部入っている
def syn(x): own = [w for w in x if w not in _names]; return v("、".join(own)) + ("。ほかに、組織の名前を%s" % v("%d個" % (len(x) - len(own))) if len(own) < len(x) else "")
app("a-synonyms", "Ontologyの同義語", COLS("1:1", TABLE(["要素", "同じ意味の言い方（%s）" % v(N.syn_entity)], [["**%s**" % v(e), syn(x[3])] for e, x in ENT.items()], "s", [26, 74]), TABLE(["項目", "同じ意味の言い方（%s）" % v(N.syn_prop)], [["%sの **%s**" % (v(e), v(p[0])), v("、".join(p[4]))] for e, x in ENT.items() for p in x[4] if p[4]], "s", [48, 52])),
    BOX("", "自社の言葉に合わせて足すとき", P("Workshopの用語カードで集めた言い方を、`ontology_def.py` の同義語に入れます。「情シス」のような部門の呼び方は、ルール「言葉の読みかえ」に、まとめて書きます。1つの言葉が2つの要素に当たるとき（例えば「実績」）は、どちらを指すかを、要素の説明に書きます。")), src="`fabric/subsidiaries/build/ontology_def.py`")
def rule(*rs): return "".join(BOX("", "ルール　" + v(r), P(v(RULES[r][0]), "small")) for r in rs)
app("a-rules", "Ontologyのルールの全文（1）", COLS("1:1", rule("差の理由の答え方") + BOX("", "ほかの文", P("[ルール（2）](#a-rules2)。要素と項目の説明の全文は、`fabric/subsidiaries/build/ontology_def.py` にあります。", "small")), rule("直すものの答え方", "答えの書き方")), src="`fabric/subsidiaries/build/ontology_def.py`")
app("a-rules2", "Ontologyのルールの全文（2）", COLS("1:1", rule("言葉の読みかえ", "データにないとき"), rule("質問の受け取り方", "合計と計算")), src="`fabric/subsidiaries/build/ontology_def.py`")
_ex = [("マーケティング・広報の名前が変わると、何を直せばいいですか", "「組織変更」の説明に、「データの質問である」とだけ書く", "5種類を、1つの表 `onto.org_item` にまとめ、要素を足す。説明に、**検索の形（SQL）**を書く"),
       ("マレーシア社の12月の売上は、見込みで合計いくらですか", "「見込み」の説明：海外子会社は、2026年12月分を科目別に持つ", "**全部の行を足した金額には意味がない**。売上を聞かれたら、区分が売上の行だけを足す"),
       ("情シスの来期予算っていくら？", "なし。情報セキュリティと受け取る", "ルール「言葉の読みかえ」：来期はFY28。情シス、情報システム、IT部門は社内IT"),
       ("賞与に関係する差の理由は、何件記録されていますか", "「科目」の説明だけ。賞与を科目と受け取り、0件と答える", "差の理由を聞かれたら、科目の名前にもある言葉でも、**先に「理由」の中を検索する**"),
       ("採用の数字が載らない帳票はどれですか", "「帳票」の説明に、名前を全部並べる", "一覧を書かずに、「**名前を見ても分からない。必ず、関係を検索して答える**」と書く"),
       ("外注していた人の一部を直接雇用に変えた影響は、どこに出ていますか", "説明を、数字の差の話で始める。組織変更の話と受け取る", "説明を、「**仕事の出来事の影響の記録**」で始め、質問の形を5つ並べる"),
       ("1月に確定した額で登録したのは、どの会社の、どの科目ですか", "「理由」の説明は、「担当者が書いた理由」だけ。1月の数字を探す", "出来事の月も、この文にある。**月の言葉ではなく、出来事の言葉で探す**")]
for q, _, _ in _ex: S("| %s |" % q)
app("a-tuning", "Ontologyの文の書き方の例", TABLE(["質問", "うまく答えない書き方", "答えやすい書き方"], [[v(q), a, b] for q, a, b in _ex], "s", [29, 29, 42]),
    BOX("check", "書き方のこつ", COLS("1:1", UL("エージェントは、始めに「データの質問か、定義の話か」を決める。**間違えやすい質問の形をそのまま書き、「データの質問である」と言い切る**", "要素の説明は、**何の記録かで始める**。名前と始めの文で、「あるか」を決めるため", "いくつもの表が要る質問は、**答えの元になる表を1つ作る**のが、いちばん効く"),
        UL("「何を書くか」だけでなく、**「書かないのは間違いである」**と、起きやすい間違いの形も書く", "条件の決め方、探すときの言葉、名前の一覧は、その**項目**の説明に書く", "**よく使う言葉を、同義語にそのまま入れない。** 「影響」を入れると、その言葉を使う質問が、みなその要素に引っぱられる"))), src=R_S + " の6章")

for x in ("影響を受けます」と答える", "2倍の金額を答えることがある", "その科目の差が小さいか0のとき、「判断できない」で終わることがある", "出来事の月を、記録した月と取り違えることがある", "1つしか答えないことがある", "断らずに、会社全体の数字を答えることがある", "「担当者」の人数を答えることがある", "金額を書かないことがある", "海外子会社4社の、2026年12月の見込みと連結会計の数字（科目別）", "国内の間接部門の、今年度の見込みと来年度の予算（部門の合計だけ", "The AI model is receiving too many requests right now", "待てば、続きが出ます"): S(x)
app("a-asking", "Ontologyに聞けることと、間違えやすい聞き方", TABLE(["聞き方", "起きること", "どうするか"], [
    ["「（部門）は、4月の組織変更で**影響を受けますか**」", "変わらない部門でも、「受けます」と答える", "「（部門）は、4月の組織変更の**対象ですか**」と聞く"],
    ["「（出来事）の金額は、**いくらですか**」", "売上の差と、それを写した営業利益の差を足し、2倍の金額を答えることがある", "「どの科目に、いくら出ていますか」と聞く。AIが足した合計は使わない"],
    ["「（出来事）は、（科目）**にも影響していますか**」", "差が小さいか0のとき、「判断できない」で終わることがある", "「（会社）の（科目）は、見込みと連結会計でいくら違いますか」と聞く"],
    ["「**1月に**（額が決まった、など）」の理由", "出来事の月を、理由を記録した月と取り違えることがある", "月を言わずに、「賞与」「検収」のような、出来事の言葉で聞く"],
    ["出来事の影響が、どこに出ているか", "関係する行が2つあるのに、1つしか答えないことがある", "レポートの「予備1　差の理由」で、全部の行を見る"],
    ["差の件数", "金額を書かないことがある", "「件数と、それぞれの金額を教えてください」と聞く"],
    ["事業別、顧客別の数字", "データにない。断らずに、会社全体の数字を答えることがある", "事業別は、レポートの「事業別PL」で見る"],
    ["部門の社員の人数", "データにない。入力や承認をする「担当者」の人数を答えることがある", "社員の数ではないので、使わない"]], "s", [28, 37, 35]),
    COLS("1:1", BOX("check", "聞けること", UL("海外子会社4社の、2026年12月の見込みと連結会計の数字（科目別）、その差と理由", "国内の間接部門の、今年度の見込みと来年度の予算。部門の合計だけで、科目別はない", "2027年4月1日の組織変更と、直すもの。予定にない組み合わせも聞ける", "入力、承認、確認の担当者と、見える範囲。帳票と、そこに載る組織")),
         BOX("trap", "答えが変なとき", UL("数字がない、グラフだけ：「%s」と、続けて聞く" % S("今のデータで、金額と名前を挙げてください"), "「too many requests」と出る：少し待って、もう一度送る", "「データにありません」：言い方を変えて、もう一度聞く")) +
         BOX("", "質問2の聞き直し：数字がないとき、「担当者」が抜けたとき", CODE(Q3, "s"), CODE(Q4, "s"))), src=R_S + " の2.7、6章、`fabric/subsidiaries/eval/holdout/README.md` の4章")

# ---------------------------------------------------------------- 時間、権限、動かし方
app("a-times", "時間の目安", COLS("1:1", TABLE(["照合、変更の表、戻す", "時間の目安"], [["ファイルを置いて「OK」を押す → 8行が出る", S("約45秒、長いと2〜3分")], ["パイプラインが終わるまで", S("約1分、長いと3分")], ["ファイルを置くだけ（自動）→ 8行が出る", S("40〜90秒")], ["変更の表を開く → 表が出る", "%s。5つの画面をほぼ同時に開くと、1分近く" % S("20〜30秒")], ["変更の表の「Proceed」→ 保存できた", "%s。5つの画面で同時に押すと%s" % (S("4〜7秒"), S("6〜10秒"))], ["変更の表の「Proceed」→ PLに出る", S("24〜46秒")], ["変更の表の「Refresh」→ 新しい値が出る", S("1〜9秒")], ["レポートの「Refresh visuals」", S("1〜2秒")], ["登録用のファイル。「OK」→「Succeeded」", S("約45秒、長いと70秒")], ["`nb_sample_setup` の `start`／`end`／`tables`", S("約1分／1分〜1分半／1分半〜2分")], ["Ontologyの答えが出るまで", "%s、長いと%s" % (S("15〜20秒"), S("1分くらい"))]], "s", [52, 48]),
    TABLE(["計画シート", "時間の目安"], [["計画シートを開く", PL("6〜15秒")], ["1か所を入れて、同じ画面の合計が変わる", PL("約1秒")], ["間接部門の入力が、全社のシートに出る", PL("8〜17秒")], ["拠点の入力が、全社のシートに出る", PL("約16秒")], ["子会社の見直しが、全社のシートに出る", PL("9〜13秒")], ["「Sync」→ 新しい数字が出る", PL("4〜7秒")], ["計画シートを作る、元に戻す", SHEETS_SEC], ["モデル1の更新", PL("5〜11秒")]], "s", [64, 36]) + BOX("trap", "この時間の見方", P("F32（米国西部2）での目安です。画面が動くのを待つ時間だけで、人が操作する時間は、入っていません。リハーサルで、人が操作して測ってください。"), P("容量を止めて再開した後は、始めの1回だけ、画面が開くまで、%sかかることがあります。" % S("20〜30秒"))) + P("手順ごとの時間は、[コマンドの一覧](#a-commands)にあります。", "small")), src=R_P + " の2.2、4章、" + R_S + " の5章")

app("a-participants", "参加者用のワークスペースを作る", P("手順15まで終わった後、人を入れる前に行います。{try} 作る所から、始めの状態に戻す所まで。"), COLS("13:9",
    BOX("", "同じスクリプトで、もう一度作る", OL("参加者用のワークスペースを、同じ容量に割り当てる。[手順2](#s2)の3の設定をオンにし、2段のフォルダーと、その中の `01_参加者が見る画面`、`02_データと処理` を、画面で作る",
        "値を入れたリポジトリのフォルダーを、PCの中でもう1つ写す。写したほうの `fabapi.py` と `build_plan.py` の[ワークスペースのID、名前、フォルダー](#values)を、参加者用に書きかえる",
        "参加者用のワークスペースに、[ノートブックを用意し](#howrun)、[`users.csv` を作る](#a-rights)", "手順5、6、7、14を、続けて動かす" + CMD("cost_model", "plan_sheets", "cost_report", "reset_notebook"),
        "モデル1のロールに、参加者を割り当てる", "**貼ったノートブックを消してから、** 参加者を「閲覧者」にする", "練習の後は、参加者用にできた「計画シートを元に戻す」を動かす")),
    CHECK(UL("`01_参加者が見る画面` に、計画シートと、部門別コストレポートができる", "`02_データと処理` に、`sm_sample_cost_plan` と、「計画シートを元に戻す」ができる")) +
    TRAP("「計画シートを元に戻す」が戻すのは、それを作ったワークスペースの分だけです。データ用のものでは、参加者用は戻りません", "閲覧者は、ノートブックを動かせませんが、中身は読めます。**貼ったノートブックには、全部門の数字が入っています。** 「計画シートを元に戻す」の中身は、作り方、ワークスペースのID、合計の数字だけです") +
    BOX("", "もう1つの方法：デプロイ パイプライン", P("計画シートは、[公式に対応しています](https://learn.microsoft.com/en-us/fabric/iq/plan/resources/cicd-planning)。練習の後に、移した先をどう始めの状態に戻すかを、先に決めておきます。"))), src=R_D + " の5.1、[ワークスペースのロール](https://learn.microsoft.com/en-us/fabric/fundamentals/roles-workspaces)")

app("a-rights", "人に権限を付けるときの手順", P("会議や練習の前日までに行います。左の列は、[参加者用のワークスペース](#a-participants)で行います。{try} 先に1つのアカウントで、付けて、外す所まで。"), COLS("1:1:1",
    BOX("", "計画シートと、部門別コストレポート", OL("仮と本当のアドレスの対応表 `users.csv` を作る。ノートブックでは、次のセルで作る" + CODE('import os; d = "/tmp/sample-fabric-build"\nos.makedirs(d, exist_ok=True)\nopen(d + "/users.csv", "w").write("""placeholder,address\ntanto1@example.com,〈担当者1のアドレス〉\n""")', "s"), "モデル1を送り直す" + CODE('run("cost_model")', "s"), "モデル1のロール「担当者」「経営管理」に、アカウントを割り当てる", "**貼ったノートブックを消してから、** ワークスペースの「閲覧者」にする"), P("仮のアドレスは `tanto1`〜`tanto5`、`bu-tanto`、`yobi1`、`yobi2` の8つです。", "small")),
    BOX("", "変更の表（経営管理の担当者だけ）", OL("「変更の表」を「Share」→「Specific people can Read」で共有する", "SQLデータベースを、「Read」だけで共有する。「Read all data using SQL database」は付けない", "`03_permissions.sql` の3に、アカウントを入れて実行する", "経営管理のアカウントで、直して保存できること、`org_map` が読めないことを確かめる", "終わったら、「終わったら外す」の文を実行し、共有を外す")),
    BOX("", "自社の行だけを直せるようにする", OL("`05_groups.sql` で、アカウントと会社の対応の表を作る", "「Security」→「PowerTable」→「Roles & Policies Security」を開く", "「User Attributes」で、サインインした人の会社を読む設定を作る", "「Policies & Rules」で、差の理由、配賦率、対応表に「自社の行だけUpdate」のルールを作る。KPIには、会社の条件を付けない。ほかの表は「Read」だけにする", "「Roles」と「Item Baseline」に、そのポリシーを付ける"), P("SQLで直接つないだときには、効きません。取り違えを防ぐためのもので、数字を隠す目的には使えません。", "small"))), src=R_P + " の7章、8章、" + R_S + " の9章")

def cell_order():
    d = Draw(816, 420, "貼ったセルの下に、手順を動かすセルが並ぶ", "mint", (.3, .3, .5))
    for i in range(4): d.box(180, 16 + i * 58, 618, 48, "#fff", ASH, 11, 3).text(204, 48 + i * 58, "cell_%02d.txt" % (i + 1), 22, INK)
    d.text(776, 106, "貼ったセル", 22, INK, at="end", dim=True).box(180, 262, 618, 62, "#fff", MINT, 13, 5).text(204, 301, 'run("show")', 24, INK, 700).text(776, 301, "すぐ下のセル", 22, TEAL, 700, "end").text(76, 303, "▷", 29, weight=700, at="middle").text(122, 303, "∨", 29, weight=700, at="middle")
    d.box(180, 342, 618, 62, "#fff", ASH, 13, 3).text(204, 380, 'run("base")', 23, INK).text(776, 380, "続きの手順", 22, INK, at="end", dim=True)
    return d.flow([(138, 262), (138, 18)]).text(70, 100, "貼った\nセルだけ\n動く", 23, weight=700, at="middle").svg()


app("a-notebook", "ノートブックの使い方", COLS("11:10", BOX("", "作って、貼る", OL("作るフォルダーを開いてから、「New item」→「Notebook」を選ぶ。名前（例 `nb_sample_build`）を入れ、「Location」が、開いたフォルダーになっていることを見て「Create」を押す", "「Home」の帯にある言語の一覧で、「PySpark (Python)」を「**Python**」に変える", "始めからある%sの文字を消して、`cell_01.txt` の中身を貼る" % RUN("2行"), "「Shift」＋「Enter」で実行する。次の空のセルができるので、`cell_02.txt` から同じように続ける", "最後に「準備ができました」と出たら、次のセルで `run(\"show\")` を実行する")) +
      BOX("", "使い終わったら、消す", P("PCに作った文字と、貼ったノートブックを消します。文字に、IDが入っているためです。ノートブックは、消した後も、ワークスペースの「Recycle bin」に残ります。")),
      BOX("trap", "セッションが切れたとき", P("使わずに%sたつと切れます。`run(\"show\")` は、次の文字で止まります。" % RUN("20分")) + OUT("File `'(show)'` not found.") + OL("貼ったセルのすぐ下のセルで、▷ の右の「∨」を押す", "「**Run all above this cell**」を選ぶ", "「準備ができました」と出たら、続きの手順に進む") + cell_order() + P("「Run all」は押しません。下のセルの手順まで動きます。"))), src="`docs/build-guide/README.md` の4章")

app("a-pc", "PCから動かすとき", P("{try} 本番で使う前に、練習用のワークスペースで、最後まで通す。先に進めないときは、[ノートブックで動かす方法](#howrun)に切りかえます。"), COLS("12:9", BOX("", "始めに1回だけすること", OL("部品を足す。SQLデータベースにつなぐには、「ODBC Driver 18 for SQL Server」も要る" + CODE("pip install requests azure-identity pyodbc deltalake pyarrow"), "サインインする。ブラウザーで、5分のうちにアカウントを選ぶ。次の4行が出れば終わり" + CODE("python docs/build-guide/steps.py signin") + OUT("fabric OK\npowerbi OK\nonelake OK\nsql OK"), "つながる先を確かめる" + CODE("python docs/build-guide/steps.py show"))),
    BOX("", "ノートブックとの違い", UL("`TENANT`（テナントのID）を使います。先に書きかえます", "記録は `%LOCALAPPDATA%\\sample-fabric-build` にできます。リポジトリには入りません", "`users.csv` も、同じ場所に置きます", "サインインの期限が切れると、止まります。2をもう一度行います")) + BOX("", "AIエージェントに頼むとき", P("GitHub Copilot、Codex、Claude Codeに貼り付けるだけの文（プロンプト）が、リポジトリの `README.md` の「AIエージェントに頼む」にあります。読ませる手順は、`docs/build-guide/agent-guide.md` です。")) + BOX("trap", "組織の決まりを確かめる", P("社外のPCや、条件のついたサインインでは、使えないことがあります。そのときは、ノートブックで動かします。"))), src="`fabric/tools/fabapi.py`、[azure-identity](https://learn.microsoft.com/en-us/python/api/azure-identity/azure.identity.interactivebrowsercredential)")

_cmd = [(2, "つながる先を見る", "show", "fabric/tools/fabapi.py"), (3, "レイクハウスとSQLデータベース", "base", "deploy.py base"), (4, "データを置く", "files", "deploy.py files"), (5, "モデル1", "cost_model", "fabric/planning/build_model.py　→　deploy_model.py"), (6, "計画シート9枚", "plan_sheets", "fabric/planning/reset.py s2"), (7, "部門別コストレポート", "cost_report", "（`steps.py` だけにある）"), (8, "モデル2", "model", "deploy.py model"), (9, "ノートブックと、表", '"notebooks", "tables"', "deploy.py notebooks tables"), (10, "照合とPL、コピー", '"report", "copies"', "deploy.py report copies"), (11, "パイプラインとルール", '"pipeline", "trigger"', "deploy.py pipeline trigger"), (12, "変更の表", "plan", "deploy.py plan"), (13, "Ontology", "ontology", "deploy.py ontology"), (14, "計画シートを戻すノートブック", "reset_notebook", "fabric/planning/reset.py --notebook　（送るところは `steps.py`）"), (15, "終わりの状態／始めの状態", 'end")　run("start', "（`nb_sample_setup` を動かす）")]
def _took(n): return "" if n == 2 else "、".join('<span class="nb">%s</span>' % v(t) for t in took(n)[:2 if n == 15 else 1])   # その行のコマンドの分だけ
app("a-commands", "コマンドの一覧", COLS("30:16", TABLE(["手順", "すること", "ノートブック", "時間の目安", "元のスクリプト"], [['<a href="#s%d">%d</a>' % (n, n), w, "`run(%s)`" % (c if '", "' in c else '"%s"' % c) if n != 15 else '`run("end")`　`run("start")`', _took(n), "`%s`" % s if "（" not in s and "　" not in s else re.sub(r"(fabric/[\w/]+\.py(?: --\w+)?|deploy_model\.py)", r"`\1`", s)] for n, w, c, s in _cmd], "s", [5.9, 22, 23.4, 14.9, 33.8], "nnnll"),
    BOX("", "確かめる", TABLE(None, [["`check.tables()`", "表の行数"], ["`check.start()`", "始めの状態"], ["`check.end()`", "終わりの状態"], ["`check.shown()`", "今の数字を出すだけ"], ["`check.permissions()`", "役割の権限"], ["`check.type2()`", "履歴つきの集計。試して取り消す"], ["`check.together()`", "5組の同時の保存。試して戻す"]], "s", [46, 54])) + BOX("", "時間を測る、ルールを動かす", TABLE(None, [['`measure.files("button")`', "置いてから、8行が出るまで"], ["`measure.edit()`", "直してから、PLに出るまで"], ['`run("trigger_on")`', "ルールを動かす"], ['`run("trigger_off")`', "ルールを止める"]], "s", [56, 44]))), P("`deploy.py` は `fabric/subsidiaries/build/` に、`reset.py` は `fabric/planning/` にあります。PCでは、始めに1回だけ `python docs/build-guide/steps.py signin` を動かし、その後は、`steps.py` の後ろに、かっこの中の名前を並べます。`check.py` と `measure.py` は、`python fabric/subsidiaries/build/check.py tables start` のように動かします。", "small"), src="`docs/build-guide/steps.py`、`fabric/subsidiaries/build/`、`fabric/planning/`")

app("a-trouble", "つまずいたとき", TABLE(["起きること", "わけ", "直し方"], [
    ["「…前に、止めました」と出る", "環境の値が、まだ印のまま", "出た一覧のとおりに、[値を入れる](#values)"], ["`LookupError: folder …` で止まる", "2段のフォルダーがないか、名前が違う", "画面でフォルダーを作る。`FOLDER_PATH` を合わせる"], ["`KeyError: 'model_id'` で止まる", "モデル2より先に、ノートブックを作ろうとした", "手順8を先に行う"], ["`run(\"show\")` が <code>File &#96;'(show)'&#96; not found.</code> で止まる", "使わずに%sたち、セッションが切れた" % RUN("20分"), "[貼ったセルを、もう一度動かす](#a-notebook)"], ["ノートブックが、前の中身のまま", "画面で開いたタブが、自動保存した", "「History」→ いちばん新しい「Saved from Public API」→「Restore」。3分ほど待ってから閉じる"],
    ["計画シートの数字が古い", "開いたままの画面には、すぐに出ない", "画面の下の「Sync」を押す"], ["「Close Period」が、12月にならない", "「Current Month」は、操作した日の月", "「Custom」を選び、「Dec 2026」になったことを見る"], ["パイプラインが始まらない", "右に出た「Pipeline run」で止まっている", "`month` を見て、「OK」を押す"], ["変更の表が空、または前の数字", "画面が、前に読んだ値を覚えている", "いちばん下の「Refresh」を押す"], ["変更の表が「Loading」のまま", "読み込みが止まった。定義の直後なら、見た目の設定が足りない", "ほかのシートを開いて戻る。だめなら読み直す"],
    ["選択肢が切れて押せない", "画面の端に重なっている", "「Search for an option」に、始めの文字を打つ"], ["空のPlanを作る画面で、「Create」が押せない", "名前に、日本語が入っている", "英字、数字、「-」「_」だけにする"], ["`500 … An error has occurred.` で止まる", "Power BIのサーバーの、一時的なエラー", "もう一度動かす。読むだけの問い合わせは、自動でやり直す"], ["`check.start()` や `check.end()` に、`NG` が出る", "値が届くのを、最大%s待っても、合わない行がある" % WAIT, "行の後ろに出る、今の値を見る。`run(\"start\")` か `run(\"end\")` から、やり直す"], ["Ontologyが、数字のない説明を返す", "定義の話と受け取った", "[聞き直しの文](#a-asking)を使う"], ["`Only 20 items can be opened at one time` と出て、開けない", "開いておけるアイテムは、20個まで", "画面の上に並ぶ名前の「×」で、使わないものを閉じる"], ["SQLデータベースにつながらない", "使っていない間、休んでいた", "少し待って、もう一度動かす"], ["「Predict」が押せない", "列の見出しを選んでいる", "合計の行の、2027年1月の空欄を選ぶ"]], "s", [28, 32, 40]), src=R_P + " の2章、" + R_S + " の2章、10章")

app("a-rebuild", "全部消して、作り直すとき", COLS("13:9", TABLE(["順番", "消すもの", "一緒に消えるもの", "ごみ箱に"], [
    ["1", "変更の表、計画シート、レポート3つ", "―", "**入らない**"], ["2", "Ontology", "名前が `ont_sample_mgmt_` で始まるもの", "入る"], ["3", "`act_sample_files`", "―", "**入らない**"], ["4", "パイプライン2つ、ノートブック", "―", "入る"],
    ["5", "コピーのモデル、モデル2、モデル1", "―", "**入らない**"], ["6", "SQLデータベース、レイクハウス", "それぞれのSQL analytics endpoint", "入る"], ["7", "空になったフォルダー2つ", "―", "すぐ消える"]], "s", [7, 30, 42, 21], "c") +
    BOX("", "ノートブックで消す", P("1つ目に、**消すフォルダー**の名前を書いて動かします。2つ目に、消す順にIDを並べます。`SQLEndpoint`、`GraphModel`、`Eventhouse`、`KQLDatabase` は、親と一緒に消えるので、並べません。") + CODE('import fabapi as fa\nfa.FOLDER_PATH = ("〈上のフォルダー〉", "〈消すフォルダー〉")\nfor i in fa.items(): print(i["type"], i["displayName"], i["id"])', "s") + CODE('IDS = "〈消すもののID〉 〈次に消すもののID〉"\nfor x in IDS.split():\n    i = {k["id"]: k for k in fa.items()}[x]\n    fa.call("DELETE", "/workspaces/%s/items/%s" % (fa.WORKSPACE, x))\n    print("消した", i["type"], i["displayName"])', "s")),
    CHECK(TABLE(None, [["消す（APIで%s）" % RUN("18回"), RUN("20〜40秒")], ["[作る](#a-commands)", D(TOTAL)]], "", [34, 66]), title="時間の目安") +
    BOX("", "画面で消す", P("一覧で、名前の右の「…」→「Delete」→ もう一度「Delete」。空のフォルダーは、1回で消えます。")) +
    TRAP("**Planに入れた数字は、戻せません。** 確認の画面に「%s」と出ます" % RUN("This item cannot be recovered."), "`fa.items()` は、`fa.FOLDER_PATH` のフォルダーの中だけを見ます。消し終えたら、作るほうの名前に戻します", "**接続は、消しません。** そのまま使えます", "アイテムのアドレスは、すべて変わります。配ったリンクを直します", "消すのに使うノートブックは、2つのフォルダーの外に作ります", "ごみ箱（Recycle bin）に同じ名前のものが残っていても、作れます", title="気をつけること")), src="`docs/build-guide/README.md` の4章")

app("a-files", "リポジトリの地図", COLS("1:1", TABLE(["場所", "中身"], [["`data/generate/`", "データを作る、検算するスクリプト"], ["`data/tables/`", "取り込む表　%s個" % v(N.tables)], ["`data/raw/`", "元のシステムのファイル（想定）　%s個" % v(N.raw)], ["`data/scene.json`", "正解の数字"], ["`fabric/tools/fabapi.py`", "FabricのAPIを呼ぶ。環境の値を書く"], ["`fabric/planning/`", "モデル1、計画シート、部門別コストレポート、戻す仕組み"], ["`fabric/subsidiaries/build/`", "照合、変更の表、Ontologyを作る、確かめる、測る"], ["`fabric/subsidiaries/sql/`", "SQLデータベースの表と権限"], ["`fabric/subsidiaries/definitions/`", "Fabricに送る定義"], ["`fabric/subsidiaries/eval/`", "Ontologyの練習問題と、聞く道具、採点の道具。`holdout/` は、答えの正しさを測る試験問題"], ["`docs/build-guide/`", "この手順書と、手順を動かす道具。AIエージェント用の手順（`agent-guide.md`）"]], "s", [46, 54]),
    BOX("", "この手順書に載せず、READMEにあるもの", TABLE(None, [["当日の進行役の操作（月の締め、子会社の見直し、統計予測、年次予算）", R_P + " の2章"], ["当日の操作（ファイルを置く、変更の表、登録用のファイル、Ontology）", R_S + " の2章"], ["当日の操作と、画面だけで作る手順を、写真で1つずつ追うもの", "`docs/step-guide/`"], ["画面写真の一覧", R_P + " の10章、" + R_S + " の14章"], ["この作り方にした理由", R_P + " の5章、" + R_S + " の11章"], ["データの列の一覧", "`data/README.md` の3章"], ["進行と、入力する数字", R_D + " の2.5、3章"]], "s", [48, 52])) + P("環境の値を書きかえた後のファイルには、自分のワークスペースのIDや名前が入ります。公開する場所や、別の会社に渡す前に、印に戻します。", "small")), src="`README.md`、`fabric/README.md`")

_w = [("ワークスペース", "Fabricで作ったものを入れる場所。権限も、ここに付ける"), ("容量、CU", "Fabricを動かす計算の力と、その単位"), ("レイクハウス", "ファイルと表を、1か所にためる入れ物"), ("セマンティックモデル", "表のつながりと計算式を決めたもの。レポートや計画シートの数字の元"), ("メジャー", "セマンティックモデルの中の計算式"), ("Direct Lake", "表を写さず、元の場所から直接読む方式"), ("インポート", "表の中身を、モデルに写して持つ方式"), ("ノートブック", "処理をPythonなどで書いて、動かすもの"), ("パイプライン", "処理を、決まった順番で動かすもの"), ("Activator", "合図が来ると動くルールを置くもの"), ("Plan", "計画シートと、PowerTableを持つアイテム"), ("PowerTable", "データベースの表を、画面で直すもの。この環境では「変更の表」")]
_w2 = [("Planner、Stakeholder", "Planの使い方の区分。設計する人と、入力や承認をする人"), ("ロール", "見える範囲を決める役割"), ("OneLake", "Fabricのデータの置き場所。どのアイテムのデータも、ここに入る"), ("接続", "誰の権限でデータベースに読み書きするかの設定"), ("Type 2", "直す前の行を残し、いつからいつまで有効かを持つ形"), ("Ontology", "業務の言葉と関係、データの場所を、1か所で決めるもの"), ("要素、項目、関係", "Entity type、Property、Relationship type。業務のもの、その情報、つながり"), ("連結会計", "海外子会社の数字を登録する会計システム。その数字を指すこともある"), ("間接部門、直接部門", "管理と支援の部門と、お客様を担当する部門"), ("見込み、最終見込み", "見込みと、最後の見込み"), ("FY27", "2026年4月から2027年3月。SAPでは2026年度"), ("KPI、FTE", "業績を見るための数字と、人数の数え方（働く時間で換算した人数）")]
app("a-words", "言葉の説明", COLS("1:1", TABLE(None, [["**%s**" % a, b] for a, b in _w], "s", [32, 68]), TABLE(None, [["**%s**" % a, b] for a, b in _w2], "s", [32, 68])))

L = "https://learn.microsoft.com/en-us/"
app("a-links", "公式の説明と、アイコンの利用条件", COLS("1:1", TABLE(["計画シートと変更の表", "リンク"], [[t, "[%s](%s%s)" % (n, L, u)] for t, n, u in (("前提条件", "Planの前提条件", "fabric/iq/plan/overview-prerequisites"), ("費用", "課金と容量", "fabric/iq/plan/resources/billing-fabric-plan"), ("区分", "PlannerとStakeholder", "fabric/iq/plan/resources/user-sessions-planning"), ("保存先", "OneLakeに保存する設定", "fabric/iq/plan/onelake-enablement-tenant-setting"), ("見える範囲", "行ごとの制限", "fabric/iq/plan/core-capabilities/how-to-configure-row-level-security"), ("シートのつなぎ", "Connected planning", "fabric/iq/plan/infobridge-concept-connected-planning"), ("移す", "PlanのCI/CD", "fabric/iq/plan/resources/cicd-planning"), ("PowerTable", "始め方", "fabric/iq/plan/planning-tutorial/powertable/tutorial-7-get-started-with-powertable"), ("共有", "PowerTableの個別の共有", "fabric/iq/plan/powertable-how-to-share-with-users-outside-workspace"), ("履歴つき", "Type 2の作り方", "fabric/iq/plan/powertable-how-to-create-slowly-changing-dimension"))], "s", [28, 72]),
    TABLE(["Ontology、ほか", "リンク"], [[t, "[%s](%s%s)" % (n, L, u)] for t, n, u in (("Ontology", "Ontologyとは", "fabric/iq/ontology/overview"), ("エージェント", "使い方", "fabric/iq/ontology/how-to-use-ontology-agent"), ("困ったとき", "対処方法", "fabric/iq/ontology/resources-troubleshooting"), ("Direct Lake", "説明", "fabric/fundamentals/direct-lake-overview"), ("SQLデータベース", "権限", "fabric/database/sql/authorization"), ("API", "FabricのREST API", "rest/api/fabric/articles/"))], "s", [28, 72]) +
    BOX("", "アイコンとロゴ", P("製品のアイコンは、Microsoftが公開しているもの（[Fabricのアイコン](%sfabric/fundamentals/icons)）です。構成図、教材、文書で使うことが認められています。切り抜く、回す、形を変えることはできません。近くに名前を書きます。" % L), P("MicrosoftとFabricのロゴは、Microsoftの商標です。使うときは、Microsoftの[商標のガイドライン](https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks)に従います。"))), P("リンク先は、2026年12月時点のものです。この手順書は、開くだけなら外のページを読みません。リンクを押したときだけ、外のページが開きます。", "small"))
