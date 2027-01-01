# サンプルデータ

Workshopで使う、架空の会社「サンプル社」のデータです。会社名、人名、金額、換算レートは、すべて架空です。取引先は「委託先A」のような仮の名前にしています。実在の会社の数字は、1つも入っていません。

**中身を見るだけなら、[Excel](FabricPlanning_SampleData.xlsx)を開いてください。** 17シートで、画面に出す数字と、その元になる明細を確認できます。「全社の着地見込み」は、ほかのシートから数式で集めています。

## 1. どんな会社か

| 項目 | 設定 |
|---|---|
| 会社 | 国内5拠点と、海外子会社4社のコンサルティング会社 |
| 規模 | コンサルタント2,016名、単体の売上 約470億円、稼働率78.4%、売上（自社の要員分）に対する人件費の割合57.6% |
| 年度 | 4月から翌年3月。FY27は2026年4月〜2027年3月（SAPの年度では2026） |
| 間接部門 | 管理と支援の12部門。経営企画、経営管理、財務経理、人事、採用、人材開発、法務・コンプライアンス、社内IT、情報セキュリティ、総務・ファシリティ、マーケティング・広報、調達・パートナー管理 |
| 直接部門 | お客様を担当する10部門。どれもBU（事業の単位） |
| 拠点 | 東京本社、関西支社、中部支社、九州支社、北海道支社 |
| 海外子会社 | マレーシア社、タイ社（事業別PL）、インドネシア社、ベトナム社（BU別PL）。Workshopの途中で、フィリピン社を加える |

## 2. 現実に近づけたところ

| ところ | 内容 | 使うセッション |
|---|---|---|
| 季節の動き | 稼働率は、新人が入る4月と、休みが多い5月、8月に下がり、3月に上がる。採用費は1月、4月、7月、10月に多い。研修費は4〜5月に集中する。賃料は毎月同じ | 2、3 |
| 部門をまたぐつながり | 拠点が中途採用を1人増やすと、採用部門の採用費が310万円増える | 2、3 |
| よくある食い違い | 子会社の見込みと連結会計の数字に、4種類の差を入れた。賞与引当の見積もり、検収の時期、換算レートの種類、科目の違い | 4、5 |
| 会計の判断 | 総務の修繕費に、固定資産に計上すべき工事費が混ざっている | 2 |
| 呼び方の違い | 同じ年度を、SAPでは2026年度、社内ではFY27と呼ぶ。フィリピン社だけ、科目コードと科目名が英語 | 4、5 |
| 数え方の違い | FTEの数え方が、国によって違う。そのままでは、1人あたりの売上を比べられない | 4、5 |

## 3. ファイル

文字コードはUTF-8、区切りはカンマです。金額の列名に `_jpy` が付くものは円、`_local` が付くものは現地通貨です（マレーシア、タイ、フィリピンの子会社の計画とPLは千単位、インドネシアとベトナムは百万単位）。

### raw　元のシステムから取り出した想定のファイル

| ファイル | 行数 | 内容 |
|---|---:|---|
| `sap_cost_lines_to_2026-11.csv` | 16,452 | SAPのコスト明細。2025年4月〜2026年11月。列名は日本語 |
| `sap_cost_lines_2026-12.csv` | 817 | SAPのコスト明細。2026年12月。月の締めで追加される分 |
| `ledger_pl_SB01_2026-12.csv` | 31 | 連結会計の実績PL。マレーシア社、12月 |
| `ledger_pl_SB02_2026-12.csv` | 31 | 連結会計の実績PL。タイ社、12月 |
| `ledger_pl_SB03_2026-12.csv` | 31 | 連結会計の実績PL。インドネシア社、12月 |
| `ledger_pl_SB04_2026-12.csv` | 31 | 連結会計の実績PL。ベトナム社、12月 |
| `new_company_pl_SB05_2026-12.csv` | 13 | 新しく加わるフィリピン社のPL。現地の科目コードのまま |

### tables　Fabricに取り込む表

列名は英字、値は日本語です。

