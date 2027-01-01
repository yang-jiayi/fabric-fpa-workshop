# Fabricで作るもの

Workshopで使うFabricの画面、データ、処理を作るためのフォルダーです。設計と、開く前に確かめることは[Workshop設計書](../docs/workshop-design.md)、始めから作る手順は[構築手順（HTML）](../docs/build-guide/index.html)、データは[サンプルデータの説明](../data/README.md)にあります。

## 0. 作るものと、始めの状態への戻し方

| もの | 使うセッション | 説明 |
|---|---|---|
| 計画シート | 2、3 | [planning/README.md](planning/README.md) |
| 部門別コストレポート | 4のF | [planning/README.md](planning/README.md) |
| 照合とPL、Ontology | 4のA〜E、5 | [subsidiaries/README.md](subsidiaries/README.md) |
| 変更の表（差の理由、配賦率、対応表、KPIの調整の4つのシート） | 4の体験 | [subsidiaries/README.md](subsidiaries/README.md) の8章 |

それぞれの説明には、進行役の操作、合うはずの数字、時間の目安が入っています。進行役用です。当日の答えが入っています。

始めの状態に戻すときは、`計画シートを元に戻す`（約4分）と、`nb_sample_setup`（約1分）を使います。`nb_sample_setup` の後は、`変更の表` の4つのシートで「Refresh」を1回ずつ押します。

