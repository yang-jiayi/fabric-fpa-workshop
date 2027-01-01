# -*- coding: utf-8 -*-
"""Synthetic but realistic data for the planning workshop.

A fictional consulting company. Ratios (utilisation, labour share, margins) are at plausible levels for a consulting
firm; the company, the people and the figures do not exist. Every figure in the proposal and the design
document is read from scene.json, which this script writes. check_data.py re-computes them from the CSV files.
"""
import calendar, datetime as dt, json, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the data folder; the scripts live in data/generate
rng, rng_doc, rng_site, rng_fx, rng_sub = [np.random.default_rng([2026_12_24, i]) for i in range(5)]
M = 1_000_000
rm = lambda v: int(round(v / M)) * M  # nearest million yen


# ---------- calendar: fiscal year named after the year it ends (FY27 = Apr 2026 - Mar 2027) ----------
def months(first, last_):
    return ["%04d-%02d" % (y if m >= 4 else y + 1, m) for y in range(first - 1, last_) for m in (4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2, 3)]


fy = lambda y, m: y + 1 if m >= 4 else y
FY27 = months(2027, 2027); NOV, DEC = FY27[7], FY27[8]
ACT_S2, FC_S2, FC_S3 = FY27[:8], FY27[8:], FY27[9:]
rows_, d = [], dt.date(2024, 4, 1)
while d <= dt.date(2028, 3, 31):
    f = fy(d.year, d.month); n = (d.month - 4) % 12 + 1
    rows_.append([d.isoformat(), "FY%02d" % (f % 100), f - 1, "Q%d" % ((n - 1) // 3 + 1), n, "%04d-%02d" % (d.year, d.month), "%d月" % d.month]); d += dt.timedelta(1)
dim_date = pd.DataFrame(rows_, columns=["date", "fiscal_year", "sap_fiscal_year", "fiscal_quarter", "fiscal_period", "month", "month_label"])

# ---------- organisations ----------
HQ = [("HQ01", "経営企画", 14), ("HQ02", "経営管理", 22), ("HQ03", "財務経理", 38), ("HQ04", "人事", 36), ("HQ05", "採用", 26), ("HQ06", "人材開発", 16),
      ("HQ07", "法務・コンプライアンス", 14), ("HQ08", "社内IT", 34), ("HQ09", "情報セキュリティ", 10), ("HQ10", "総務・ファシリティ", 24),
      ("HQ11", "マーケティング・広報", 18), ("HQ12", "調達・パートナー管理", 10)]
BU = [("BU01", "製造BU", 620), ("BU02", "流通・消費財BU", 430), ("BU03", "金融BU", 560), ("BU04", "公共・社会基盤BU", 360), ("BU05", "エネルギー・化学BU", 290),
      ("BU06", "ERP・業務改革BU", 640), ("BU07", "データ・AI BU", 330), ("BU08", "クラウド・基盤BU", 250), ("BU09", "経営戦略BU", 150), ("BU10", "新事業・サステナビリティBU", 90)]
SITE = [("ST01", "東京本社"), ("ST02", "関西支社"), ("ST03", "中部支社"), ("ST04", "九州支社"), ("ST05", "北海道支社")]
SUB = [("SB01", "マレーシア社", "MYR", "事業", 1_000), ("SB02", "タイ社", "THB", "事業", 1_000), ("SB03", "インドネシア社", "IDR", "BU", 1_000_000), ("SB04", "ベトナム社", "VND", "BU", 1_000_000)]
NEW = ("SB05", "フィリピン社", "PHP", "事業", 1_000)
name = {x[0]: x[1] for x in HQ + BU + SITE + SUB + [NEW]}
org = [[x[0], x[1], t, u, "JPY", "2024-04-01", "9999-12-31"] for rows, t in ((HQ, "間接"), (BU, "直接"), (SITE, "拠点")) for x in rows for u in [("本部" if t == "間接" else "BU" if t == "直接" else "拠点")]]
org += [[x[0], x[1], "子会社", "子会社", x[2], "2024-04-01" if x[0] != "SB05" else "2027-01-01", "9999-12-31"] for x in SUB + [NEW]]
dim_org = pd.DataFrame(org, columns=["org_id", "org_name", "org_type", "unit_type", "currency", "valid_from", "valid_to"])
cc = {x[0]: "%010d" % (110000 + 100 * i if x[0].startswith("HQ") else 210000 + 100 * (i - 12)) for i, x in enumerate(HQ + BU)}

# ---------- accounts ----------
ACC = [("61100000", "給与手当", "人件費"), ("61200000", "賞与", "人件費"), ("61300000", "法定福利費", "人件費"), ("61400000", "福利厚生費", "福利厚生費"),
       ("62100000", "業務委託費", "業務委託費"), ("62200000", "派遣費", "派遣費"), ("63100000", "採用費", "採用費"), ("63200000", "研修費", "研修費"),
       ("64100000", "ソフトウェア利用料", "ソフトウェア利用料"), ("64200000", "通信費", "通信費"), ("64300000", "機器・保守費", "機器・保守費"),
       ("65100000", "地代家賃", "地代家賃"), ("65200000", "水道光熱費", "水道光熱費"), ("65300000", "修繕費", "修繕費"), ("66100000", "旅費交通費", "旅費交通費"),
       ("66200000", "会議費・交際費", "会議費・交際費"), ("66300000", "広告宣伝費", "広告宣伝費"), ("66400000", "消耗品・図書費", "消耗品・図書費"),
       ("67100000", "支払報酬", "支払報酬"), ("68100000", "減価償却費", "減価償却費"), ("69900000", "その他経費", "その他経費")]
A = {n: c for c, n, _ in ACC}; ORDER = {n: i for i, (_, n, _) in enumerate(ACC)}; GRP = {n: g for _, n, g in ACC}
dim_account = pd.DataFrame([[c, n, g, i + 1] for i, (c, n, g) in enumerate(ACC)], columns=["account_id", "account_name", "account_group", "sort_no"])
SEA = {"給与手当": [.97, .97, .98, 1.01, 1.01, 1.01, 1.01, 1.01, 1.01, 1.01, 1.01, 1.0], "賞与": [1] * 12, "法定福利費": [.98, .98, .98, 1.01, 1.01, 1.01, 1.01, 1.01, 1.01, 1.0, 1.0, 1.0],
       "福利厚生費": [1.3, 1, .9, .9, .9, .9, 1, 1, 1.1, .9, .9, 1.2], "業務委託費": [.9, .95, 1, 1, .95, 1.05, 1, 1, 1, .95, 1, 1.2], "派遣費": [1.1, 1.1, 1, 1, .95, 1, 1, 1, .95, .9, .95, 1.05],
       "採用費": [1.5, .6, .7, 1.45, .65, .85, 1.5, .75, .6, 1.5, .85, 1.05], "研修費": [2.6, 1.7, 1.2, .85, .45, .85, .95, .8, .5, .5, 1.1, .5],
       "ソフトウェア利用料": [.96, .96, .97, .98, .98, .99, 1.02, 1.02, 1.03, 1.03, 1.03, 1.03], "通信費": [1] * 12, "機器・保守費": [1.2, .8, .9, 1.1, .8, 1.1, 1.2, .8, .9, 1.1, .9, 1.2],
       "地代家賃": [1] * 12, "水道光熱費": [.9, .85, .95, 1.15, 1.3, 1.15, .9, .85, .95, 1.1, 1.05, .85], "修繕費": [.6, .8, 1, .8, 1.4, 1, .8, 1, 1.2, .6, .9, 1.9],
       "旅費交通費": [.7, .9, 1.05, 1.05, .8, 1.1, 1.15, 1.2, .95, .8, 1.05, 1.25], "会議費・交際費": [.95, .9, 1, 1, .8, 1, 1, 1.05, 1.35, .95, .9, 1.1],
       "広告宣伝費": [.5, .7, 1.4, .8, .5, 1, 1.7, 1.5, .7, .6, .9, 1.7], "消耗品・図書費": [1.3, 1, .9, .9, .8, 1, 1, 1, 1, .9, .9, 1.3],
       "支払報酬": [.6, 1.5, 1.3, .7, .9, .9, .7, 1.4, .8, .7, .9, 1.6], "減価償却費": [1] * 12, "その他経費": [1] * 12}
NOISE = {"給与手当": .006, "賞与": .004, "法定福利費": .006, "地代家賃": 0, "減価償却費": .003, "ソフトウェア利用料": .015, "通信費": .02, "採用費": .10, "研修費": .10, "修繕費": .2, "広告宣伝費": .12}
DRIFT = {"採用費": .055, "研修費": -.03, "ソフトウェア利用料": .045, "水道光熱費": .035, "旅費交通費": .02, "業務委託費": .012, "給与手当": .004, "賞与": .004, "法定福利費": .004, "広告宣伝費": -.015}
staff = lambda t: {"給与手当": round(t * .66, 1), "賞与": round(t * .20, 1), "法定福利費": round(t - round(t * .66, 1) - round(t * .20, 1), 1)}
BUD = {
    "HQ01": {**staff(147), "業務委託費": 52, "支払報酬": 28, "旅費交通費": 9, "会議費・交際費": 4, "ソフトウェア利用料": 6, "その他経費": 4},
    "HQ02": {**staff(211), "業務委託費": 24, "派遣費": 8, "ソフトウェア利用料": 18, "旅費交通費": 7, "会議費・交際費": 2, "その他経費": 3},
    "HQ03": {**staff(342), "派遣費": 26, "業務委託費": 30, "支払報酬": 62, "ソフトウェア利用料": 14, "旅費交通費": 4, "その他経費": 6},
    "HQ04": {**staff(331), "業務委託費": 96, "派遣費": 22, "ソフトウェア利用料": 42, "支払報酬": 14, "福利厚生費": 60, "旅費交通費": 5, "その他経費": 6},
    "HQ05": {**staff(229), "採用費": 742, "業務委託費": 46, "派遣費": 18, "旅費交通費": 14, "会議費・交際費": 8, "ソフトウェア利用料": 12, "その他経費": 5},
    "HQ06": {**staff(144), "研修費": 498, "業務委託費": 38, "旅費交通費": 22, "会議費・交際費": 6, "ソフトウェア利用料": 26, "その他経費": 4},
    "HQ07": {**staff(143), "支払報酬": 66, "ソフトウェア利用料": 9, "旅費交通費": 3, "その他経費": 5},
    "HQ08": {**staff(320), "ソフトウェア利用料": 812, "通信費": 138, "機器・保守費": 146, "業務委託費": 268, "減価償却費": 214, "旅費交通費": 4, "その他経費": 6},
    "HQ09": {**staff(100), "ソフトウェア利用料": 72, "業務委託費": 64, "減価償却費": 8, "その他経費": 4},
    "HQ10": {**staff(202), "地代家賃": 1386, "水道光熱費": 64, "修繕費": 48, "業務委託費": 142, "派遣費": 34, "減価償却費": 196, "消耗品・図書費": 38, "通信費": 14, "その他経費": 18},
    "HQ11": {**staff(166), "広告宣伝費": 178, "業務委託費": 52, "会議費・交際費": 8, "旅費交通費": 11, "ソフトウェア利用料": 9, "その他経費": 6},
    "HQ12": {**staff(90), "業務委託費": 9, "ソフトウェア利用料": 12, "旅費交通費": 3, "その他経費": 2}}
MIX = {"業務委託費": .38, "旅費交通費": .22, "会議費・交際費": .12, "研修費": .09, "ソフトウェア利用料": .11, "広告宣伝費": .03, "消耗品・図書費": .03}
for c, _, t in BU:
    x = {a: round(t * r, 1) for a, r in MIX.items()}; BUD[c] = {**x, "その他経費": round(t - sum(x.values()), 1)}


def spread(total, season, unit=100_000):
    """Annual budget (yen) to twelve months, each a multiple of `unit`, adding up exactly (largest remainder)."""
    w = np.array(season, float); raw = total / unit * w / w.sum(); v = np.floor(raw).astype(np.int64)
    for z in np.argsort(-(raw - v), kind="stable")[:int(round(total / unit)) - int(v.sum())]: v[z] += 1
    return v * unit


budget, actual, prev = {}, {}, {}
for c, items in BUD.items():
    for a, mil in items.items():
        b = spread(int(round(mil * 10)) * 100_000, SEA[a]); budget[c, a] = b; dr = DRIFT.get(a, 0) + rng.normal(0, .006); nz = NOISE.get(a, .05)
        for i, k in enumerate(months(2026, 2027)):
            if k > DEC: continue
            prior = i < 12; v = b[i % 12] * ((.915 + rng.normal(0, .01)) if prior else 1 + dr) * (1 + rng.normal(0, nz))
            if a == "地代家賃": v = b[i % 12] * (.955 if prior else 1)
            actual[c, a, k] = int(max(v, 3_000)) + (0 if a in ("地代家賃", "減価償却費") else int(rng.integers(0, 900)))
        fc = b[8:] * (1 + dr * .6)
        if GRP[a] == "人件費": fc = np.full(4, np.mean([actual[c, a, k] for k in FY27[5:8]]))
        prev[c, a] = (np.round(fc / 100_000) * 100_000).astype(np.int64)

# ---------- input card of session 2: change against the previous forecast [Dec, Jan, Feb, Mar] in million yen ----------
FEE = 3.1  # agency fee per experienced hire, million yen
CARD = [("HQ05", "採用費", [0, 18.6, 6.2, 0], "1〜2月入社の中途採用を8名増やす（関西と中部の案件増に対応）"),
        ("HQ06", "研修費", [0, 0, -18.0, 0], "2月の管理職研修を来年度に延期"),
        ("HQ08", "ソフトウェア利用料", [0, 6.0, 6.0, 6.0], "生成AIの利用ライセンスを600名分追加（1月から）"),
        ("HQ10", "地代家賃", [0, 0, 4.1, 4.1], "関西オフィスの増床（2月から）"),
        ("HQ10", "修繕費", [0, 0, 0, 15.0], "関西オフィスの内装工事（固定資産に計上する分を除く）"),
        ("HQ11", "広告宣伝費", [0, 0, 0, -14.0], "3月の展示会をやめ、オンラインの施策に変更"),
        ("HQ07", "支払報酬", [0, 3.5, 1.5, 0], "業務提携の契約の確認（弁護士費用）"),
        ("HQ03", "支払報酬", [0, 0, 2.0, 0], "会計基準の改正に関する助言")]
FIRST_TRY = 35.0  # March works as first entered by 総務・ファシリティ, before 経営管理 sends it back
assert round(sum(sum(x[2]) for x in CARD), 1) == 41.0 and abs(8 * FEE - 24.8) < 1e-9
new = {k: v.copy() for k, v in prev.items()}; card = []
for c, a, chg, why in CARD:
    for i, x in enumerate(chg):
        y = int(round(x * 10)) * 100_000; new[c, a][i] += y
        if y: card.append([c, name[c], a, FC_S2[i], int(prev[c, a][i]), int(new[c, a][i]), y, why])
card_hq = pd.DataFrame(card, columns=["org_id", "org_name", "account_name", "month", "previous_forecast", "new_forecast", "change", "reason"])
# make totals land on round figures: 0.1 million per account for Apr-Nov, whole millions for all support and all client departments
for (c, a) in budget:
    s = sum(actual[c, a, k] for k in ACT_S2); actual[c, a, NOV] += int(round(s / 100_000)) * 100_000 - s
for ids, home in (([x[0] for x in HQ], "HQ10"), ([x[0] for x in BU], "BU06")):
    s = sum(sum(actual[c, a, k] for k in ACT_S2) + int(prev[c, a].sum()) for c in ids for a in BUD[c]); actual[home, "その他経費", NOV] += rm(s) - s
    s = sum(actual[c, a, DEC] for c in ids for a in BUD[c]) + sum(sum(actual[c, a, k] for k in ACT_S2) + int(new[c, a][1:].sum()) for c in ids for a in BUD[c]); actual[home, "その他経費", DEC] += rm(s) - s
assert min(actual.values()) > 0

# ---------- SAP-style cost lines ----------
ITEM = {  # account: vendor label, [(text, weight)] recurring every month, [(text, weight)] one-off, number of one-off documents
    "給与手当": ("", [("給与 {m}月分", 1)], [], 0), "賞与": ("", [("賞与引当 {m}月分", 1)], [], 0), "法定福利費": ("", [("社会保険料 会社負担 {m}月分", 1)], [], 0),
    "福利厚生費": ("福利厚生会社", [("カフェテリアプラン {m}月分", 5), ("社員食堂 補助 {m}月分", 3)], [("健康診断 費用", 2), ("社内イベント 補助", 1)], 1),
    "業務委託費": ("委託先", [("業務委託 {m}月分", 5), ("運用支援 {m}月分", 4)], [("資料作成 支援", 1), ("調査業務 委託", 1.5), ("事務代行", 1)], 2), "派遣費": ("派遣会社", [("派遣料 {m}月分", 1)], [], 0),
    "研修費": ("研修会社", [("オンライン講座 利用料 {m}月分", 2)], [("階層別研修 講師料", 6), ("新任研修 会場費", 2), ("資格試験 受験料", 1), ("語学研修 受講料", 2)], 4),
    "ソフトウェア利用料": ("ソフト会社", [("業務システム クラウド利用料 {m}月分", 7), ("オフィスソフト ライセンス {m}月分", 5), ("開発環境 利用料 {m}月分", 3), ("分析ツール 利用料 {m}月分", 2)], [], 0),
    "通信費": ("通信会社", [("回線 利用料 {m}月分", 3), ("携帯電話 {m}月分", 2)], [], 0), "機器・保守費": ("保守会社", [("PC保守料 {m}月分", 3), ("ネットワーク機器 保守料 {m}月分", 2)], [("周辺機器 購入", 1)], 1),
    "地代家賃": ("ビル管理会社", [("東京本社 賃料 {m}月分", 68), ("関西支社 賃料 {m}月分", 15), ("中部支社 賃料 {m}月分", 9), ("九州支社 賃料 {m}月分", 5), ("北海道支社 賃料 {m}月分", 3)], [], 0),
    "水道光熱費": ("電力会社", [("電気料金 {m}月分", 4), ("空調費 {m}月分", 2)], [], 0), "修繕費": ("工事会社", [], [("会議室 修繕", 1), ("空調設備 点検修理", 1.5), ("レイアウト変更 工事", 2)], 2),
    "旅費交通費": ("", [], [("出張旅費 精算", 3), ("新幹線代 精算", 2), ("宿泊費 精算", 1.5), ("タクシー代 精算", .5)], 9), "会議費・交際費": ("", [], [("会議用飲食 精算", 1), ("取引先会食 精算", 2), ("会議室 利用料", 1)], 6),
    "広告宣伝費": ("広告会社", [("Web広告 {m}月分", 3)], [("展示会 出展料", 5), ("事例動画 制作費", 2), ("セミナー 集客費", 1.5)], 2), "消耗品・図書費": ("", [], [("文房具 購入", 1), ("専門書 購入", 1.5), ("コピー用紙 購入", 1)], 3),
    "支払報酬": ("専門家事務所", [("顧問料 {m}月分", 3)], [("監査報酬", 4), ("法律相談料", 1)], 1), "減価償却費": ("", [("減価償却費 {m}月分", 1)], [], 0), "その他経費": ("", [("会費 {m}月分", 2)], [("郵送料 精算", 1), ("雑費 精算", 1)], 1)}


def documents(a, amt, m, many):
    """Split one month of one account into documents whose text and size fit together."""
    if a == "採用費":
        out, rest = [], amt
        for t, lo, hi in (("求人媒体 掲載料 %d月分" % m, 1.2, 3.2), ("求人媒体 掲載料 %d月分" % m, .8, 2.4), ("採用イベント 会場費", .5, 2.5), ("適性検査 利用料", .12, .45)):
            v = int(rng_doc.uniform(lo, hi) * 1000) * 1000
            if rest - v > 6 * M: out.append((t, v, "求人会社" + "ABC"[int(rng_doc.integers(0, 3))])); rest -= v
        n = max(1, int(round(rest / (3.1 * M)))); fee = [int(x) for x in rest * rng_doc.dirichlet(np.full(n, 70.0))] if n > 1 else [rest]; fee[0] += rest - sum(fee)
        return out + [("人材紹介手数料 %d月入社 1名" % m, v, "人材紹介会社" + "ABCDEFGH"[int(rng_doc.integers(0, 8))]) for v in fee]
    lab, rec_, one, n = ITEM[a]; pick = [(t, w, i) for i, (t, w) in enumerate(rec_)]; n = 14 if many and a in ("旅費交通費", "会議費・交際費") else n
    if amt < 150_000: pick = pick[:1]; n = 1 if not pick else 0
    for z in (rng_doc.integers(0, len(one), n) if n else []): pick.append((*one[z], int(rng_doc.integers(3, 8))))
    w = np.array([x[1] for x in pick], float); w = w / w.sum() if a == "地代家賃" else rng_doc.dirichlet(w * (60 if rec_ and not one else 6) / w.mean()) if len(pick) > 1 else w / w.sum()
    v = [int(amt * x) for x in w]; v[0] += amt - sum(v)
    return [(t.format(m=m), x, lab + "ABCDEFGH"[i] if lab else "") for (t, _, i), x in zip(pick, v)]


# public holidays, and the usual company holidays around the new year
OFF = set("""2025-04-29 2025-05-05 2025-05-06 2025-07-21 2025-08-11 2025-09-15 2025-09-23 2025-10-13 2025-11-03 2025-11-24 2025-12-29 2025-12-30 2025-12-31 2026-01-01 2026-01-02 2026-01-12 2026-02-11 2026-02-23 2026-03-20
2026-04-29 2026-05-04 2026-05-05 2026-05-06 2026-07-20 2026-08-11 2026-09-21 2026-09-22 2026-09-23 2026-10-12 2026-11-03 2026-11-23 2026-12-29 2026-12-30 2026-12-31""".split())


def workday(y, m, day, end):
    """The next working day in the month, or the previous one at the end of the month."""
    return next(d for d in [*range(day, end + 1), *range(day - 1, 0, -1)] if calendar.weekday(y, m, d) < 5 and "%d-%02d-%02d" % (y, m, d) not in OFF)


lines, doc_no = [], 1900000100
for (c, a, k), amt in sorted(actual.items(), key=lambda x: (x[0][2], x[0][0], ORDER[x[0][1]])):
    y, m = map(int, k.split("-")); end = calendar.monthrange(y, m)[1]
    for t, v, ven in documents(a, amt, m, c.startswith("BU")):
        doc_no += int(rng_doc.integers(1, 7)); day = end if ("月分" in t and "掲載" not in t) else workday(y, m, int(rng_doc.integers(1, end + 1)), end)
        if v: lines.append(["1000", fy(y, m) - 1, (m - 4) % 12 + 1, "%s-%02d" % (k, day), str(doc_no), cc[c], name[c], A[a], a, v, ven, t, c])
sap = pd.DataFrame(lines, columns=["company_code", "sap_fiscal_year", "period", "posting_date", "document_no", "cost_center", "cost_center_name", "gl_account", "gl_account_name", "amount_jpy", "vendor", "text", "org_id"])
# within a month, document numbers follow the posting date
for _, q in sap.groupby(sap.posting_date.str[:7]): sap.loc[q.sort_values("posting_date", kind="stable").index, "document_no"] = sorted(q.document_no)

# ---------- sites: consultants by rank ----------
RANK = [("R1", "パートナー・ディレクター", .04, .35, 4.50, 2.58), ("R2", "シニアマネージャー", .09, .60, 3.40, 1.54), ("R3", "マネージャー", .17, .75, 2.70, 1.17),
        ("R4", "シニアコンサルタント", .26, .84, 2.10, .875), ("R5", "コンサルタント", .28, .87, 1.70, .68), ("R6", "アナリスト", .16, .80, 1.30, .53)]
dim_rank = pd.DataFrame([[x[0], x[1], i + 1] for i, x in enumerate(RANK)], columns=["rank_id", "rank_name", "sort_no"])
U_SEA = [-.040, -.025, .008, .012, -.022, .014, .012, .010, -.006, -.014, .008, .026]
SP = {"ST01": (1048, 88, 118, .088, .004, 1.03, .19), "ST02": (262, 21, 34, .085, .000, .985, .16), "ST03": (157, 13, 21, .080, .006, .98, .15), "ST04": (71, 6, 11, .080, -.012, .94, .12), "ST05": (45, 4, 6, .075, -.018, .92, .10)}
JOIN = np.array([1.2, .7, .7, 1.4, .7, .8, 1.5, .8, .7, 1.4, .9, 1.2]) / 12
rk, st = [], []
for s, (h0, grads, mid, leave, ush, pf, bpr) in SP.items():
    h = float(h0)
    for i, k in enumerate(months(2025, 2027)):
        if k > DEC: break
        j, yr = i % 12, i // 12; grow = 1.09 ** yr; hires = max(0, int(round(mid * grow * JOIN[j] + rng_site.normal(0, .5))))
        if j == 0 and i: h += grads * grow
        h += hires - h * leave / 12; H = int(round(h)); w = np.array([r[2] for r in RANK]) * (1 + rng_site.normal(0, .01, 6)); w = w / w.sum(); q = np.floor(w * H).astype(int)
        for z in np.argsort(-(w * H - q))[:H - q.sum()]: q[z] += 1
        rv = lb = 0; ut = 0.0
        for (r, rn, _, u, pr, lc), n in zip(RANK, q):
            uu = round(min(.97, u + ush + U_SEA[j] + rng_site.normal(0, .007)), 4); pp = round(pr * pf * 1.024 ** (yr - 2) * (1 + rng_site.normal(0, .004)), 3); ll = round(lc * (.7 + .3 * pf) * 1.03 ** (yr - 2) * (1 + rng_site.normal(0, .002)), 3)
            own, cost = int(round(n * uu * pp * M)), int(round(n * ll * M)); rv += own; lb += cost; ut += n * uu; rk.append([k, s, name[s], r, rn, int(n), uu, own, cost])
        bp = int(rv * bpr * (1 + rng_site.normal(0, .03))); bc = int(bp * (.845 + rng_site.normal(0, .006))); px = int(rv * .016 * (1 + rng_site.normal(0, .06)))
        st.append([k, s, name[s], H, hires, round(ut / H, 4), rv, lb, bp, bc, px])
site_rank = pd.DataFrame(rk, columns=["month", "org_id", "org_name", "rank_id", "rank_name", "headcount", "utilization", "own_revenue", "labor_cost"])
site = pd.DataFrame(st, columns=["month", "org_id", "org_name", "headcount", "experienced_hires", "utilization", "own_revenue", "labor_cost", "partner_revenue", "partner_cost", "project_expense"])
prof = lambda t: t.own_revenue + t.partner_revenue - t.labor_cost - t.partner_cost - t.project_expense
i0 = site[(site.org_id == "ST01") & (site.month == NOV)].index[0]; s = int(prof(site[site.month.isin(ACT_S2)]).sum()); site.loc[i0, "project_expense"] += s - rm(s)
for s in SP:  # nine-month totals of every measure in whole millions
    ix = site[(site.org_id == s) & (site.month == DEC)].index[0]; nine = site[(site.org_id == s) & site.month.isin(FY27[:9])]
    r4 = site_rank[(site_rank.org_id == s) & (site_rank.month == DEC) & (site_rank.rank_id == "R4")].index[0]
    for col in ("own_revenue", "labor_cost", "partner_revenue", "partner_cost", "project_expense"):
        t = int(nine[col].sum()); site.loc[ix, col] += rm(t) - t
        if col in ("own_revenue", "labor_cost"): site_rank.loc[r4, col] += rm(t) - t
site["site_profit"] = prof(site)


def plan_month(h, u, p, l, bpv, bcv):
    """The planning sheet: revenue = people x utilisation x price, labour = people x cost per person, both rounded to a million yen."""
    own, lab = rm(h * u * p * M), rm(h * l * M); px = rm(own * .016); return own, lab, bpv, bcv, px, own + bpv - lab - bcv - px


FCOL = ["org_id", "org_name", "version", "month", "headcount", "experienced_hires", "utilization", "price_mil", "labor_per_head_mil", "own_revenue", "labor_cost", "partner_revenue", "partner_cost", "project_expense", "site_profit"]
U0 = {"ST01": [.792, .786, .806, .824], "ST02": [.786, .780, .800, .818], "ST03": [.794, .788, .808, .826], "ST04": [.776, .770, .790, .806], "ST05": [.768, .762, .782, .800]}
U1 = {"ST01": [.774, .796, .824], "ST02": [.780, .800, .818], "ST03": [.792, .812, .828], "ST04": [.770, .802, .822], "ST05": [.762, .782, .800]}
HIRE0 = {"ST01": [8, 18, 11, 14], "ST02": [2, 3, 2, 4], "ST03": [1, 1, 2, 2], "ST04": [0, 1, 1, 1], "ST05": [0, 1, 0, 1]}
HIRE1 = {"ST01": [18, 11, 14], "ST02": [6, 4, 4], "ST03": [4, 2, 2], "ST04": [1, 1, 1], "ST05": [1, 0, 1]}
assert sum(sum(HIRE1[s]) - sum(HIRE0[s][1:]) for s in SP) == 8  # the same eight people as on the input card of 採用
WHY_SITE = {"ST01": "大型案件の開始が2月にずれるため、1〜2月の稼働率を下げる", "ST02": "製造業の案件増に合わせ、1〜2月の中途採用を5名増やす", "ST03": "自動車関連の案件増。1月の中途採用を3名増やし、稼働率も上げる",
            "ST04": "公共の案件を受注。2〜3月の稼働率を上げる", "ST05": "変更なし（要員数だけ、12月の実績に合わせる）"}
STAY, fcr, FCP = .9928, [], {}
at = lambda s, k: float(site[(site.org_id == s) & (site.month == k)].headcount.iloc[0])
for s in SP:
    q3 = site[(site.org_id == s) & site.month.isin(FY27[5:8])]; p_ = round(q3.own_revenue.sum() / (q3.headcount * q3.utilization).sum() / M, 2); l_ = round(q3.labor_cost.sum() / q3.headcount.sum() / M, 3)
    FCP[s] = (p_, l_, rm(q3.partner_revenue.mean()), rm(q3.partner_cost.mean()))
    for ver, h, ks, hh, uu in (("前回", at(s, NOV), FC_S2, HIRE0[s], U0[s]), ("今回", at(s, DEC), FC_S3, HIRE1[s], U1[s])):
        for k, x, u in zip(ks, hh, uu): h = h * STAY + x; fcr.append([s, name[s], ver, k, int(round(h)), x, u, p_, l_, *plan_month(int(round(h)), u, *FCP[s])])
    h = float(site[(site.org_id == s) & (site.month == FY27[0])].headcount.iloc[0])
    for i, k in enumerate(FY27):
        x = int(round(SP[s][2] * 1.09 ** 2 * JOIN[i] * .92)); h = h if i == 0 else h * STAY + x; u = round(sum(r[2] * r[3] for r in RANK) + SP[s][4] + U_SEA[i] + .006, 3)
        fcr.append([s, name[s], "予算", k, int(round(h)), x, u, p_, l_, *plan_month(int(round(h)), u, *FCP[s])])
K = "ST02"; ha = hb = at(K, DEC)
for k, x, u in zip(FC_S3, HIRE1[K], U1[K]):
    ha, hb = ha * STAY + x, hb * STAY
    for ver, h, x_ in (("案1", ha, x), ("案2", hb, 0)): fcr.append([K, name[K], ver, k, int(round(h)), x_, round(u - .05, 3), FCP[K][0], FCP[K][1], *plan_month(int(round(h)), round(u - .05, 3), *FCP[K])])
site_plan = pd.DataFrame(fcr, columns=FCOL)
card_site = site_plan[site_plan.version == "今回"].merge(site_plan[site_plan.version == "前回"][["org_id", "month", "headcount", "experienced_hires", "utilization"]], on=["org_id", "month"], suffixes=("_new", "_previous"))[
    ["org_id", "org_name", "month", "headcount_previous", "headcount_new", "experienced_hires_previous", "experienced_hires_new", "utilization_previous", "utilization_new", "price_mil", "labor_per_head_mil"]]
card_site["reason"] = card_site.org_id.map(WHY_SITE)

# ---------- exchange rates (invented, close to the levels of December 2026) ----------
R12 = {"MYR": (38.50, 38.90, 35.50, 2), "THB": (4.72, 4.76, 4.55, 2), "IDR": (.00880, .00868, .00900, 5), "VND": (.00620, .00618, .00600, 5), "PHP": (2.52, 2.53, 2.60, 2)}
fxr, FX = [], {}
for cur, (avg, end, bud, dg) in R12.items():
    path = np.linspace(bud * 1.01, avg, 9) * (1 + rng_fx.normal(0, .006, 9)); path[-1] = avg
    for i, k in enumerate(FY27):
        a_ = round(float(path[i]), dg) if i < 9 else avg; e_ = end if i >= 8 else round(a_ * (1 + float(rng_fx.normal(0, .006))), dg); FX[cur, k] = (a_, e_); fxr += [[cur, k, "期中平均", a_], [cur, k, "月末", e_], [cur, k, "予算", bud]]
fx = pd.DataFrame(fxr, columns=["currency", "month", "rate_type", "rate_jpy"])

# ---------- overseas subsidiaries ----------
SA = [("S01", "コンサルティング売上", "売上"), ("S02", "保守運用売上", "売上"), ("S03", "ライセンス売上", "売上"), ("S04", "グループ内売上", "売上"),
      ("S10", "人件費（コンサルタント）", "直接費"), ("S11", "外注費", "直接費"), ("S12", "プロジェクト旅費", "直接費"), ("S13", "ライセンス原価", "直接費"), ("S14", "その他直接費", "直接費"),
      ("S30", "人件費（管理）", "共通費"), ("S31", "事務所賃料", "共通費"), ("S32", "IT・通信費", "共通費"), ("S33", "採用・研修費", "共通費"), ("S34", "旅費・会議費", "共通費"), ("S35", "支払報酬", "共通費"), ("S36", "減価償却費", "共通費"), ("S37", "その他経費", "共通費")]
SAN = {a: n for a, n, _ in SA}; SGR = {a: g for a, _, g in SA}; SG = {a: 1 if g == "売上" else -1 for a, _, g in SA}
dim_sub_account = pd.DataFrame([[a, n, g, SG[a], i + 1] for i, (a, n, g) in enumerate(SA)], columns=["account_id", "account_name", "account_group", "sign", "sort_no"])
SEG = {"事業": [("G1", "製造業向け"), ("G2", "流通・サービス向け"), ("G3", "保守運用")], "BU": [("B1", "ERP BU"), ("B2", "デジタルBU"), ("B3", "BPO BU")]}
SUBP = {"SB01": (7_050, (.50, .33, .17), dict(S10=.455, S11=.120, S12=.020, S13=.034, S14=.012, S30=.098, S31=.045, S32=.026, S33=.021, S34=.017, S35=.012, S36=.014, S37=.018)),
        "SB02": (47_600, (.56, .27, .17), dict(S10=.448, S11=.135, S12=.022, S13=.036, S14=.012, S30=.100, S31=.042, S32=.027, S33=.022, S34=.020, S35=.013, S36=.013, S37=.020)),
        "SB03": (20_100, (.48, .34, .18), dict(S10=.440, S11=.158, S12=.024, S13=.044, S14=.014, S30=.106, S31=.044, S32=.028, S33=.023, S34=.021, S35=.013, S36=.014, S37=.021)),
        "SB04": (23_800, (.38, .36, .26), dict(S10=.462, S11=.150, S12=.018, S13=.034, S14=.013, S30=.112, S31=.046, S32=.030, S33=.030, S34=.018, S35=.014, S36=.014, S37=.020))}
S_SEA = [.93, .95, 1.0, 1.0, .98, 1.02, 1.0, 1.02, 1.04, .98, 1.0, 1.08]
ALLOC = {"SB01": ((.52, .31, .17), (.47, .36, .17)), "SB02": ((.55, .28, .17), (.52, .30, .18)), "SB03": ((.47, .34, .19), (.44, .37, .19)), "SB04": ((.38, .35, .27), (.35, .38, .27))}
pl = []
for s, sn, cur, typ, unit in SUB:
    base, mix, ratio = SUBP[s]
    for i, k in enumerate(FY27[:9]):
        rv = base * S_SEA[i] * (1 + rng_sub.normal(0, .012))
        for (g, gn), w in zip(SEG[typ], mix):
            r = rv * w; ams = g in ("G3", "B3"); split = dict(S01=.12, S02=.86, S03=0, S04=.02) if ams else dict(S01=.90, S02=0, S03=.06, S04=.04)
            for a, _, grp in SA:
                if grp == "共通費" or (a == "S13" and ams): continue
                v = r * split[a] * (1 + rng_sub.normal(0, .01)) if grp == "売上" else r * ratio[a] * ((.88 if a in ("S10", "S11") else .3) if ams else (1.02 if a in ("S10", "S11") else 1.15)) * (1 + rng_sub.normal(0, .015))
                if round(v): pl.append([s, sn, k, a, SAN[a], g, gn, int(round(v))])
        pl += [[s, sn, k, a, SAN[a], "CM", "共通", int(round(base * ratio[a] * (1 + rng_sub.normal(0, .012))))] for a, _, grp in SA if grp == "共通費"]
act_pl = pd.DataFrame(pl, columns=["org_id", "org_name", "month", "account_id", "account_name", "segment_id", "segment_name", "amount_local"])
# Malaysia, December: move a few thousand ringgit so that every total ties at 0.1 million yen, on the PL and on the reconciliation screen
mask = (act_pl.org_id == "SB01") & (act_pl.month == DEC); r_ = R12["MYR"][0] / 1_000; R_ = lambda x: round(x * r_, 1)
part = lambda p_: [int(act_pl[mask & (act_pl.segment_id == g_) & act_pl.account_id.str.startswith(p_)].amount_local.sum()) for g_, _ in SEG["事業"]]
sa, di, cm_ = part("S0"), part("S1"), int(act_pl[mask & (act_pl.segment_id == "CM")].amount_local.sum()); near = sorted(np.ndindex(5, 5, 5, 5, 5), key=lambda t: sum(abs(x - 2) for x in t)); fix = None
for t in near:
    x, y, z = [sa[0] + t[0] - 2, sa[1] + t[1] - 2, sa[2] + t[2] - 2], [di[0] + t[3] - 2, di[1], di[2]], cm_ + t[4] - 2; tie = lambda v: abs(sum(R_(i) for i in v) - R_(sum(v))) < 1e-6
    if tie(x) and tie(y) and all(abs(sum(R_(z * w) for w in rr) - R_(z)) < 1e-6 for rr in ALLOC["SB01"]) and abs(R_(sum(x)) - R_(sum(y)) - R_(z) - R_(sum(x) - sum(y) - z)) < 1e-6: fix = t; break
assert fix is not None
for (g_, acc), d_ in zip((("G1", "S01"), ("G2", "S01"), ("G3", "S02"), ("G1", "S10"), ("CM", "S37")), fix): act_pl.loc[act_pl[mask & (act_pl.segment_id == g_) & (act_pl.account_id == acc)].index[0], "amount_local"] += d_ - 2
UNIT = {x[0]: x[4] for x in SUB + [NEW]}; CUR = {x[0]: x[2] for x in SUB + [NEW]}
mil = lambda s, k, v, t=0: v * UNIT[s] * FX[CUR[s], k][t] / M
reg = act_pl[act_pl.month == DEC].groupby(["org_id", "account_id"]).amount_local.sum().to_dict()
# December final estimate = what the consolidation system shows, except for four causes that really occur in practice
CAUSE = [("SB01", "S10", 78, "見込みの賞与引当が多かった。1月に確定した額で登録した", "賞与引当の見積もり違い", "PSN41", "2027-01-08"),
         ("SB02", "S01", 1_906, "1件の検収が1月にずれた。12月の売上から外して登録した", "検収の時期のずれ", "PSN42", "2027-01-08"),
         ("SB03", "ALL", 0, "見込みを月末レートで換算していた。期中平均レートで計算し直す", "換算レートの種類の違い", "PSN43", "2027-01-12"),
         ("SB04", "S11", 640, "外注者の一部を直接雇用に変えたため、人件費で登録した", "科目の違い", "PSN44", "2027-01-12"), ("SB04", "S10", -640, "外注費から振り替えた分", "科目の違い", "PSN44", "2027-01-12")]
diff_reason = pd.DataFrame([["RS%02d" % i, s, name[s], a, SAN.get(a, "すべての科目"), DEC, dv, why, kind, who, when] for i, (s, a, dv, why, kind, who, when) in enumerate(CAUSE, 1)],
                           columns=["reason_id", "org_id", "org_name", "account_id", "account_name", "month", "diff_local", "reason", "reason_type", "person_id", "recorded_at"])
e = dict(reg)
for s, a, dv, *_ in CAUSE:
    if a != "ALL": e[s, a] += dv
est = pd.DataFrame([[s, name[s], DEC, a, SAN[a], int(v), "月末" if s == "SB03" else "期中平均", FX[CUR[s], DEC][s == "SB03"]] for (s, a), v in e.items()], columns=["org_id", "org_name", "month", "account_id", "account_name", "amount_local", "rate_type_used", "rate_used"])
rec = []
for s, sn, *_ in SUB:
    acc = [a for a, *_ in SA if (s, a) in e]; t = int(s == "SB03")
    for a, an, x, y in [(a, SAN[a], e[s, a], reg[s, a]) for a in acc] + [("OP", "営業利益", sum(SG[a] * e[s, a] for a in acc), sum(SG[a] * reg[s, a] for a in acc))]:
        xx, yy = round(mil(s, DEC, x, t), 1), round(mil(s, DEC, y), 1); rec.append([s, sn, a, an, int(x), int(y), int(x - y), xx, yy, round(xx - yy, 1)])
recon = pd.DataFrame(rec, columns=["org_id", "org_name", "account_id", "account_name", "estimate_local", "registered_local", "diff_local", "estimate_mil_jpy", "registered_mil_jpy", "diff_mil_jpy"])
alloc = pd.DataFrame([[s, name[s], g, gn, ver, r] for s, _, _, typ, _ in SUB for ver, rr in zip(("変更前", "変更後"), ALLOC[s]) for (g, gn), r in zip(SEG[typ], rr)], columns=["org_id", "org_name", "segment_id", "segment_name", "version", "allocation_rate"])


def seg_pl(s, v):
    p = act_pl[(act_pl.org_id == s) & (act_pl.month == DEC)]; typ = next(x[3] for x in SUB if x[0] == s); cm = int(p[p.segment_id == "CM"].amount_local.sum()); out = []
    for (g, gn), r in zip(SEG[typ], ALLOC[s][v]):
        q = p[p.segment_id == g]; sale = int(q[q.account_id < "S1"].amount_local.sum()); direct = int(q[q.account_id > "S1"].amount_local.sum())
        out.append(dict(segment=gn, sales=round(mil(s, DEC, sale), 1), direct=round(mil(s, DEC, direct), 1), rate=r, common=round(mil(s, DEC, cm * r), 1)))
    return out


# yen operating profit used on the company sheet: whole millions per company and block
sub_op = {}
for i, (s, *_ ) in enumerate(SUB):
    g8 = act_pl[(act_pl.org_id == s) & act_pl.month.isin(ACT_S2)]; base = SUBP[s][0]; marg = 1 - sum(SUBP[s][2].values()); o = recon[(recon.org_id == s) & (recon.account_id == "OP")].iloc[0]
    pv = [int(round(mil(s, k, base * S_SEA[8 + j] * marg * 1.04))) for j, k in enumerate(FC_S2)]
    sub_op[s] = dict(act8=int(round(sum(mil(s, k, v * SG[a]) for k, a, v in zip(g8.month, g8.account_id, g8.amount_local)))), prev=pv, dec_est=int(round(o.estimate_mil_jpy)), dec_reg=int(round(o.registered_mil_jpy)),
                     new=[v + x for v, x in zip(pv[1:], [(0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, 0)][i])], budget=int(round(sum(base * x * marg * 1.06 for x in S_SEA) * UNIT[s] * R12[CUR[s]][2] / M)))
# the same figures in local currency, month by month (sales, direct cost, common cost); in yen they add up to the whole millions above
spl = []
for s, sn, cur, typ, unit in SUB:
    base, o, dr = SUBP[s][0], sub_op[s], sum(v for a, v in SUBP[s][2].items() if a < "S3"); marg = 1 - sum(SUBP[s][2].values())
    part_ = lambda lo, hi: sum(v for (x, a), v in e.items() if x == s and lo <= a < hi); dec_ = (part_("S0", "S1"), part_("S1", "S3"), part_("S3", "S4"))
    g8 = act_pl[(act_pl.org_id == s) & act_pl.month.isin(ACT_S2)]; act_ = sum(mil(s, k, v * SG[a]) for k, a, v in zip(g8.month, g8.account_id, g8.amount_local)); decm = mil(s, DEC, dec_[0] - dec_[1] - dec_[2])
    mgmt_ = [x * o["budget"] / sum(S_SEA) for x in S_SEA]; pm = [v + (o["act8"] - act_) / 4 for v in o["prev"]]; nm_ = [v + (o["act8"] + o["dec_est"] - act_ - decm) / 3 for v in o["new"]]
    for ver, ks, tg in (("予算", FY27, mgmt_), ("前回", FC_S2, pm), ("今回", FC_S3, nm_)):
        if ver == "今回": spl.append([s, sn, ver, DEC, cur, unit, *dec_, dec_[0] - dec_[1] - dec_[2], "期中平均", FX[cur, DEC][0]])
        left = 0.0
        for k, t in zip(ks, tg):
            rate = R12[cur][2] if ver == "予算" else FX[cur, k][0]; to_mil = unit * rate / M; p_ = int(round((t + left) / to_mil)); left += t - p_ * to_mil
            sales = base * S_SEA[FY27.index(k)] * (1.03 if ver == "予算" else 1.0) + ((o["new"][ks.index(k)] - o["prev"][ks.index(k) + 1]) / to_mil / (1 - dr) if ver == "今回" else 0)
            sales = int(round(sales)); direct = int(round(sales * dr)); spl.append([s, sn, ver, k, cur, unit, sales, direct, sales - direct - p_, p_, "予算" if ver == "予算" else "期中平均", rate])
sub_plan = pd.DataFrame(spl, columns=["org_id", "org_name", "version", "month", "currency", "unit", "sales_local", "direct_cost_local", "common_cost_local", "profit_local", "rate_type", "rate_jpy"])
# FTE: the same word, counted in a different way in each country (for the term card exercise)
FTE = [("SB01", 148, 12, 9, "月末の在籍人数"), ("SB02", 171, 8, 14, "所定労働時間で換算"), ("SB03", 203, 6, 47, "月末の在籍人数（外注を含む）"), ("SB04", 236, 22, 18, "所定労働時間で換算")]
kpi = []
for s, emp, part, con, how in FTE:
    std = emp - part * .5; rep = emp if how == "月末の在籍人数" else emp + con if "外注" in how else std; sales = round(mil(s, DEC, sum(v for (x, a), v in reg.items() if x == s and a < "S1")), 1)
    kpi.append([s, name[s], DEC, emp, part, con, rep, how, std, round(sales, 1), round(sales / rep, 2), round(sales / std, 2)])
sub_kpi = pd.DataFrame(kpi, columns=["org_id", "org_name", "month", "employees", "of_which_part_time", "contractors", "fte_reported", "fte_definition", "fte_standard", "sales_mil_jpy", "sales_per_fte_reported", "sales_per_fte_standard"])
# the subsidiary added in session 4, with its own account codes
PH = [("4000", "Service income", "S01", 21_480), ("4010", "Support income", "S02", 3_920), ("4090", "Income from affiliates", "S04", 1_150), ("5000", "Salaries - delivery", "S10", 12_060), ("5010", "Contractors", "S11", 2_870), ("5020", "Project travel", "S12", 540),
      ("6000", "Salaries - admin", "S30", 2_940), ("6010", "Rent", "S31", 1_260), ("6020", "IT and telecom", "S32", 760), ("6030", "Recruitment and training", "S33", 690), ("6040", "Audit and legal", "S35", 410), ("6050", "Depreciation", "S36", 380), ("6090", "Others", "S37", 520)]
new_sub_pl = pd.DataFrame([["SB05", "フィリピン社", DEC, c, n, v] for c, n, _, v in PH], columns=["org_id", "org_name", "month", "local_account", "local_account_name", "amount_local"])
new_sub_map = pd.DataFrame([["SB05", c, n, "" if c in ("4090", "5010", "6030") else a, a, SAN[a]] for c, n, a, _ in PH], columns=["org_id", "local_account", "local_account_name", "account_id_at_start", "account_id_answer", "account_name_answer"])

# ---------- people, reports, organisation changes (for tracing) ----------
FAM = "佐藤 鈴木 高橋 田中 伊藤 渡辺 山本 中村 小林 加藤 吉田 山田 佐々木 山口 松本 井上 木村 林 清水 山崎 森 池田 橋本 阿部 石川 山下 中島 石井 小川 前田 岡田 長谷川 藤田 後藤".split()
GIV = "彩 健一 真由 大輔 美咲 拓也 恵 翔太 由美 直樹 千尋 和也 葵 誠 香織 亮 麻衣 隆 裕子 徹 奈々 浩二 早苗 学 友美 慎也 里奈 剛 智子 洋平 絵美 純 久美子 淳".split()
nm = lambda i: FAM[i - 1] + " " + GIV[i - 1]; person, op_, i = [], [], 0
for c, n, *_ in HQ:
    for role, t in (("入力", "の担当者"), ("承認", "の部門長")): i += 1; person.append(["PSN%02d" % i, nm(i), n + t, c]); op_.append([c, "PSN%02d" % i, role])
for c, n in SITE: i += 1; person.append(["PSN%02d" % i, nm(i), n + "の計画担当", c]); op_.append([c, "PSN%02d" % i, "入力"])
for t, ids in (("経営管理担当（間接部門）", HQ), ("経営管理担当（直接部門）", BU), ("経営管理担当（海外）", SUB), ("経営管理の責任者", [])): i += 1; person.append(["PSN%02d" % i, nm(i), t, "HQ02"]); op_ += [[x[0], "PSN%02d" % i, "確認"] for x in ids]
for j, (s, x) in enumerate((("SB01", "Aisyah R."), ("SB02", "Somchai P."), ("SB03", "Dewi K."), ("SB04", "Nguyen T. L."))): person.append(["PSN%d" % (41 + j), x, name[s] + "の経理担当", s]); op_.append([s, "PSN%d" % (41 + j), "入力"])
dim_person = pd.DataFrame(person, columns=["person_id", "person_name", "title", "org_id"]); org_person = pd.DataFrame(op_, columns=["org_id", "person_id", "role"])
dim_report = pd.DataFrame([("RP01", "部門別コストレポート"), ("RP02", "全社の着地見込み"), ("RP03", "予算と見込みの差の一覧"), ("RP04", "採用の計画と費用"), ("RP05", "研修の計画と費用"), ("RP06", "経営会議の月次資料"), ("RP07", "事業別PL"), ("RP08", "BU別PL"), ("RP09", "見込みと連結会計の差の一覧")], columns=["report_id", "report_name"])
org_report = pd.DataFrame([[x[0], r] for x in HQ + BU for r in ("RP01", "RP02", "RP03", "RP06")] + [["HQ05", "RP04"], ["HQ06", "RP05"]] + [[s, "RP02"] for s, _ in SITE] + [[x[0], r] for x in SUB for r in ("RP02", "RP07" if x[3] == "事業" else "RP08", "RP09")], columns=["org_id", "report_id"])
org_change = pd.DataFrame([["CH01", "統合", "HQ05", "採用", "HQ21", "タレントマネジメント", 1.0], ["CH01", "統合", "HQ06", "人材開発", "HQ21", "タレントマネジメント", 1.0], ["CH02", "分割", "HQ08", "社内IT", "HQ08", "社内IT", .8], ["CH02", "分割", "HQ08", "社内IT", "HQ22", "AI推進", .2],
                           ["CH03", "名称変更", "HQ11", "マーケティング・広報", "HQ11", "ブランド・広報", 1.0], ["CH04", "統合", "BU07", "データ・AI BU", "BU21", "デジタル技術BU", 1.0], ["CH04", "統合", "BU08", "クラウド・基盤BU", "BU21", "デジタル技術BU", 1.0]],
                          columns=["change_id", "change_type", "old_org_id", "old_org_name", "new_org_id", "new_org_name", "ratio"]); org_change["effective_date"] = "2027-04-01"

# ---------- totals per department and company landing ----------
hq = {}
for c in BUD:
    a8 = sum(actual[c, a, k] for a in BUD[c] for k in ACT_S2); d9 = sum(actual[c, a, DEC] for a in BUD[c]); pv, nw, b = (sum(int(t[c, a].sum()) for a in BUD[c]) for t in (prev, new, budget))
    hq[c] = dict(name=name[c], budget=b, act8=a8, prev=a8 + pv, new=a8 + nw, dec_act=d9, dec_fc=sum(int(new[c, a][0]) for a in BUD[c]), land=a8 + d9 + sum(int(new[c, a][1:].sum()) for a in BUD[c]))
fy28 = {c: int(round(hq[c]["land"] * (1.045 if c in ("HQ05", "HQ08") else 1.02) / M)) for c, *_ in HQ}
# next year's budget after each review (million yen); the final column is fy28
REV = dict(HQ01=(266, 261), HQ02=(290, 284), HQ03=(512, 503), HQ04=(606, 597), HQ05=(1210, 1174), HQ06=(765, 738), HQ07=(240, 236), HQ08=(2180, 2096), HQ09=(285, 266), HQ10=(2228, 2212), HQ11=(468, 441), HQ12=(124, 121))
next_budget = pd.DataFrame([[c, n, "FY28", hq[c]["land"], REV[c][0] * M, REV[c][1] * M, fy28[c] * M] for c, n, *_ in HQ], columns=["org_id", "org_name", "fiscal_year", "current_forecast_jpy", "first_review_jpy", "second_review_jpy", "final_review_jpy"])
G = lambda f_, ids: sum(hq[x[0]][f_] for x in ids)

# ---------- next year's budget of the sites (session 3): the first plan is in, the second review is typed on the day, the final comes from the adjustment by the planning team ----------
NB_PRICE, NB_PAY, NB_TARGET, NB_LOCK = .02, .03, 19_150, "ST05"  # price and pay rises given by the planning team, profit target of all sites (million yen), the site that keeps its plan
NB1 = {"ST01": (1390, .785), "ST02": (362, .780), "ST03": (225, .788), "ST04": (103, .772), "ST05": (69, .764)}
NB2 = {"ST01": (1382, .796), "ST02": (366, .790), "ST03": (228, .796), "ST04": (103, .782), "ST05": (69, .774)}
WHY_NB = {"ST01": "新卒の配属を2か月早め、稼働率を上げる。中途採用は8名減らす", "ST02": "製造業の案件が続くため、4名増やし、稼働率も上げる", "ST03": "自動車関連の案件増に合わせて、3名増やす",
          "ST04": "公共の複数年の契約がとれ、稼働率が上がる", "ST05": "道内の自治体の案件で、稼働率が上がる"}
half = lambda v: int(v + .5)  # the planning sheet rounds each amount to a million yen
nine_, fc3_ = site[site.month.isin(FY27[:9])], site_plan[site_plan.version == "今回"]
both = lambda s, col: int(nine_[nine_.org_id == s][col].sum()) + int(fc3_[fc3_.org_id == s][col].sum())
nbs, land28 = [], {s: both(s, "site_profit") // M for s in SP}
tgt28 = {s: half(land28[s] * NB_TARGET / sum(land28.values())) for s in SP}


def next_year(s, h, u):
    """The sheet of next year's budget: people x utilisation x price x 12 months, and people x cost per person x 12 months."""
    p_, l_, bpv, bcv = FCP[s]; p_, l_ = round(p_ * (1 + NB_PRICE), 3), round(l_ * (1 + NB_PAY), 3); own, lab = half(h * u * p_ * 12), half(h * l_ * 12); part_ = (bpv - bcv) // M * 12; px = half(own * .016)
    return p_, l_, own, lab, part_, px, own + part_ - lab - px


for s in SP:
    q1, q2 = nine_[nine_.org_id == s], fc3_[fc3_.org_id == s]; hd = int(q1.headcount.sum() + q2.headcount.sum()); own, lab, bpv, bcv, px = (both(s, c) // M for c in ("own_revenue", "labor_cost", "partner_revenue", "partner_cost", "project_expense"))
    w_ = float((q1.headcount * q1.utilization).sum() + (q2.headcount * q2.utilization).sum())
    nbs.append([s, name[s], "FY27", "今年度の着地", half(hd / 12), round(w_ / hd, 3), round(own / w_, 3), round(lab / hd, 3), own, lab, bpv - bcv, px, 0, land28[s], tgt28[s]])
sec = {s: next_year(s, *NB2[s])[-1] for s in SP}; gap = NB_TARGET - sum(sec.values()); free = [s for s in SP if s != NB_LOCK]
adj = {s: round(gap * sec[s] / sum(sec[x] for x in free), 1) if s in free else 0.0 for s in SP}
for ver, plan_ in (("1st", NB1), ("2nd", NB2), ("Final", NB2)):
    for s in SP: v = next_year(s, *plan_[s]); a_ = adj[s] if ver == "Final" else 0.0; nbs.append([s, name[s], "FY28", ver, *plan_[s], *v[:-1], a_, round(v[-1] + a_, 1), tgt28[s]])
next_site = pd.DataFrame(nbs, columns=["org_id", "org_name", "fiscal_year", "version", "headcount", "utilization", "price_mil", "labor_per_head_mil", "own_revenue_mil", "labor_cost_mil", "partner_profit_mil", "project_expense_mil", "mgmt_adjustment_mil", "site_profit_mil", "target_profit_mil"])
card_budget = pd.DataFrame([[s, name[s], *(x for a, b in zip(NB1[s], NB2[s]) for x in (a, b)), next_year(s, *NB1[s])[-1], sec[s], tgt28[s], WHY_NB[s]] for s in SP], columns=["org_id", "org_name", "headcount_first", "headcount_new", "utilization_first", "utilization_new", "profit_first_mil", "profit_new_mil", "target_profit_mil", "reason"])

# ---------- KPI adjustment of the subsidiaries (session 4): FTE counted in one way, then handed over to the consolidation system ----------
WHY_KPI = {"SB01": "在籍人数で数えていた。短時間勤務の12名を、所定労働時間で換算する", "SB03": "外注の47名を含めていた。外注を除き、短時間勤務の6名を換算する"}
kpi_adjust = pd.DataFrame([["KP%02d" % i, x.org_id, x.org_name, x.month, "FTE", x.fte_reported, x.fte_definition, x.fte_standard, WHY_KPI.get(x.org_id, "所定労働時間で換算した値なので、直さない")] for i, x in enumerate(sub_kpi.itertuples(), 1)],
                          columns=["kpi_id", "org_id", "org_name", "month", "kpi_name", "reported_value", "definition", "adjusted_value_answer", "reason_answer"])
pf_ = lambda v, ks, s=None: int(site_plan[(site_plan.version == v) & site_plan.month.isin(ks) & ((site_plan.org_id == s) if s else True)].site_profit.sum())
s8, sd = int(site[site.month.isin(ACT_S2)].site_profit.sum()), int(site[site.month == DEC].site_profit.sum())
sb = lambda f_: sum(f_(x) for x in sub_op.values()) * M
step = {"予算": [pf_("予算", FY27), -G("budget", HQ), -G("budget", BU), sb(lambda x: x["budget"])], "前回": [s8 + pf_("前回", FC_S2), -G("prev", HQ), -G("prev", BU), sb(lambda x: x["act8"] + sum(x["prev"]))]}
step["間接部門の入力"] = [step["前回"][0], -G("new", HQ)] + step["前回"][2:]
step["12月の締め"] = [s8 + sd + pf_("前回", FC_S3), -G("land", HQ), -G("land", BU), sb(lambda x: x["act8"] + x["dec_est"] + sum(x["new"]))]
step["拠点の入力"] = [s8 + sd + pf_("今回", FC_S3)] + step["12月の締め"][1:]
fee14 = int(round(sum(HIRE1[K]) * FEE * 10)) * 100_000
fee_r = rm(fee14); now = step["拠点の入力"]
step["案1"] = [now[0] + pf_("案1", FC_S3) - pf_("今回", FC_S3, K)] + now[1:]
step["案2"] = [now[0] + pf_("案2", FC_S3) - pf_("今回", FC_S3, K), now[1] + fee_r] + now[2:]
assert all(x % M == 0 for v in step.values() for x in v), {k: [x % M for x in v] for k, v in step.items()}

if __name__ == "__main__":
    import sys; sys.stdout.reconfigure(errors="replace")  # the Japanese labels must not stop it when the output goes to a file or to another command
    f = lambda v: "%9.1f" % (v / M)
    print("lines", len(sap), "| HQ", f(G("budget", HQ)), "BU", f(G("budget", BU)), "| min monthly", min(actual.values()))
    for c, *_ in HQ: x = hq[c]; print(c, x["name"], "bud", f(x["budget"]), "act8", f(x["act8"]), "prev", f(x["prev"]), "new", f(x["new"]), "chg %5.1f vsbud %6.1f dec %.1f/%.1f" % ((x["new"] - x["prev"]) / M, (x["new"] - x["budget"]) / M, x["dec_act"] / M, x["dec_fc"] / M))
    for s in SP: t = site[(site.org_id == s) & site.month.isin(FY27)]; print(name[s], t.headcount.tolist(), t.utilization.round(3).tolist(), FCP[s])
    t = site[site.month.isin(FY27[:9])]; print("own %.0f labour %.3f margin %.3f util %.3f" % (t.own_revenue.sum() / M, t.labor_cost.sum() / t.own_revenue.sum(), t.site_profit.sum() / (t.own_revenue.sum() + t.partner_revenue.sum()), (t.utilization * t.headcount).sum() / t.headcount.sum()))
    for k_, v in step.items(): print("%-7s" % k_, [f(x) for x in v], "単体", f(sum(v[:3])), "全社", f(sum(v)))
    print(recon[recon.diff_mil_jpy.abs() >= 1].to_string()); print(sub_kpi.to_string())
    for s, *_ in SUB: print(name[s], [(x["segment"], x["sales"], x["direct"], x["common"], round(x["sales"] - x["direct"] - x["common"], 1), round(x["sales"] - x["direct"] - y["common"], 1)) for x, y in zip(seg_pl(s, 0), seg_pl(s, 1))])
    print(sub_op); print("kansai", {v: pf_(v, FC_S3, K) / M for v in ("今回", "案1", "案2")}, "fee", fee14 / M)
