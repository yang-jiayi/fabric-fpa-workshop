# -*- coding: utf-8 -*-
"""Write the TMDL files of the ontology ont_sample_mgmt (session 5).

usage: python fabric/subsidiaries/build/ontology_def.py
Every entity reads one table of the schema "onto" in the lakehouse. Names of tables and columns are English, amounts are Double.
Entity, property and relationship names are Japanese, because the audience sees them; the agent also gets synonyms and descriptions.
"""
import csv, json, os, shutil

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "definitions", "ont_sample_mgmt.Ontology")
T, N, D = "string", "double", "dateTime"
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "tables")


def org_names():
    """Names of the organisations by type, and the names that the reorganisation adds. Read from data/, so the text follows the data."""
    read = lambda n: list(csv.DictReader(open(os.path.join(DATA, n), encoding="utf-8-sig")))
    org = read("dim_org.csv"); now = {o["org_name"] for o in org}
    return {k: "、".join(o["org_name"] for o in org if o["org_type"] == k) for k in ("間接", "直接", "拠点", "子会社")} | {"new": "、".join(dict.fromkeys(c["new_org_name"] for c in read("org_change.csv") if c["new_org_name"] not in now))}


def account_names():
    read = lambda n: list(csv.DictReader(open(os.path.join(DATA, n), encoding="utf-8-sig")))
    sub = read("dim_sub_account.csv"); group = {k: "、".join(a["account_name"] for a in sub if a["account_group"] == k) for k in ("売上", "直接費", "共通費")}
    return group | {"home": "、".join(a["account_name"] for a in read("dim_account.csv"))}


def report_names():
    return "、".join(r["report_name"] for r in csv.DictReader(open(os.path.join(DATA, "dim_report.csv"), encoding="utf-8-sig")))


ORG, ACCOUNT, REPORT = org_names(), account_names(), report_names()