開く前に、参加者と同じ権限のアカウントで、画面を開いて操作してください。確かめることは、[設計書の7章](../docs/workshop-design.md#7-開く前に自分の環境で確かめること)にあります。

## 1. 作る場所

| 項目 | 内容 |
|---|---|
| ワークスペース | 自分のものを使う。IDと名前を、動かす前にスクリプトに書く（下の表） |
| フォルダー | `Fabric Plan` / `Workshop` の2段。先に画面で作っておく。別の名前にするときは、`tools/fabapi.py` の `FOLDER_PATH` も同じ名前にする |
| 容量 | F32かF64。大きさの選び方は、[設計書の1.6](../docs/workshop-design.md#16-容量と費用)にある |
| Planの保存先 | OneLake（ワークスペースの設定「Store new Plan items in OneLake」をオンにする。新しいエンジンで、プレビュー）。変えられるのは、テナントの管理者から委任を受けた、ワークスペースの「管理者」だけ |
| 管理者に頼む設定 | [設計書の5.4](../docs/workshop-design.md#54-管理者にお願いする設定)の表 |

**動かす前に、書きかえる値**

リポジトリの中では、環境ごとに変わる値が `〈 〉` の印になっています。印が残ったまま動かすと、Fabricにつなぐ前に止まり、どのファイルの、どこに、何を入れるかを表示します。

| 値 | 書きかえる場所 | 見つけ方 |
|---|---|---|
| `〈テナントのID〉` | `tools/fabapi.py` の `TENANT` | Microsoft Entra管理センターの「概要」にある「テナントID」。PCから動かすときだけ使う |
| `〈ワークスペースのID〉` | `tools/fabapi.py` と `planning/build_plan.py` の `WORKSPACE` | ワークスペースを画面で開いたときのURLの、`groups/` の後ろの36文字 |
| `〈ワークスペースの名前〉` | `planning/build_plan.py` の `semanticModelWorkspaceName`、`subsidiaries/build/plan_def.py` の `workspaceName` | 画面の表示どおり。`plan_def.py` は、書きかえた後に動かす |

`planning/plan/` と `planning/report/` にある `〈セマンティックモデルのID〉` は、書きかえません。作るときに、スクリプトが入れます。

新しいエンジンの動きは、前のエンジンと、次のところが違います。

- `__fabric_plan_sys` は作られません。閲覧者のための接続（Set up connection）も要りません。
- 計画シートの書き戻し先は、OneLakeにします。書き戻した数字は、最初は誰も読めません（[公式の説明](https://learn.microsoft.com/en-us/fabric/iq/plan/planning-how-to-manage-onelake-security)）。
- セルごとの変更履歴（Audit cell history）と、版の固定（Snapshots）が使えます。
- PowerTableには、前のエンジンと同じく、SQLデータベースが必要です。

Ontologyのために国外での処理を許可する設定は、日本の容量で使うときに要ります。容量が米国にあるときは、要らない見込みです。

## 2. 作るものと名前

技術的なものは英字、参加者が見るものは日本語の名前にします。

| 名前 | 種類 | 使うセッション | 置くフォルダー |
|---|---|---|---|
| `lh_sample_workshop` | レイクハウス | 4、5 | `02_データと処理` |
| `sqldb_sample_workshop` | SQLデータベース（PowerTable用） | 4、5 | `02_データと処理` |
| `nb_sample_load`、`pl_sample_monthly` | ノートブック、パイプライン | 4 | `02_データと処理` |
| `nb_sample_upload`、`pl_sample_upload` | 連結会計システムに登録するファイルを作るノートブック、パイプライン | 4のD | `02_データと処理` |
| `sm_sample_cost_plan` | セマンティックモデル1 | 2、3、4のF | `02_データと処理` |
| `sm_sample_subsidiary` | セマンティックモデル2 | 4 | `02_データと処理` |
| `sm_sample_subsidiary_copy`、`事業別PLのコピー` | 計算式と様式の変更を見せるための、モデルとレポートのコピー | 4のE | `02_データと処理` |
| `act_sample_files` | ファイルの到着で動くルール。止めてある | 4 | `02_データと処理` |
| `nb_sample_setup` | セッション4の状態を戻すノートブック | 準備 | `02_データと処理` |
| `計画シートを元に戻す` | セッション2、3の状態を戻すノートブック | 準備 | `02_データと処理` |
| `ont_sample_mgmt` | Ontology | 5 | `02_データと処理` |
| `計画シート` | Plan | 2、3 | `01_参加者が見る画面` |
| `変更の表` | Plan（PowerTable） | 4、5 | `01_参加者が見る画面` |
| `部門別コストレポート` | レポート | 4のF | `01_参加者が見る画面` |
| `照合とPL` | レポート | 4のA〜D | `01_参加者が見る画面` |

## 3. 守ること

- 作る、直す、消すのは、上のフォルダーの中で、自分たちが作ったものだけにします。
- テナント、容量、ワークスペースの設定と、アクセス権は、スクリプトでは変えません。必要なときは、管理者に頼みます（[設定の一覧](../docs/workshop-design.md)の5章）。
- PCから動かすときのサインインは、始めに1回だけ行います（`docs/build-guide/steps.py signin`）。トークンは、画面にもファイルにも出しません。
- 実在の会社の数字と、利用者のメールアドレスを、このリポジトリのファイルに書きません。
- 数字は、`data/scene.json` と一致させます。合わないときは、画面を合わせるのではなく、原因を調べます。

## 4. 道具

| ファイル | 使い方 |
|---|---|
| `tools/fabapi.py` | Fabric、Power BI、OneLakeのAPIを呼ぶ。`python fabric/tools/fabapi.py` で、ワークスペースとフォルダーの中身を表示する |

## 5. フォルダー

| フォルダー | 内容 |
|---|---|
| `planning/` | セッション2と3（モデル1、計画シート、部門別コストレポート） |
| `subsidiaries/` | セッション4と5（レイクハウス、パイプライン、モデル2、PowerTable、照合とPL、Ontology）。`subsidiaries/eval/` は、Ontologyの答えの正しさを測る問題と、採点の道具 |
| `tools/` | 共通の道具 |

`planning/` と `subsidiaries/` には、作り方、合うはずの数字、始めの状態への戻し方を書いた `README.md` と、画面写真（`screens/`）があります。画面の写真は、説明用に加工してあります。
