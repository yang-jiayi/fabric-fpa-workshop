# 操作手順（Step by Step、HTML）

画面の操作を、1つずつ、写真つきで追える手順書です。どちらも、1つのファイルだけで開けます。ダウンロードして、Microsoft EdgeかGoogle Chromeで開いてください。

| ファイル | 使う人 | 中身 |
|---|---|---|
| `workshop-step-guide.html` | 参加者 | 使い方、当日の操作、画面での作り方、困ったとき |
| `workshop-step-guide-facilitator.html` | 進行役 | 進行役用です。当日の答えが入っています。上に加えて、進行役の補足、進行役が開く画面の一覧、始めの状態への戻し方もあります |

2つは、同じ元から作ります。画面の写真は、説明用に加工してあります。

## 1. 元になるもの

| 場所 | 中身 |
|---|---|
| `steps/<id>.json` | 手順。1ファイルが1ページ |
| `shots/<章>/<名前>.jpg` | 写真。枠や文字は描き込まない |
| `fixed.py` | 手順ではないページ（使い方、役割、問いとの対応、Fabric Planningの向き・不向き、画面のアドレス、困ったとき、用語）と、サインインの手順、章の終わりに足す文（`AFTER`） |
| `guide.py` | JSONの読み込みと確かめ。組ごとの数字の表（`card`） |
| `build.py`、`style.css`、`app.js` | 組み立て、見た目、動き |
| `art.py` | 見た目の部品（章の色、布の織り目、アイコン、写真の題、始めのページの帯）。直し方は5章 |
| `check.py`、`check_screen.py` | 中身の確かめ、画面と動きと印刷の確かめ |
| `addresses.json` | 自分の環境の、画面のアドレス。なくても作れる（下の「画面のアドレス」）。リポジトリには入れない |

## 2. 作り方と、確かめ方

要るものは、Python 3.12と、`pillow`、`playwright`、`pymupdf`、Microsoft Edgeです。Fabricにはつながりません。

```powershell
$env:PYTHONUTF8 = "1"
python docs/step-guide/build.py          # 2つのHTMLを作る。直す所と、写真のない手順も出る
python docs/step-guide/check.py          # 中身を調べる
python docs/step-guide/check_screen.py   # 3つの幅、枠の位置、文字の読みやすさ、動き、印刷を調べる（15分ほど）
```

書きかけのものを見るときは、出力先をリポジトリの外にします。

```powershell
python docs/step-guide/build.py --out <リポジトリの外のフォルダー>
```

- 写真のない手順だけを一覧にするとき：`python docs/step-guide/check.py --missing`
- 全部のページを写真に撮って、目で見るとき：`python docs/step-guide/check_screen.py --look <リポジトリの外のフォルダー>`
- 1つの版だけ、一部のページだけを調べるとき：`--edition participant`（または `facilitator`）、`--only <idの始め>`
- 写真は、WebPという形に変えて埋め込みます。PCによって、できたファイルの大きさが少し変わることがあります

**画面のアドレス**

進行役用の「画面のアドレス」のページは、始めは、画面の名前だけの一覧です。このフォルダーに `addresses.json` を次の形で作ってから `build.py` を動かすと、名前がリンクになります。アドレスにはワークスペースのIDが入るので、`addresses.json` と、作り直したHTMLは、公開しているリポジトリに入れません。

```json
{
  "計画シート": "https://app.fabric.microsoft.com/groups/〈ワークスペースのID〉/plans/〈アイテムのID〉?experience=fabric-developer",
  "変更の表": "https://app.fabric.microsoft.com/groups/〈ワークスペースのID〉/plans/〈アイテムのID〉?experience=fabric-developer"
}
```

書ける名前は、`fixed.py` の `SCREENS` にあるものです。ない名前は、リンクになりません。

## 3. 手順のJSON

```json
{
  "id": "s2-hq-input", "chapter": "s2", "order": 20,
  "title": "見込みを入力する", "role": "担当者", "questions": ["①"], "edition": "both",
  "goal": "{部門}の見込みと理由を入れます。", "before": "「間接部門見込み」を開いている",
  "steps": [
    {"short": "数字を入れる",
     "do": "「採用費」の1月のマスをダブルクリックし、「114.9」と入れて、Enterキーを押します。",
     "copy": ["114.9"], "card": "hq-input",
     "shot": {"file": "s2/hq-input-02.jpg", "alt": "採用費の1月に114.9を入れたところ",
              "box": [[812, 431, 74, 24]], "crop": [216, 86, 1000, 520], "team": 1},
     "check": "右上に「Values saved」と出ます。",
     "note": "入力できる形にならないときは、もう一度ダブルクリックします。",
     "facilitator": "進行役だけへの補足"}
  ],
  "result": "終わったときの状態"
}
```

**ページ**

| 項目 | 中身 |
|---|---|
| `id` | 小文字の英数字と `-`。ほかのページから `[文](#id)`、手順の番号まで指すときは `[文](#id-3)` で移動できる |
| `chapter` | `s2` `s3` `s4` `s5` `make-plan` `make-forecast` `make-budget` `make-table` `make-load` `make-report` `make-ontology` `reset` |
| `role` | `担当者` `経営管理` `進行役` `全員` `作る人`。2つあるときは `["担当者", "経営管理"]` |
| `teams` | その組だけが行うとき。例 `[1, 2, 3, 4]` |
| `edition` | `both` か `facilitator`（進行役用だけ） |
| `order` `questions` `goal` `before` `tables` `result` `facilitator` | 省ける |