| ファイル | 行数 | 内容 | 列 | 使うセッション |
|---|---:|---|---|---|
| `dim_date` | 1,461 | 日付。FY25〜FY28 | `date`、`fiscal_year`、`sap_fiscal_year`、`fiscal_quarter`、`fiscal_period`、`month`、`month_label` | 全体 |
| `dim_org` | 32 | 組織。間接部門、直接部門、拠点、子会社 | `org_id`、`org_name`、`org_type`、`unit_type`、`currency`、`valid_from`、`valid_to` | 全体 |
| `dim_account` | 21 | 国内の科目 | `account_id`、`account_name`、`account_group`、`sort_no` | 2、4 |
| `dim_rank` | 6 | 職位 | `rank_id`、`rank_name`、`sort_no` | 3 |
| `dim_sub_account` | 17 | 子会社の共通の科目。`sign` は、売上が1、費用が-1 | `account_id`、`account_name`、`account_group`、`sign`、`sort_no` | 4 |
| `dim_person` | 37 | 担当者。入力、承認、確認する人 | `person_id`、`person_name`、`title`、`org_id` | 5 |
| `dim_report` | 9 | 帳票 | `report_id`、`report_name` | 5 |
| `fact_cost_lines` | 17,269 | 国内のコスト明細。rawのSAPの明細を、英字の列名にしたもの | `posting_date`、`document_no`、`org_id`、`account_id`、`amount_jpy`、`vendor`、`text` | 2、4 |
| `fact_cost_budget` | 2,256 | 国内の部門別、科目別、月別の予算 | `org_id`、`account_id`、`month`、`amount_jpy` | 2、3 |
| `fact_cost_forecast` | 1,504 | 12〜3月の見込み。`version` は、前回（入力前）と今回（入力後） | `version`、`org_id`、`account_id`、`month`、`amount_jpy` | 2、3 |
| `next_year_budget` | 12 | 来年度（FY28）の間接部門の予算。レビューごとの金額 | `org_id`、`org_name`、`fiscal_year`、`current_forecast_jpy`、`first_review_jpy`、`second_review_jpy`、`final_review_jpy` | 5 |
| `fact_site_actual` | 165 | 拠点の実績。33か月分 | `month`、`org_id`、`org_name`、`headcount`、`experienced_hires`、`utilization`、`own_revenue`、`labor_cost`、`partner_revenue`、`partner_cost`、`project_expense`、`site_profit` | 3 |
| `fact_site_rank_actual` | 990 | 拠点の実績の、職位別の内訳 | `month`、`org_id`、`org_name`、`rank_id`、`rank_name`、`headcount`、`utilization`、`own_revenue`、`labor_cost` | 3 |
| `fact_site_plan` | 101 | 拠点の予算、前回と今回の見込み、関西支社の案1と案2 | `org_id`、`org_name`、`version`、`month`、`headcount`、`experienced_hires`、`utilization`、`price_mil`、`labor_per_head_mil`、`own_revenue`、`labor_cost`、`partner_revenue`、`partner_cost`、`project_expense`、`site_profit` | 3 |
| `fx_rate` | 180 | 換算レート。期中平均、月末、予算 | `currency`、`month`、`rate_type`、`rate_jpy` | 2、4 |
| `sub_pl` | 1,116 | 子会社のPL（連結会計システムの想定）。4〜12月、事業別またはBU別 | `org_id`、`org_name`、`month`、`account_id`、`account_name`、`segment_id`、`segment_name`、`amount_local` | 4、5 |
| `sub_estimate` | 68 | 子会社の12月の見込み。科目別 | `org_id`、`org_name`、`month`、`account_id`、`account_name`、`amount_local`、`rate_type_used`、`rate_used` | 4、5 |
| `sub_plan` | 80 | 子会社の予算と見込み。月別、現地通貨 | `org_id`、`org_name`、`version`、`month`、`currency`、`unit`、`sales_local`、`direct_cost_local`、`common_cost_local`、`profit_local`、`rate_type`、`rate_jpy` | 2、3 |
| `sub_allocation` | 24 | 共通費の配賦率。変更前と変更後 | `org_id`、`org_name`、`segment_id`、`segment_name`、`version`、`allocation_rate` | 4 |
| `sub_kpi` | 4 | 子会社の人数とFTE。1人あたりの売上 | `org_id`、`org_name`、`month`、`employees`、`of_which_part_time`、`contractors`、`fte_reported`、`fte_definition`、`fte_standard`、`sales_mil_jpy`、`sales_per_fte_reported`、`sales_per_fte_standard` | 4、5 |
| `diff_reason` | 5 | 見込みと連結会計の差の理由 | `reason_id`、`org_id`、`org_name`、`account_id`、`account_name`、`month`、`diff_local`、`reason`、`reason_type`、`person_id`、`recorded_at` | 4、5 |
| `new_company_account_map` | 13 | フィリピン社の科目の対応表。始めの状態と答え | `org_id`、`local_account`、`local_account_name`、`account_id_at_start`、`account_id_answer`、`account_name_answer` | 4 |
| `org_change` | 7 | 組織変更。統合、分割、名称変更 | `change_id`、`change_type`、`old_org_id`、`old_org_name`、`new_org_id`、`new_org_name`、`ratio`、`effective_date` | 5 |
| `org_person` | 59 | 組織と担当者の対応 | `org_id`、`person_id`、`role` | 5 |
| `org_report` | 107 | 組織と帳票の対応 | `org_id`、`report_id` | 5 |
| `input_card_hq` | 13 | 入力カード（間接部門） | `org_id`、`org_name`、`account_name`、`month`、`previous_forecast`、`new_forecast`、`change`、`reason` | 2 |
| `input_card_site` | 15 | 入力カード（拠点） | `org_id`、`org_name`、`month`、`headcount_previous`、`headcount_new`、`experienced_hires_previous`、`experienced_hires_new`、`utilization_previous`、`utilization_new`、`price_mil`、`labor_per_head_mil`、`reason` | 3 |
| `next_year_site` | 20 | 来年度（FY28）の拠点の計画。今年度の着地、1st、2nd、Final。金額は百万円 | `org_id`、`org_name`、`fiscal_year`、`version`、`headcount`、`utilization`、`price_mil`、`labor_per_head_mil`、`own_revenue_mil`、`labor_cost_mil`、`partner_profit_mil`、`project_expense_mil`、`mgmt_adjustment_mil`、`site_profit_mil`、`target_profit_mil` | 3 |
| `input_card_budget` | 5 | 入力カード（来年度の予算） | `org_id`、`org_name`、`headcount_first`、`headcount_new`、`utilization_first`、`utilization_new`、`profit_first_mil`、`profit_new_mil`、`target_profit_mil`、`reason` | 3 |
| `kpi_adjust` | 4 | 子会社のFTE。報告された値と、調整後の値 | `kpi_id`、`org_id`、`org_name`、`month`、`kpi_name`、`reported_value`、`definition`、`adjusted_value_answer`、`reason_answer` | 4 |