# How the texts are written (they decide how well the agent answers, see eval/):
# - an entity says what one row is, which periods and organisations it covers, what it does not have, and which rows must not be added up
# - a property lists the values it can have
# - words of the audience that differ from the data are in the synonyms and in the rule "言葉の読みかえ"
# - names that look like a kind of work (人事, 採用) are listed as names of departments, in the description and in the synonyms of 組織, or the agent looks for them in the model and not in the data
# - a question that needs several tables ("what has to be changed") has a table of its own, org_item. Texts alone do not make the agent search all of them every time
# - where the rows need counting and joining before they are an answer, the text gives the form of the query (ITEMS). With the plain rows, the agent splits them by department, leaves out the counts, or drops a name
# - names that have to be copied exactly are listed where they are copied (item_name), or the agent makes up names that look alike. Not in the text of 帳票: there the agent judges by the names which departments a report shows
# - what goes for several entities is a rule. No answers and nothing that helps only one question
# - a synonym in everyday use pulls every question with that word to its entity. 影響 alone takes questions about staff, contracts and rates away from the reasons; 組織変更の影響 does not. A rule needs its condition too (組織の統合、分割、名称変更について、…)
# - what happened in the business (検収、雇用、賞与、換算) is only in the text of the reasons, often in other words than the question. EVENT reads all the rows; a condition with the words of the question finds one of two rows, or none
# - the agent decides first whether a question is about the data or about the model. Say "データの質問である" for the forms of question that it mistakes (AとBを統合すると、どこを直しますか)
# - for that decision it reads the list of entities first, so the first sentence of a description has to say what the table is about (仕事の出来事の影響の記録). "There is no item for it" in the text makes it answer that the ontology does not have it
SUM = "売上の科目、費用の科目、営業利益の行が混ざっているので、全部の行を足した金額には意味がない。計算も、答えもしない。売上を聞かれたら、科目の「科目の区分」が売上の行だけを足す。直接費、共通費も、その区分の行だけを足す。会社全体のもうけは、営業利益の1行（科目コードOP）をそのまま使う。順位や比較は、名前と金額の表で書く。グラフは、「グラフで見せて」と頼まれたときだけ使う。"
ITEMS = "SELECT item_type, COUNT(*) AS 数, STRING_AGG(item_name, '、') AS 名前 FROM (SELECT DISTINCT item_type, item_name FROM onto.org_item WHERE org_name IN ('A', 'B')) AS t GROUP BY item_type"
EVENT = "SELECT org_name, account_name, estimate_mil_jpy, registered_mil_jpy, diff_mil_jpy, reason, recorded_by, recorded_on FROM onto.diff_reason"
LATER = "2027年4月1日にできる新しい組織（" + ORG["new"] + "）の行は、まだない。新しい組織の金額を聞かれたら、「データにありません」で終わらせず、組織変更で元の組織を調べ、元の組織の金額に「引き継ぐ割合」を掛けて足した金額を答える。答えには、元の組織の名前と、計算の式を書く（例 ○○の○百万円 × 引き継ぐ割合 ○ ＝ ○百万円）。"
FOUR = "海外子会社は、マレーシア社、タイ社、インドネシア社、ベトナム社の4社だけ。フィリピン社の数字は、まだない。"
# entity: (table, key, description, synonyms, [(property, column, type, description, synonyms)])
ENTITIES = {
    "組織": ("org", "組織コード", "会社の組織の一覧。1行が1つの組織。ここにある組織の統合、分割、名前の変更で、どこを直すか、という質問は、Ontologyの構造や、データの直し方の質問ではなく、データの質問である。必ず先に、その組織の名前で「組織変更で直すもの」を検索し、見つかった金額、人数、名前で答える。国内の管理部門（間接部門）は、" + ORG["間接"] + "。国内のBU（直接部門）は、" + ORG["直接"] + "。拠点は、" + ORG["拠点"] + "。海外子会社は、" + ORG["子会社"] + "（フィリピン社は、2027年1月1日から）。2027年4月1日の組織変更で、新しく、" + ORG["new"] + "ができる。新しい部門に、どの部門が入るか、どの部門から分かれるかは、ここではなく、組織変更の元の組織名で調べる。人事、採用、総務のように、仕事の種類にも見える言葉も、ここでは部門の名前である。質問の呼び方が一覧の名前と違うときは、ルール「言葉の読みかえ」で、どの組織かを決めてから探す。社員の人数は、持っていない。", ["部門", "部署", "拠点", "支社", "子会社", "会社", "Organization"] + [n for k in ORG.values() for n in k.split("、")], [
        ("組織コード", "org_id", T, "組織の番号。例 HQ05、SB02", []), ("組織名", "org_name", T, "例 採用、人材開発、タイ社。「・」や空白が入る名前がある（法務・コンプライアンス、データ・AI BU）。「・」や空白なしで聞かれても、同じ組織とみなす", ["部門名", "部署名", "会社名"]), ("組織の種類", "org_type", T, "間接（国内の管理部門）、直接（国内のBU）、拠点、子会社のどれか", []), ("有効な期間の始め", "valid_from", D, "この日から使う", []), ("有効な期間の終わり", "valid_to", D, "この日まで使う。9999年12月31日は、期限なし", [])]),
    "組織変更": ("org_change", "組織変更の番号", "組織の統合、分割、名称変更の予定。予定は、2027年4月1日の変更だけで、すべてここに登録してある。1行が、元の組織1つと新しい組織1つの組み合わせなので、1つの変更が2行になることがある。変更の件数は、種類ごとに数えるときも、行の数ではなく、「変更のまとまり」を重ねずに数える。新しい組織が、どの組織からできるかも、ここで探す。ここに出てこない組織は、変更の対象ではない。どこを直すか、何に影響するかを聞かれたら、ここの行だけで答えず、元の組織の名前で「組織変更で直すもの」を検索して答える。変更の理由や、費用がいくら減るか、増えるかは、持っていない。引き継ぐ割合は、元の組織の金額を、新しい組織に割り振る割合で、費用の増減を表すものではない。", ["統合", "分割", "名称変更", "組織再編", "合併", "Reorganization"], [
        ("組織変更の番号", "org_change_id", T, "1行に1つの番号", []), ("変更のまとまり", "change_id", T, "同じ変更には同じ番号が付く。例 CH01は、採用と人材開発の統合", []), ("変更の種類", "change_type", T, "統合、分割、名称変更のどれか。種類ごとの件数は、行の数ではなく、変更のまとまりを重ねずに数える", []), ("元の組織コード", "old_org_id", T, "変更前の組織", []), ("元の組織名", "old_org_name", T, "変更前の組織の名前", []),
        ("新しい組織コード", "new_org_id", T, "変更後の組織", []), ("新しい組織名", "new_org_name", T, "変更後の組織の名前。元の組織名と同じ行は、分割のあとも同じ名前で残る部門である。新しくできる部門を聞かれたら、この行は入れない", []), ("引き継ぐ割合", "ratio", N, "元の組織の数字のうち、新しい組織に引き継ぐ割合。1は全部", []), ("変更する日", "effective_date", D, "組織が変わる日", ["適用日"])]),
    "組織変更で直すもの": ("org_item", "直すものの番号", "組織の統合、分割、名称変更のときに、直す必要があるものの一覧。「AとBを統合すると、どこを直す必要がありますか」「Aを分けると、何に影響しますか」「Aの名前が変わると、何を直せばいいですか」「もしAとBを一緒にしたら、どこを直しますか」「Aを2つに分けるとしたら、直すものは何ですか」のような質問は、どれも、データの質問である。必ず先に、ここを、質問に出てきた元の組織（AとB）の名前で検索する。1行が、1つの組織の、1つの直すもの。種類は、来年度の予算、今年度の見込み、担当者、帳票、見える範囲の5つ。組織の形が変わらないこと（雇用、契約、計算のしかたなど）を変えた影響は、ここにはないので、差の理由の「理由」で探す。検索は、次の形にする： " + ITEMS + " （AとBは、元の組織の名前。1つだけなら1つにする。改行を入れず、1行で書く）。これで、元の組織を合わせた、種類ごとの数と名前になる。行をそのまま取り出して、あとで自分で数えることは、数や名前をまちがえるので、しない。組織名は条件にだけ使い、SELECTに入れない。答えは、その数と名前をそのまま使い、AとBを合わせた1つの一覧にする。AとBに分けた2つの一覧にするのは、間違いである。種類ごとに次の形で書いて、○を全部埋める。数は、見出しに必ず入れる。来年度の予算：A ○百万円、B ○百万円。今年度の見込み：A ○百万円、B ○百万円。担当者（○人）：名前。帳票（○種類）：名前。見える範囲（○人）：名前。行がない種類は、「登録がありません」と書く。予定に登録がない組み合わせでも、新しい組織の名前や分け方が決まっていなくても、名前が変わるだけでも、元の組織の名前で検索すれば答えられる。新しい組織の行は、まだない。金額の合計や比較を聞かれたときは、ここではなく、来年度の予算と見込みを使う。", ["直すもの", "直すところ", "直す場所", "組織変更の影響", "組織変更の影響範囲", "Reorganization impact"], [
        ("直すものの番号", "item_id", T, "1行に1つの番号", []), ("組織コード", "org_id", T, "元の組織", []), ("組織名", "org_name", T, "元の組織の名前。検索の条件に使う", []), ("直すものの種類", "item_type", T, "来年度の予算、今年度の見込み、担当者、帳票、見える範囲のどれか", ["種類"]), ("直すもの", "item_name", T, "担当者と見える範囲は、人の名前。帳票は、帳票の名前（" + REPORT + "のどれか）。予算と見込みは、組織の名前と金額（例 ○○ 1,234.0百万円）。答えには、この文字をそのまま写す", [])]),
    "科目": ("account", "科目コード", "海外子会社のPLの科目と、国内の費用の科目の一覧。1行が1つの科目。海外子会社の科目は、「科目の区分」で分かれる。売上は、" + ACCOUNT["売上"] + "。直接費は、" + ACCOUNT["直接費"] + "。共通費は、" + ACCOUNT["共通費"] + "。ほかに、営業利益がある。金額は、見込みと連結会計の数字にある。国内の費用の科目は、" + ACCOUNT["home"] + "。国内の科目は名前だけで、科目別の金額は、どこにもない。科目より細かい内訳も、どこにもない。ただし、見込みと連結会計の差の原因や理由を聞かれたときは、賞与や旅費のように、科目の名前にもある言葉でも、科目のことだと思わず、先に、差の理由の「理由」か「理由の種類」に、その言葉を含む行を検索する。", ["勘定科目", "費目", "Account"], [("科目コード", "account_id", T, "例 S01、OP", []), ("科目名", "account_name", T, "例 コンサルティング売上、営業利益", []), ("科目の区分", "account_group", T, "海外子会社の科目では、売上、直接費、共通費、営業利益のどれか。金額を合計するときは、この区分で絞る", ["区分"]), ("使う場所", "used_by", T, "海外子会社か国内", [])]),
    "見込み": ("estimate", "見込みの番号", "着地の見込み。まだ確定していない金額で、実績ではない。実績、連結会計、実績PLの金額を聞かれたら、ここではなく、連結会計の数字を使う。1行が、1つの組織、1つの期間、1つの科目の金額（百万円）。海外子会社の見込みは、期間が2026-12の行だけで、科目別にある。FY27の行はない。国内の間接部門の見込みは、期間がFY27の行だけで、費用の合計が1行ある。月ごとの行はない。" + FOUR + "ほかの月や年度、直接部門のBU、拠点、国内の科目別の内訳は、持っていない。" + LATER + "海外子会社の行には、" + SUM, ["最終見込み", "Forecast", "着地見込み", "着地", "今年度の見込み"], [
        ("見込みの番号", "estimate_id", T, "1行に1つの番号", []), ("組織コード", "org_id", T, "見込みを持つ組織", []), ("組織名", "org_name", T, "見込みを持つ組織の名前", []), ("期間", "period", T, "海外子会社の行は、2026-12（2026年12月）。国内の間接部門の行は、FY27（今年度。2026年4月から2027年3月）", ["月", "年度"]), ("科目コード", "account_id", T, "TOTALは費用の合計、OPは営業利益", []), ("科目名", "account_name", T, "科目の名前", []), ("見込みの金額", "amount_mil_jpy", N, "見込みの金額。実績ではない。百万円", ["金額"])]),
    "連結会計の数字": ("registered", "登録の番号", "海外子会社の実績。連結会計システムに登録した、2026年12月の金額である。実績、連結会計、実績PLの金額を聞かれたら、見込みではなく、必ずここを使う。1行が、1つの子会社、1つの科目の金額（百万円、期中平均レートで換算）。" + FOUR + "ほかの月、国内の実績、換算レートの数字は、持っていない。登録のしかたや、その額にした事情は、ここではなく、差の理由の「理由」に書いてある。「○月に決まった額で登録した」の○月は、ここの「月」ではなく、出来事の月である。" + SUM, ["連結会計", "実績", "実績PL"], [
        ("登録の番号", "registered_id", T, "1行に1つの番号", []), ("組織コード", "org_id", T, "登録した子会社", []), ("組織名", "org_name", T, "登録した子会社の名前", []), ("月", "month", T, "2026-12（2026年12月）だけ", []), ("科目コード", "account_id", T, "OPは営業利益", []), ("科目名", "account_name", T, "科目の名前", []), ("登録した金額", "amount_mil_jpy", N, "実績の金額。百万円", ["金額", "実績の金額", "連結会計の金額"])]),
    "差の理由": ("diff_reason", "理由の番号", "仕事の出来事（検収のずれ、賞与、雇用や契約の変更、科目の振り替え、換算など）の影響の記録。どの出来事が、どの子会社の、どの科目の、見込みと連結会計の数字を、いくら違わせたかを、担当者が「理由」に書いたもの。差が、プラスでもマイナスでも1百万円以上の行だけがある。1行が、1つの子会社、1つの科目。差は、見込みから連結会計の数字を引いた金額（百万円）で、マイナスは、連結会計のほうが大きいという意味。なぜ違うか、なぜ合わないかを聞かれたら、ここの行だけで答える。「○○を変えた影響は、どこに出ていますか」「○○のせいで、どの数字が変わりましたか」「○○を改めると、どの会社の数字が動きますか」「○○は、○○にも響いていますか」「○○は、○○に影響していますか」のような、仕事の出来事の影響の質問は、はい・いいえで答える形でも、どれも、データの質問である。聞かれた科目の行がここにないときは、見込みと連結会計の数字で、その科目の差を計算して答える。出来事は、「理由」の文の中にあり、言い方は、質問の言葉と違うことがあるので、検索は、条件を付けずに、次の形にする： " + EVENT + " （改行を入れず、1行で書く）。「理由」を全部読み、その出来事を書いた行を全部選んで、会社、科目、差の金額、理由を答える。1つの出来事が、いくつもの科目に出ることがあるので、1行だけで終わりにしない。ただし、組織の統合、分割、名称変更の影響は、ここではなく、「組織変更で直すもの」で答える。答えは、行ごとに次の形で書いて、○を全部埋める。見込み ○百万円、連結会計 ○百万円、差 ○百万円。理由：○。記録：○年○月○日、○（記録した人）。会社だけを聞かれたら、その会社の行を全部答える。差が1百万円より小さい行は、ここにはない。4社の差の合計、全部の科目の比較、小さい差、ここに行がない科目への影響、「数字が違う行」や「差がある行」の数を聞かれたときだけ、見込みと連結会計の数字を、組織コードと科目コードで結び付けて引く。数字が違う行の数は、1百万円より小さい差の行も入れて数え、「○行。うち1百万円以上は○行」と書く。差の一覧、順位、内訳は、文字の表で、1行ずつ、会社、科目、差の金額を書く。種類ごとの件数だけを、内訳にしない。件数を聞かれたときも、数を本文に書く。グラフは、「グラフで見せて」と頼まれたときだけ使う。", ["差異の理由", "差異", "ズレ", "ギャップ", "原因", "なぜ違うか", "Variance reason"], [
        ("理由の番号", "reason_id", T, "1行に1つの番号", []), ("組織コード", "org_id", T, "差が出た子会社", []), ("組織名", "org_name", T, "差が出た子会社の名前", []), ("月", "month", T, "2026-12（2026年12月）だけ", []), ("科目コード", "account_id", T, "差が出た科目", []), ("科目名", "account_name", T, "差が出た科目の名前", []), ("見込みの番号", "estimate_id", T, "比べた見込み", []), ("登録の番号", "registered_id", T, "比べた連結会計の数字", []),
        ("見込みの金額", "estimate_mil_jpy", N, "百万円", []), ("連結会計の金額", "registered_mil_jpy", N, "百万円", []), ("差の金額", "diff_mil_jpy", N, "見込みから連結会計の数字を引いた金額。百万円。プラスもマイナスもある。差の大きさで絞る、並べる、数えるときは、絶対値を使う", ["差", "差異", "差額"]), ("理由", "reason", T, "担当者が書いた理由。出来事が起きた月や、額が決まった月も、この文の中に書いてある（記録した日とは別）。探すときは、「1月」のような月の言葉ではなく、出来事の言葉（検収、賞与、確定、振り替え、換算など）を使う。月の言葉で探すと、違う出来事の行も混ざる", []), ("理由の種類", "reason_type", T, "検収の時期のずれ、賞与引当の見積もり違い、科目の違い、換算レートの種類の違い、その他", []), ("記録した人の番号", "person_id", T, "理由を記録した担当者", []), ("記録した人", "recorded_by", T, "理由を記録した担当者の立場。名前は、記録した人の番号で、担当者から探す", []), ("記録した日", "recorded_on", D, "理由を記録した日。すべて2027年1月の日付で、時刻はない。「1月5日」のように年がない日付は、2026年ではなく、2027年で探す。この日で絞るのは、「いつ記録したか」「○日に書いた理由」のように、記録のことを聞かれたときだけ。「1月に起きた○○」「1月に決まった○○」の1月は、出来事の月で、この日ではない。項目「理由」の文から、その出来事の言葉で探す", [])]),
    "来年度の予算": ("next_budget", "予算の番号", "国内の間接部門の、来年度（FY28。2027年4月から2028年3月）の費用の予算。1行が1部門の総額（百万円）。最終レビュー後の金額。科目別の内訳、今年度の予算、直接部門のBU、拠点、海外子会社の予算、承認が済んだかどうかは、持っていない。" + LATER + "順位や比較は、名前と金額の表で書く。グラフは、「グラフで見せて」と頼まれたときだけ使う。", ["FY28の予算", "次年度の予算", "来期の予算", "Budget"], [("予算の番号", "budget_id", T, "1行に1つの番号", []), ("組織コード", "org_id", T, "予算を持つ部門", []), ("組織名", "org_name", T, "予算を持つ部門の名前", []), ("年度", "fiscal_year", T, "FY28だけ", []), ("予算の金額", "amount_mil_jpy", N, "百万円", ["金額"])]),
    "担当者": ("person", "担当者の番号", "数字の入力、承認、確認をする人と、経営管理の責任者の一覧。1行が1人。社員の名簿ではないので、従業員の数や部門の人数には使わない。担当の割り当てがない人もいるので、人を名前や立場で探すときは、担当の割り当てではなく、ここを探す。", ["人", "責任者", "Person"], [("担当者の番号", "person_id", T, "1人に1つの番号", []), ("名前", "person_name", T, "架空の名前。姓と名の間に空白がある。例 佐藤 彩。空白なしや、姓だけで聞かれても、同じ人を探す", []), ("立場", "title", T, "例 採用の担当者、採用の部門長、タイ社の経理担当、経営管理担当（間接部門）、経営管理の責任者", ["役職", "肩書き"]), ("所属コード", "org_id", T, "所属する組織", []), ("所属", "org_name", T, "所属する組織の名前", [])]),
    "担当の割り当て": ("assignment", "割り当ての番号", "どの組織の数字を、だれが入力、承認、確認するか。その人に見える範囲も持つ。1行が、1つの組織と1人の組み合わせ。1人が多くの組織を確認することがあるので、人数は、同じ人を重ねずに数える。その役割の行がない組織には、その役割の人はいない。", ["役割", "入力する人", "承認する人", "確認する人", "見える範囲"], [
        ("割り当ての番号", "assignment_id", T, "1行に1つの番号", []), ("組織コード", "org_id", T, "担当する組織", []), ("組織名", "org_name", T, "担当する組織の名前", []), ("担当者の番号", "person_id", T, "担当する人", []), ("名前", "person_name", T, "担当する人の名前。姓と名の間に空白がある。空白なしや、姓だけで聞かれても、同じ人を探す", []), ("立場", "person_title", T, "例 採用の部門長", []), ("役割", "role", T, "入力、承認、確認のどれか。承認は部門長、確認は経営管理の担当者", []), ("見える範囲", "view_scope", T, "自部門だけ、または、担当する全部門（その人に割り当てられた組織だけ）", ["閲覧範囲", "アクセス権"])]),
    "帳票": ("report", "帳票の番号", "会議や管理で使う資料の一覧。1行が1つの帳票。どの組織の数字が載るか、載らないかは、帳票の名前を見ても分からない。必ず、関係「組織が載る帳票」（onto.org_report。1行が、1つの帳票と、そこに載る1つの組織）を検索して答える。ある組織が載らない帳票は、帳票の一覧から、その組織が載る帳票を除いて探す。", ["レポート", "資料", "Report"], [("帳票の番号", "report_id", T, "帳票1つに1つの番号", []), ("帳票名", "report_name", T, "例 部門別コストレポート。答えには、この文字をそのまま写す", [])]),
}
# table that only links two entities (many to many)
LINK = ("org_report", ["org_report_id", "org_id", "org_name", "report_id", "report_name"])
# relationship: (from entity, to entity, description, from table, from column, to table, to column)
RELATIONS = {
    "見込みを持つ組織": ("見込み", "組織", "この見込みは、どの組織のものか", "estimate", "org_id", "org", "org_id"), "見込みの科目": ("見込み", "科目", "この見込みは、どの科目か", "estimate", "account_id", "account", "account_id"),
    "登録した子会社": ("連結会計の数字", "組織", "この数字を登録した子会社", "registered", "org_id", "org", "org_id"), "登録した科目": ("連結会計の数字", "科目", "この数字の科目", "registered", "account_id", "account", "account_id"),
    "理由が説明する見込み": ("差の理由", "見込み", "この理由は、どの見込みとの差を説明するか", "diff_reason", "estimate_id", "estimate", "estimate_id"), "理由が説明する連結会計の数字": ("差の理由", "連結会計の数字", "この理由は、どの連結会計の数字との差を説明するか", "diff_reason", "registered_id", "registered", "registered_id"), "理由を記録した担当者": ("差の理由", "担当者", "この理由を記録した人", "diff_reason", "person_id", "person", "person_id"),
    "変更前の組織": ("組織変更", "組織", "統合や分割をする前の組織", "org_change", "old_org_id", "org", "org_id"), "変更後の組織": ("組織変更", "組織", "統合や分割をした後の組織", "org_change", "new_org_id", "org", "org_id"), "予算を持つ部門": ("来年度の予算", "組織", "この予算を持つ部門", "next_budget", "org_id", "org", "org_id"),
    "割り当てられた組織": ("担当の割り当て", "組織", "担当する組織", "assignment", "org_id", "org", "org_id"), "割り当てられた担当者": ("担当の割り当て", "担当者", "担当する人", "assignment", "person_id", "person", "person_id"),
    "直すものを持つ組織": ("組織変更で直すもの", "組織", "この直すものは、どの組織のものか", "org_item", "org_id", "org", "org_id"),
}
RULES = {
    "差の理由の答え方": ("見込みと連結会計の数字が違う理由を聞かれたら、差の理由を、組織名、月、科目名で探す。検収、賞与、雇用、契約、振り替え、換算のような、仕事の出来事の影響を聞かれたら、必ず、差の理由の要素の説明にあるSQLの形で、全部の行の「理由」を取り出して読み、その出来事を書いた行を全部使って答える。「響いていますか」「影響していますか」のように、はい・いいえで聞かれたときも、同じである。出来事は書いてあるが、聞かれた科目の行がないときは、「判断できない」で終わらせず、その会社のその科目（「売上」のような区分なら、区分の合計）の、見込みと連結会計の数字を引いて、差を答える（差が0なら、「影響は出ていません」と書く）。影響が「どこに」出ているかは、どの会社の、どの科目に、いくら出ているか、という意味である。検索せずに、見る場所だけを答えるのは、間違いである。答えには、見込みの金額、連結会計の金額、差の金額（見込みから連結会計を引いた百万円）、理由、記録した人、記録した日を、すべて入れる。理由を書いて、だれがいつ記録したかを書かないのは、間違いである。一部を省いて「必要なら出します」とは書かない。会社だけを聞かれたら、その会社の行を全部答える。何件あるかと一緒に、内訳や、どの会社のどの科目かを聞かれたら、件数の後に、1行ずつ、会社、科目、差の金額を書く。種類ごとの件数だけを、内訳にしない。どちらが大きいかは、「連結会計のほうが○百万円大きい」のように書く。売上、費用、営業利益は種類が違い、営業利益の差は、売上や費用の差を写したものなので、理由の行の差を足した合計は書かない（同じ差を2回数えてしまう）。誰が記録したかを聞かれたら、名前と立場を答える。差の理由に行がないときは、見込みと連結会計の数字から差を計算して答え、「差が1百万円より小さいので、理由の記録はありません」のように書く。記録はあるが空欄だ、とは書かない。", ["差の理由", "見込み", "連結会計の数字", "担当者"]),
    "直すものの答え方": ("組織の統合、分割、名称変更について、「どこを直すか」「何を直せばいいか」「何に影響するか」と聞かれたら、必ず「組織変更で直すもの」を、質問に出てきた元の組織の名前で検索し、種類ごとに、数と名前を全部答える。検索は、この要素の説明にあるSQLの形（種類ごとに、重ねずに数え、名前を1つにつなぐ）を、そのまま使う。行を全部取り出して、自分で数えることは、しない。直す場所の種類や、データの直し方だけを答えるのは、間違いである。元の組織が2つあるときも、組織に分けた2つの一覧にせず、合わせた1つの一覧にする（分けると、同じ帳票を2回数えてしまう）。見出しに数を入れた「担当者（○人）」「帳票（○種類）」「見える範囲（○人）」の下に、名前を全部書く。名前だけを並べて、数を書かないのは、間違いである。同じ名前は1つと数える。来年度の予算と今年度の見込みは、元の組織ごとの金額を書き、合計だけにしない。名前は、検索の結果をそのまま写し、似た名前に作りかえない。行がない種類は、「登録がありません」と書く。確認の人は、組織が変わっても同じなので、直すものに入れない。予定があるかどうかと、新しい組織の名前は、組織変更で調べ、登録がない組み合わせなら、そのことを書く。新しい組織の名前だけを聞かれたら、組織変更で元の組織を調べてから検索する。統合は、「AとBが、Cになる」のように書く。帳票だけ、予算だけのように、一部を聞かれたときは、その部分だけを答える。", ["組織変更で直すもの", "組織変更", "組織", "来年度の予算", "見込み", "担当の割り当て", "帳票"]),
    "質問の受け取り方": ("質問するのは、経営管理の担当者である。どの質問も、Ontologyの説明や改善の依頼ではなく、業務のデータを検索する依頼として受け取り、必ずデータを検索してから答える。検索するのは、ontoの表（それぞれの要素のもとの表）だけにする。ほかの表には、現地通貨の金額や、作業の途中の数字が入っているので、使わない。「件数は聞かれていない」「一般的な質問だ」「まだ予定にない仮の話だ」と思っても、検索を省かない。「どこを直すか」「何を直せばいいか」は、直す必要がある金額、人、帳票を、「組織変更で直すもの」から挙げてほしい、という意味である。検索せずに、直す場所の種類や手順だけを答えるのは、間違いである。答えには、金額（百万円）、人数、名前、日付を入れ、質問と同じ言葉で書く。データが持っていない項目を聞かれたときは、ルール「データにないとき」のとおりに答え、要素や項目を足す提案はしない。使う道具は、データの検索（query）である。Ontologyの検証（validation）や、修正案（draft）は、Ontologyを編集したいと頼まれたときだけ使う。", ["組織", "組織変更", "組織変更で直すもの", "見込み", "連結会計の数字", "差の理由", "来年度の予算", "担当者", "担当の割り当て", "帳票", "科目"]),
    "言葉の読みかえ": ("質問の言葉は、次のように読みかえてから検索する。年度：来年度、来期、次年度はFY28。今年度、今期はFY27。数字：最終見込み、Forecast、着地は、見込み。実績、連結会計、実績PLは、連結会計の数字。部門：経企は経営企画。財務、経理は財務経理。HR、人事部は人事。リクルーティングは採用。人材育成、教育、研修は人材開発。法務、コンプラは法務・コンプライアンス。情シス、情報システム、IT部門は社内IT。セキュリティは情報セキュリティ。総務、施設管理は総務・ファシリティ。マーケ、広報、PRはマーケティング・広報。調達、購買は調達・パートナー管理。会社は、国の名前だけで聞かれることがある。例えば、タイはタイ社。部やBUを付けた呼び方、付けない呼び方、「・」や空白を省いた呼び方も、同じ組織とみなす。人の名前は、空白なしや姓だけで聞かれることがある。期間を言われないとき：海外子会社のことなら、見込みも実績も、2026年12月で探す。国内の間接部門のことなら、見込みは今年度（FY27）、予算は来年度（FY28）で探す。答えには、その期間を書く。読みかえたときは、どの組織の数字かを、一覧の名前で答えに書く。候補が2つ以上あって決められないときは、候補を示して聞く。", ["組織", "見込み", "連結会計の数字", "来年度の予算"]),
    "合計と計算": ("金額を合計するときは、種類の違う行を混ぜない。見込みと連結会計の数字では、売上、直接費、共通費、営業利益のどれを聞かれたかを決めて、科目の「科目の区分」で絞ってから足す。売上を聞かれて、費用や営業利益まで足さない。売上と費用と営業利益を全部足した金額は、意味がないので出さない。4社の差の合計は、差の理由の行だけを足さず、見込みと連結会計の数字を結び付けて計算する。差の大きさで絞る、並べる、数えるときは、プラスとマイナスの両方を含める。合計、差、増減、割合は、検索した数字から計算してよい。そのときは、元の数字も書く。人、組織、帳票、変更を数えるときは、同じものを重ねずに数える。", ["見込み", "連結会計の数字", "科目", "来年度の予算"]),
    "答えの書き方": ("経営管理では、答えの数字を資料に写して使う。数字は、1,234百万円、45件のように、算用数字で本文に書く。順位、一覧、比較、内訳、種類ごとの件数を聞かれたら、当てはまる行を全部、名前と数字の表か箇条書きで書く。グラフ（chart）は、「グラフで見せて」と頼まれたときだけ使う。グラフの中の数字は、読む人には見えないので、使うときも、名前と金額を本文に書く。最後の順位と同じ大きさの行がほかにもあるときは、それも書く。日付は「2027年1月8日」のように書き、時刻やUTCは付けない。検索で確かめていないこと、重なりや原因の推測、聞かれていない説明は、付け足さない。要素の説明やルールの文は、引用しない。", ["組織", "組織変更", "組織変更で直すもの", "科目", "見込み", "連結会計の数字", "差の理由", "来年度の予算", "担当者", "担当の割り当て", "帳票"]),
    "データにないとき": ("聞かれた組織、期間、科目、項目がデータにないときは、始めに「データにありません」と書き、どの期間、どの組織、どの科目ならあるかを書く。ただし、質問に出てくる月や出来事（1月にずれた検収、1月に決まった賞与など）の数字がないと思っても、先に、差の理由の「理由」を全部読む。そこに書いてあれば、その行で答える。書いた行が1つもないときだけ、「その出来事の記録は、データにありません」と答え、ほかの出来事の差で代わりに答えない。別の月、別の組織の数字や、似た項目の数字を、聞かれたものの代わりに答えない。ただし、これからできる新しい組織の金額は、組織変更の元の組織の金額と、引き継ぐ割合から計算して答える。元の組織にも金額がないときだけ、「データにありません」と書く。推測で、数字、名前、理由を作らない。", ["組織", "見込み", "連結会計の数字", "差の理由", "来年度の予算", "担当者"]),
}
q = lambda n: "'" + n + "'"


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    def put(p, s):
        f = os.path.join(OUT, p); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8", newline="\n").write(s)
    tables = {e[0]: [(c, t) for _, c, t, _, _ in e[4]] for e in ENTITIES.values()}; tables[LINK[0]] = [(c, T) for c in LINK[1]]
    for t, cols in tables.items():
        put("tables/%s.tmdl" % t, "table %s\n" % t + "".join("\n\tcolumn %s\n\t\tdataType: %s\n\t\tsourceColumn: %s\n" % (c, k, c) for c, k in cols) + "\n\tpartition %s = entity\n\t\tmode: directLake\n\t\tsource\n\t\t\tentityName: %s\n\t\t\tschemaName: onto\n\t\t\texpressionSource: DatabaseQuery\n" % (t, t))
    for e, (t, key, about, syn, props) in ENTITIES.items():
        s = "/// %s\nentity %s\n\tbackingTable: %s\n\tkeyProperty: %s\n" % (about, q(e), t, q(key)) + "".join("\tsynonym %s\n" % q(x) for x in syn)
        for p, c, k, d, sy in props: s += "\n\t/// %s\n\tproperty %s\n\t\tdataType: %s\n%s\n\t\tbackingConfiguration\n\t\t\tvalueColumn: %s.%s\n" % (d, q(p), k, "".join("\t\tsynonym %s\n" % q(x) for x in sy), t, c)
        put("entities/%s.tmdl" % e, s)
    rel, ent = "", ""
    for i, (n, (a, b, about, ft, fc, tt, tc)) in enumerate(RELATIONS.items(), 1):
        rel += "relationship r%02d_%s_%s\n%s\tfromColumn: %s.%s\n\ttoColumn: %s.%s\n\n" % (i, ft, fc, "\tisActive: false\n" if n in ("変更後の組織",) else "", ft, fc, tt, tc)
        ent += "/// %s\nentityRelationship %s\n\tfromEntity: %s\n\ttoEntity: %s\n\n\tbackingConfiguration\n\t\trelationship: r%02d_%s_%s\n\n" % (about, q(n), q(a), q(b), i, ft, fc)
    rel += "relationship link_org\n\tfromColumn: org_report.org_id\n\ttoColumn: org.org_id\n\nrelationship link_report\n\tfromColumn: org_report.report_id\n\ttoColumn: report.report_id\n"
    ent += "/// この組織が載る帳票\nentityRelationship '組織が載る帳票'\n\tfromEntity: '組織'\n\ttoEntity: '帳票'\n\n\tbackingConfiguration\n\t\ttype: table\n\t\ttable: org_report\n\t\tfromRelationship: link_org\n\t\ttoRelationship: link_report\n"
    put("relationships.tmdl", rel); put("entityRelationships.tmdl", ent)
    for r, (s, es) in RULES.items(): put("rules/%s.tmdl" % r, "rule %s\n\tstatement: %s\n" % (q(r), s) + "".join("\n\truleReferencedEntity %s\n" % q(x) for x in es))
    put("expressions.tmdl", 'expression DatabaseQuery =\n\t\tlet\n\t\t    database = Sql.Database("{{endpoint_server}}", "{{endpoint_id}}")\n\t\tin\n\t\t    database\n')
    put("database.tmdl", "database\n\tcompatibilityLevel: 1000000\n"); put("namespaces/default.tmdl", "namespace default\n\tlineageTag: default\n")
    put("model.tmdl", "model Model\n\n" + "".join("ref table %s\n" % t for t in tables) + "\n" + "".join("ref entity %s\n" % q(e) for e in ENTITIES) + "\nref namespace default\n\n" + "".join("ref rule %s\n" % q(r) for r in RULES))
    put(".platform", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "Ontology", "displayName": "ont_sample_mgmt"}, "config": {"version": "2.0", "logicalId": "00000000-0000-0000-0000-000000000000"}}, indent=2) + "\n")
    print("entities", len(ENTITIES), "relationships", len(RELATIONS) + 1, "rules", len(RULES), "tables", len(tables))


if __name__ == "__main__": main()