**手順（`steps`）**

| 項目 | 中身 |
|---|---|
| `do` | 1つの操作。必ず書く |
| `short` | 14文字くらいまでの見出し。右の一覧と検索に出る |
| `copy` | 入力する文字。押すとコピーできる |
| `card` | 組ごとに違う数字の表。名前だけを書く（下の表） |
| `check` `note` `facilitator` | 確かめること、メモ、進行役だけへの補足 |
| `tables` | `{"title", "head", "rows", "note"}` のくり返し |
| `teams` `edition` | ページと同じ |

**写真（`shot`）**。位置は、元の写真のピクセルで `[左, 上, 幅, 高さ]`

| 項目 | 中身 |
|---|---|
| `file` `alt` | 必ず書く |
| `box` | 押す所や、見る所の枠。くり返しで書く |
| `crop` | 切り抜き。幅を1,000以下にすると、等倍で読める。付けないと、枠のまわりを出し、押すと全体が出る |
| `mask` | 両方の版で灰色に塗る所。ID、URL、人の名前 |
| `answer` | 参加者用だけ灰色に塗る所。予想の答え |
| `team` | 写真に写っている組の番号 |

**`card` の名前**。数字は `data/tables`、`data/scene.json`、`fabric/subsidiaries/README.md` から作る

| 場面 | 名前 |
|---|---|
| 間接部門の見込み | `hq-input` `hq-reason` `hq-wrong` `hq-return` |
| 拠点の見込み | `site-input` `site-check` |
| 来年度の予算 | `budget-input` `budget-reason` `budget-check` |
| KPIの調整 | `kpi-adjust` |
| 変更の表 | `diff-reason` `allocation` `allocation-check` `account-map` |

**文の中で使えるもの**：`**強調**`、`` `名前` ``、`[文](#id)`、`{部門}` `{拠点}` `{子会社}`（選んだ組の名前に変わる）、`\n`（行を変える）。「」で囲んだ画面の言葉は、自動で太くなる。

## 4. 書くときの決まり

- 1つの操作に、1枚の写真を付ける。枠は、写真ではなく `box` で付ける
- 時刻と、かける時間は書かない。時間割が変わることがあるため
- 「だれ」は「誰」と書く（`check.py` が止める）
- 組ごとに違う数字は、文に書かず `card` で出す
- ID、URL、人の名前が写った所は、`mask` で塗る。塗ってから埋め込むので、元の字はファイルに残らない
- 進行役だけに伝えることと、予想の答えは、`facilitator` か `edition` で分ける
- 「Fabric Planningの向き・不向き」の文は、リポジトリの `README.md` か、設計書の1.8と同じ文にする（`fixed.py` の `FIT`）。2つの表は、作るときに、そこから読む。先にREADMEか設計書を直し、`build.py` を動かす
- 画面の英語は「」で囲む。意味は、`fixed.py` の「画面の言葉」に足す。足りないものは、`check.py` が一覧にする

## 5. 見た目を直すとき

見た目は、[README](../../README.md)の図（`docs/readme/build_art.py`）に合わせています。部品と、直す場所は、次のとおりです。

| 部品 | 直す場所 |
|---|---|
| 色の値 | `style.css` の始めの `:root` と `[data-c=…]`。READMEの図の色を変えたら、ここも同じ値にする。違うと、`check.py` が止める |
| 章の色（緑、黄緑、青、黄） | `art.py` の `COLOR` |
| 章とページの見出しに並ぶアイコン | `art.py` の `USES` と `PAGE_USES`。手順のページは、写真に出る順で、自動で決まる |
| 写真の題（画面の名前とアイコン） | `art.py` の `SCREENS`。写真のファイル名で決まる。新しい写真を足して、合う行がないと、`check.py` が止める |
| 布の織り目とリボン | `art.py` の `tokens` |
| 始めのページの帯 | `art.py` の `orbit`、`style.css` の `.hero` |
| 始めのページに入れる、作った人の名前 | `build.py` の `AUTHOR` |
| READMEの図を載せる | `fixed.py` で `art.picture("図の名前", "図の説明")` と書く。今は、`types`、`company`、`fit` の3つ。`journey` には、予想の答え（案2の場合の利益）が入っているので、参加者用に載せない |

- アイコンは、`docs/readme/icons/` のもの（Microsoftの公式）を使う。切る、回す、形を変えることはしない。近くに、名前を書く
- 読む所（手順の文、表）は、白い背景に濃い文字のままにする
- 文字と背景の明るさの差は、4.5：1以上にする。見出しの文が、光やリボンの上を通るので、`check_screen.py` が、3つの幅で測る
- 動くのは、始めのページと、ページの見出しだけ。動きを減らす設定のときと、印刷では、止まる
- 印刷でも、同じ色で出る。紙のときだけ、織り目を小さなPNGに替え、大きな番号を1色にしている