### scene.json

企画書、Excel、設計書、手順書に出す数字を、1つにまとめたファイルです。文書の数字は、このファイルに合わせてあります。

## 4. 数字のつながり

[check_data.py](generate/check_data.py)が、CSVだけを読んで53項目を確かめます。主なものは次のとおりです。

- 拠点の売上は「要員数 × 稼働率 × 単価」、人件費は「要員数 × 1人あたりの人件費」と一致する。職位ごとの数字の合計は、拠点の数字と一致する
- 明細、予算、見込みを足し上げると、全社の着地見込み（6,301 → 6,060 → 6,019 → 5,982 → 5,952 → 5,874）になる
- 拠点の増員8名と、採用部門の採用費の増加（8名 × 310万円）が一致する
- 拠点の今年度の着地の合計（17,459）が、来年度の予算の出発点になる。来年度の利益は、要員数、稼働率、単価、1人あたりの人件費から計算した値と一致し、Finalの合計は目標（19,150）になる
- 子会社の現地通貨の計画を円に換算すると、全社の着地見込みの「海外子会社の営業利益」になる
- 照合で100万円以上の差が出るのは、理由を記録した8行だけになる
- マレーシア社の配賦率を変えても、営業利益の合計は変わらない

## 5. 作り直し方

```powershell
cd data
pip install pandas numpy xlsxwriter openpyxl pymupdf pywin32
python generate/export_data.py    # raw、tables、scene.jsonを作る
python generate/check_data.py     # CSVだけを読んで検算する
python generate/build_xlsx.py     # Excelを作る
python generate/check_xlsx.py     # Excelで計算し直して比べる（WindowsとExcelが必要）
```

乱数の種を固定しているので、同じ環境なら、何度作っても同じ数字になります。`export_data.py` は、`raw` と `tables` を消してから作り直します。手で直した内容は残りません。`generate/icons` は、Excelの見出しに入れるアイコンとロゴです（Microsoftの公式のもの）。

## 6. 自社の様式に合わせるとき

部門や科目を自社に合わせるときは、[gen_data.py](generate/gen_data.py)を直して作り直します。

| 変えるもの | 直す場所 |
|---|---|
| 部門の名前と数 | `HQ`（間接部門）、`BU`（直接部門）。組織変更の例の `org_change` にも、部門の名前を書いてある。`HQ` や `BU` を直しても変わらないので、一緒に直す |
| 拠点の名前 | `SITE` |
| 科目コードと科目名 | `ACC`（国内）、`SA`（子会社） |
| 部門と科目ごとの年度予算 | `BUD`（間接部門）、`BU`（直接部門は、部門の合計）。間接部門の来年度の予算は `REV` |
| 子会社と通貨 | `SUB`、`R12`（換算レート） |
| 子会社の事業とBUの名前、配賦率 | `SEG`、`ALLOC` |
| 入力カードの内容 | `CARD`、`WHY_SITE` |
| 帳票の名前と、載る部門 | `dim_report`、`org_report` |
| SAPの明細の列の並び | [export_data.py](generate/export_data.py)の `jp` |

間接部門を増やすときは、`BUD` と `REV` のほかに、`FAM` と `GIV`（担当者の姓と名）、`export_data.py` の `ST`（提出と確認の状況）にも、1部門分を足します。足りないと、エラーで止まります。

`export_data.py` で作り直し、`check_data.py` の検算を通したら、続けて、次のところも直します。検算にも、今の部門の数や、入力の例の合計を決めて書いた所があるので、一緒に直します。

**検算は、部門の名前の直し忘れには気づけません。** 名前を変えたら、元の名前で、このリポジトリの中を検索します。

**スクリプト**

| 変えたもの | 直す場所 |
|---|---|
| 部門 | [04_org_map.sql](../fabric/subsidiaries/sql/04_org_map.sql)の部門の一覧、[build_model.py](../fabric/planning/build_model.py)の `PAIRS`（担当者と部門の組）と、案2の計算（`HQ05` の採用費を減らす）。行の名前「今年度に減る採用費（採用部門）」は、[deploy_model.py](../fabric/planning/deploy_model.py)にも同じ文で書いてある |
| 部門の名前 | [report_def.py](../fabric/subsidiaries/build/report_def.py)の `slicer("change", …)` の始めの値（2か所）、[ontology_def.py](../fabric/subsidiaries/build/ontology_def.py)の説明にある部門名の例と、ルール「言葉の読みかえ」、[check.py](../fabric/subsidiaries/build/check.py)の `type2`（組織変更の集計の確認）、[build_xlsx.py](generate/build_xlsx.py)の説明の文とグラフ |
| 拠点 | `build_model.py` の「案の値」（関西支社の `ST02` を使っている） |
| 科目 | [02_seed.sql](../fabric/subsidiaries/sql/02_seed.sql)の `account_list` |
| 通貨 | `build_model.py` と `nb_sample_setup` の `UNIT`（千単位か、百万単位か） |
| 子会社の事業とBU、配賦率 | `02_seed.sql` の `sub_allocation` |
| 部門、科目、数字のどれか | Ontologyの問題と正解（[eval](../fabric/subsidiaries/eval/)）。今の名前と数字で作ってあるので、作り直す |
| 年度と、締めの月 | 直す所が、いちばん多い。[構築手順](../docs/build-guide/index.html)の付録「会社、組織、年度が変わるときに直す所」の一覧 |

直した後は、練習用のワークスペースの空のフォルダーで、構築手順の手順2から通し、画面の数字が `scene.json` と合うことを確かめてください。くわしくは、構築手順の「自社の様式に合わせて変えるところ」にあります。

**文書**

合計の数字も変わるので、企画書、配布シート、参加者用の手順書、進行ガイド、投影スライド、効果の試算表、設計書、READMEの数字と名前は、`scene.json` を見ながら、手で直します。操作手順の文は `docs/step-guide/steps/`、構築手順の文は `docs/build-guide/` のファイルを直し、`build.py` で作り直します。画面の写真（`docs/step-guide/shots/`、`fabric/planning/screens/`、`fabric/subsidiaries/screens/`）は、作り直した環境で撮り直します。
