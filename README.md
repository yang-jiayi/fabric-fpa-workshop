<p align="center">
  <img src="docs/readme/hero.svg" width="100%" alt="Fabric Planning Workshop。月次と予算の仕事を、4時間で、実際の画面で動かして、何で作るか、作る価値があるかを決める">
</p>

<p align="center">
  <a href="#全体の構成"><img src="docs/readme/nav-architecture.svg" height="38" alt="全体の構成"></a>
  <a href="#シナリオ"><img src="docs/readme/nav-scenario.svg" height="38" alt="シナリオ"></a>
  <a href="#ontology"><img src="docs/readme/nav-ontology.svg" height="38" alt="Ontology"></a>
  <a href="#資料"><img src="docs/readme/nav-materials.svg" height="38" alt="資料"></a>
  <a href="#環境を作る"><img src="docs/readme/nav-rebuild.svg" height="38" alt="環境を作る"></a>
  <a href="#開く前の確認"><img src="docs/readme/nav-check.svg" height="38" alt="開く前の確認"></a>
</p>

経営管理（FP&A）の月次と予算の仕事を、Microsoft Fabric Planningの実際の画面で動かして確かめる、4時間のWorkshopです。企画書、当日使う資料、サンプルデータ、Fabricの画面の定義が、すべて入っています。1つの架空の会社を題材に、入力した数字が、全社の着地見込み、照合、差の理由の確認へ、続いていきます。

<img src="docs/readme/stats.svg" width="100%" alt="4時間のWorkshop。4つの業務の28工程を整理。Fabricに作るアイテム18個。架空のデータ30表。写真つきの操作260手順。AIの答えの正しさ95%（114問での目安）">

> [!NOTE]
> 会社、人の名前、数字は、すべて架空のものです。独立して作った教材で、Microsoftの公式の教材ではありません。
>
> 参加する方が使うものは、[資料](#資料)の章の始めにあります。

<table>
  <tr><th nowrap>開くときの目安</th><th>内容</th></tr>
  <tr><td nowrap>人</td><td>参加者は10名まで（2人1組）。進行役1名、補助者2名</td></tr>
  <tr><td nowrap>準備</td><td>3週間前から。環境とアカウントを用意し、4時間の通しのリハーサルをする（<a href="docs/materials/FabricPlanning_FacilitatorGuide.docx">進行ガイド</a>の2章）</td></tr>
  <tr><td nowrap>環境</td><td>Microsoft Fabricの容量（F32かF64）。<b>1回開くときの目安は、約11万円（東日本）、約9.4万円（米国西部2）</b>。F32を1日だけ動かして、その日のうちに止める場合で、計画シートを使う人の分（30日使える）と、F32の1日分を合わせた金額（進行役1名と参加者10名）。準備の日も動かすと、1日につき約2.6万円（米国西部2は、約2.2万円）が加わる。止めずに1か月動かすと、約78万円（米国西部2は、約67万円）。2026年12月24日の公開価格（従量）で計算した目安で、契約で変わる。内訳は、<a href="docs/workshop-design.md">設計書</a>の1.6</td></tr>
  <tr><td nowrap>開く前の確認</td><td>練習用のワークスペースに最後まで作り、参加者と同じ権限のアカウントで試す（<a href="#開く前の確認">開く前の確認</a>の章）</td></tr>
</table>

## このWorkshopで決めること

半日（4時間）で、4つの業務をそれぞれ何で作るか、作る価値があるかを判定し、PoCの計画を決めます。製品の機能の順ではなく、仕事の順に進めます。

<table>
  <tr><th align="center" nowrap></th><th>終わったときに決まっていること</th><th nowrap>その場で作るもの</th></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/plan.svg" width="34" alt=""></td><td>4つの業務を、それぞれ何で作るか</td><td nowrap>判定シート</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/report.svg" width="34" alt=""></td><td>作る価値があるか（減る作業時間と、かかる費用）</td><td nowrap>効果の試算表</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/ontology.svg" width="34" alt=""></td><td>業務で使う言葉の意味</td><td nowrap>用語集の第1版</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/workspace.svg" width="34" alt=""></td><td>ほかの業務に広げるときの見分け方と、候補の業務</td><td nowrap>3つの型の見分け方</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/fabric.svg" width="34" alt=""></td><td>PoCの題材、範囲、担当者、合格の目安</td><td nowrap>PoCの計画</td></tr>
</table>

### 4つの問いに、画面で答える

題材にするのは、①部門別コストの月次管理、②子会社の月次報告、③子会社のPL作成（事業別、BU別）、④予算と見込みの管理、の4つです。BUは、事業をまとめた単位（ビジネスユニット）です。

| 問い | 画面で見せること（数字はセッション） | 扱わないこと |
|---|---|---|
| ① 部門の見込みを、ファイルを配らずに集められるか？ | 2：間接部門の入力、提出、承認、集計<br>4のF：自部門だけが見える直接部門のレポート | 会計システムとの直接の接続 |
| ② 子会社の見込みと、連結会計の数字の違いを、すぐに見つけて、理由まで残せるか？ | 2：子会社の見込みの収集<br>4のA：連結会計の数字との照合<br>4のC、D：KPIの調整と、登録用のファイル<br>5のA：差の理由の確認 | 会計システム、KPI管理表との直接の接続 |
| ③ 事業ごとの利益を、毎月自動で出せるか。配賦率や様式が変わったとき、自分たちで直せるか？ | 4のB：同じデータから作る、事業別とBU別のPL<br>4のC：配賦率と対応表の変更<br>4のE：計算式と様式の変更 | 会計システムとの直接の接続 |
| ④ 人数や稼働率を変えたときの利益を、その場で比べて、予算を決められるか？ | 3：月次の見込み、案の比較、来年度の予算<br>5のB：組織変更の影響 | PPTの説明資料の作成 |

### 業務は、3つの型に分かれる

<img src="docs/readme/types.svg" width="100%" alt="集める型は、人が判断して、数字を入れる業務。Fabric Planningで作る。作って届ける型は、数字がもうあって、見るだけの業務。Data FactoryとPower BIで作る。たどる型は、理由や影響を表をまたいで調べる業務。Ontologyで作る">

同じFabricでも、業務の性質によって、向いている機能が違います。この見分け方を覚えておくと、ほかの業務に広げるときも、同じ質問で選べます。

### Fabric Planningが向いているのは、4つの業務の一部だけ

<img src="docs/readme/fit.svg" width="100%" alt="28の工程を、何で作るか。Fabric Planningで作るのは11（部門別コスト3、子会社の月次報告3、子会社のPL作成0、予算と見込みの管理5）、Data Factory、Power BIなどで作るのは16、人が決めるのは1">

4つの業務を、すべてFabric Planningで作ることは、お勧めしません。向いているのは、人が数字を入れて、確認して、決めるところです。数字を取り込む、加工する、見るだけのところは、Data FactoryとPower BIで作ります。組み合わせれば、4つの業務は、どれも改善を見込めます。

| Fabric Planningの仕様 | 4つの業務で困ること | 代わりに使うもの |
|---|---|---|
| 業務システムからの定期的な取り込みは、Data Factoryの役割。Fabric Planningの画面でのファイルの取り込みは、毎回、手で行う | Fabric Planningだけでは、①〜③のデータの準備が、毎月の手作業のまま残る | Data Factory（決まった時刻に、自動で取り込む） |
| 保存先は、Fabricの中だけ（SQLデータベースかOneLake） | ②で直した数字を、会計システムに直接は書き込めない | Data Factory（登録用のファイルを作る） |
| 見るだけの人にも、1人ずつ費用がかかる | ①の直接部門と③は、見るだけで、入力をしない | Power BI（F64以上の容量なら、見るだけの人に有料のライセンスは要らない） |
| 明細の加工と突き合わせには向かない。人が数字を見て、直すための画面で、読み込めるマスの数にも上限がある | ②の照合と③の加工は、明細を読み込んで、決まった計算をくり返す | Data Factory、Power BI（自動で動かす） |

業務ごとの判定、見分ける3つの質問、17の処理の判定は[企画書](docs/proposal/FabricPlanning_Workshop_Proposal.docx)の2章、出典は[設計書](docs/workshop-design.md)の1.8にあります。

### 28の工程は、どう変わるか

<img src="docs/readme/process28.svg" width="100%" alt="4つの業務の28工程のうち、手作業がなくなるのは10、画面での入力と承認に変わるのは10、人の判断が残るのは4、相手の仕様で決まるのは4">

上の「何で作るか」とは、分け方が違います。Fabric Planningで作る11の工程は、「画面での入力と承認に変わる」10と、入力した数字から自動で計算される「④の全社の合計」です。「人の判断が残る」4のうち、3つは、Power BIなどの画面を見て判断します。

### ほかの製品と比べるときの、選び方

<img src="docs/readme/choose.svg" width="100%" alt="製品の選び方。人が数字や表を入れたり直したりするか（いいえなら、Power BIだけで作る）、クラウドのサービスを使えるか（いいえなら、社内で動く製品を探す）、取り込みや照合、レポートも直すか（いいえなら、専用の製品とも比べる）、入力の画面はブラウザーでよいか（いいえなら、組み合わせて作る）。4つとも「はい」なら、Microsoft Fabricが合う">

予算や見込みの管理には、専用の製品もあります。どれを土台にするかは、4つの質問で選べます。Fabricの違いは、入力だけでなく、取り込み、照合、レポートまでを、1つの土台で作れることと、公開されている価格で、費用を先に計算できることです。入力の画面がExcelそのものであることや、社内のサーバーで動かすことが条件なら、ほかの製品のほうが合います。

迷うときは、同じ題材と、同じ物差しで、両方を試します。8つの物差しは、[企画書](docs/proposal/FabricPlanning_Workshop_Proposal.docx)の2章にあります。この選び方は、Fabricの側からまとめたものです。ほかの製品の仕様は、提供元の資料で確かめてください。

<img src="docs/readme/divider.svg" width="100%" alt="">

## 全体の構成

<img src="docs/readme/architecture.svg" width="100%" alt="全体の構成図。サンプルデータはモデル1に入り、計画シートと部門別コストレポートで使う。連結会計のファイルはレイクハウスに置き、パイプラインで取り込んで照合し、モデル2から照合とPLのレポートに出る。人が直す数字は、変更の表からSQLデータベースに保存され、レポートと登録用のファイルに反映される。Ontologyは、レイクハウスの12の表に結び付け、日本語の質問に答える">

数字の通り道は、色で分けています。

- **緑（セッション2、3）**：計画を集める道。担当者が計画シートに入れた数字が、その場で全社の合計になります
- **黄色（セッション4）**：照合する道。連結会計システムから取り出した想定のファイルを置くと、見込みとの差が一覧に出ます
- **黄緑（セッション4）**：人が直す道。経営管理が「変更の表」で直した数字は、データベースに残り、レポートと、連結会計システムに登録するファイルに反映されます
- **青（セッション5）**：たずねる道。言葉と関係を決めておくと、日本語の質問に、数字と根拠で答えます

### 使う機能と、選んだ理由

<table>
  <tr><th align="center" nowrap></th><th nowrap>機能</th><th>使う所</th><th>選んだ理由</th></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/plan.svg" width="40" alt="Plan"></td><td nowrap><b>Fabric Planning</b><br>（計画シート、PowerTable）</td><td>入力、承認、案の比較、値と対応表の変更</td><td>人が数字を入れる業務に向く。誰が、いつ、いくらに変えたかが残る</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/data_factory.svg" width="40" alt="Data Factory"></td><td nowrap><b>Data Factory</b><br>（パイプライン）</td><td>ファイルの取り込み、登録用のファイル作り</td><td>決まった処理を、毎月同じように動かせる</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/power_bi.svg" width="40" alt="Power BI"></td><td nowrap><b>Power BI</b><br>（モデル、レポート）</td><td>照合の一覧、事業別とBU別のPL、部門別のコスト</td><td>見るだけの人に、Excelを配らずに届けられる</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/data_engineering.svg" width="40" alt="Data Engineering"></td><td nowrap><b>レイクハウス、ノートブック</b></td><td>表とファイルの置き場所、円への換算、照合の計算</td><td>元のファイルと、整えた表を、同じ場所に置ける</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/databases.svg" width="40" alt="Databases"></td><td nowrap><b>SQLデータベース</b></td><td>配賦率、対応表、差の理由、KPI</td><td>PowerTableが、人の直した値を保存する先</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/ontology.svg" width="40" alt="Ontology"></td><td nowrap><b>Ontology</b>（プレビュー）</td><td>差の理由と、組織変更の影響の質問</td><td>いくつもの表をまたぐ質問に、1回で答えられる</td></tr>
</table>

<details>
<summary><b>Fabricに作る18個のアイテムを見る</b></summary>
<br>

<table>
  <tr><th align="center" nowrap></th><th nowrap>名前</th><th>種類</th><th>役割</th><th align="center" nowrap>セッション</th></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/plan.svg" width="30" alt=""></td><td nowrap><code>計画シート</code></td><td>Plan</td><td>9枚のシート。入力、承認、締め、案の比較、来年度の予算</td><td align="center" nowrap>2、3</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/semantic_model.svg" width="30" alt=""></td><td nowrap><code>sm_sample_cost_plan</code></td><td>セマンティックモデル</td><td>国内のコスト、拠点、来年度の予算の数字の元</td><td align="center" nowrap>2、3、4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/report.svg" width="30" alt=""></td><td nowrap><code>部門別コストレポート</code></td><td>レポート</td><td>部門ごとの実績と予算、明細</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/lakehouse.svg" width="30" alt=""></td><td nowrap><code>lh_sample_workshop</code></td><td>レイクハウス</td><td>表とファイルの置き場所</td><td align="center" nowrap>4、5</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/pipeline.svg" width="30" alt=""></td><td nowrap><code>pl_sample_monthly</code></td><td>パイプライン</td><td>子会社のファイルの取り込みを動かす</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/notebook.svg" width="30" alt=""></td><td nowrap><code>nb_sample_load</code></td><td>ノートブック</td><td>円に換算し、見込みと比べ、差の理由の行を作る</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/semantic_model.svg" width="30" alt=""></td><td nowrap><code>sm_sample_subsidiary</code></td><td>セマンティックモデル</td><td>子会社の照合とPLの計算式。表を直接読む</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/report.svg" width="30" alt=""></td><td nowrap><code>照合とPL</code></td><td>レポート</td><td>照合の一覧、事業別PL、BU別PL、KPI</td><td align="center" nowrap>4、5</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/sql_database.svg" width="30" alt=""></td><td nowrap><code>sqldb_sample_workshop</code></td><td>SQLデータベース</td><td>人が直した値の保存先</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/plan.svg" width="30" alt=""></td><td nowrap><code>変更の表</code></td><td>Plan（PowerTable）</td><td>差の理由、配賦率、対応表、KPIを直す画面</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/pipeline.svg" width="30" alt=""></td><td nowrap><code>pl_sample_upload</code></td><td>パイプライン</td><td>連結会計システムに登録するファイルを作る処理を動かす</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/notebook.svg" width="30" alt=""></td><td nowrap><code>nb_sample_upload</code></td><td>ノートブック</td><td>直した行だけを選び、CSVにする</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/semantic_model.svg" width="30" alt=""></td><td nowrap><code>sm_sample_subsidiary_copy</code></td><td>セマンティックモデル</td><td>計算式を変えて見せるときのコピー</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/report.svg" width="30" alt=""></td><td nowrap><code>事業別PLのコピー</code></td><td>レポート</td><td>帳票の様式を変えて見せるときのコピー</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/real_time_intelligence.svg" width="30" alt=""></td><td nowrap><code>act_sample_files</code></td><td>Activator</td><td>ファイルが届くと、取り込みを動かす。始めは止めてある</td><td align="center" nowrap>4</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/ontology.svg" width="30" alt=""></td><td nowrap><code>ont_sample_mgmt</code></td><td>Ontology</td><td>言葉と関係。日本語の質問に答える</td><td align="center" nowrap>5</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/notebook.svg" width="30" alt=""></td><td nowrap><code>nb_sample_setup</code></td><td>ノートブック</td><td>表を作る。セッション4を、始めの状態に戻す</td><td align="center" nowrap>準備</td></tr>
  <tr><td align="center" nowrap><img src="docs/readme/icons/notebook.svg" width="30" alt=""></td><td nowrap><code>計画シートを元に戻す</code></td><td>ノートブック</td><td>セッション2と3を、途中の6つの状態に戻す</td><td align="center" nowrap>準備</td></tr>
</table>

定義、作り方、合うはずの数字は、[fabric](fabric/README.md)にあります。

</details>

<img src="docs/readme/divider.svg" width="100%" alt="">

## シナリオ

<img src="docs/readme/company.svg" width="100%" alt="題材の会社は、架空のコンサルティング会社「サンプル社」。国内5拠点の利益から、12の間接部門と10の直接部門の費用を引き、海外子会社4社の利益を足すと、全社の営業利益になる">

題材は、架空のコンサルティング会社「サンプル社」です。コンサルタント2,016名、単体の売上 約470億円、稼働率78.4%、売上（自社の要員分）に対する人件費の割合57.6%。年度は4月に始まり、FY27は2026年4月から2027年3月までです。会社は架空ですが、数字の動きは、実際の会社に近づけました。

> [!NOTE]
> 間接部門は管理と支援の部門、直接部門はお客様を担当する部門です。数字は、断りがなければ百万円です。会社も、人の名前も、数字も、すべて架空のものです。

### 4時間の流れ

<img src="docs/readme/timeline.svg" width="100%" alt="4時間の流れ。0:00整理、0:10 間接部門コスト、0:55見込みと予算、1:45休憩、1:55照合とPL、2:40理由と影響、3:05休憩、3:15権限と費用、3:25判定とPoC、4:00終わり。物語は、12月初めから、4月の組織変更の前まで進む">

<p align="center">
  <a href="#session-1">1&nbsp;整理</a> ｜ <a href="#session-2">2&nbsp;間接部門コスト</a> ｜ <a href="#session-3">3&nbsp;見込みと予算</a> ｜ <a href="#session-4">4&nbsp;照合とPL</a> ｜ <a href="#session-5">5&nbsp;理由と影響</a> ｜ <a href="#session-6">6&nbsp;権限と費用</a> ｜ <a href="#session-7">7&nbsp;判定とPoC</a>
</p>

<details>
<summary><b>時間割を、表で見る</b></summary>
<br>

| 時間 | セッション | 形式 | テーマ | 答えること |
|---|---|---|---|---|
| 0:00〜0:10 | 1　4テーマの整理 | 説明 | 全体 | 4つの業務は、どこが違うか |
| 0:10〜0:55 | 2　間接部門コストの入力と承認 | 体験 | ①の間接部門 | Excelの配布と回収をやめても、入力、確認、集計が回るか |
| 0:55〜1:45 | 3　全社の見込みと、来年度の予算 | 体験、デモ | ④ | 見込みの更新、案の比較、年次予算を、同じ画面で回せるか |
| 1:45〜1:55 | 休憩 |  |  |  |
| 1:55〜2:40 | 4　照合とPL、変更への対応 | 体験、デモ | ②③、①の直接部門 | どこまで自動にできるか。変更に、経営管理の担当者だけで対応できるか |
| 2:40〜3:05 | 5　理由と影響をたどる | デモ、演習 | ②④、全体 | 差の理由と、組織変更の影響を、すぐに説明できるか |
| 3:05〜3:15 | 休憩 |  |  |  |
| 3:15〜3:25 | 6　権限、費用、制約 | 説明 | 全体 | 本番で何に気をつけるか |
| 3:25〜4:00 | 7　判定、効果の試算、PoCの計画 | 話し合い | 全体 | 何で作り、効果はどのくらいで、PoCで何を確かめるか |

</details>

体験は、2人1組の5組で行います。1人が「担当者」、もう1人が「経営管理」です。1組が、間接部門、拠点、子会社を1つずつ受け持ちます。

<table>
  <tr><th align="center" nowrap>組</th><th nowrap>セッション2（間接部門）</th><th nowrap>セッション3（拠点）</th><th nowrap>セッション4（子会社）</th></tr>
  <tr><td align="center" nowrap>1</td><td nowrap>採用</td><td nowrap>東京本社</td><td nowrap>マレーシア社</td></tr>
  <tr><td align="center" nowrap>2</td><td nowrap>人材開発</td><td nowrap>関西支社</td><td nowrap>タイ社</td></tr>
  <tr><td align="center" nowrap>3</td><td nowrap>社内IT</td><td nowrap>中部支社</td><td nowrap>インドネシア社</td></tr>
  <tr><td align="center" nowrap>4</td><td nowrap>総務・ファシリティ</td><td nowrap>九州支社</td><td nowrap>ベトナム社</td></tr>
  <tr><td align="center" nowrap>5</td><td nowrap>マーケティング・広報</td><td nowrap>北海道支社</td><td nowrap>フィリピン社</td></tr>
</table>

### 入れた数字が、全社の利益を動かす

<img src="docs/readme/journey.svg" width="100%" alt="全社の営業利益の動き。予算6,301、前回の見込み6,060、間接部門の入力後6,019、12月の締め後5,982、拠点の入力後5,952、案2の場合5,874。単位は百万円">

セッションは、別々のデモではありません。次の5か所で、前の数字が後につながります。

1. **採用と拠点**：採用部門が入れた「中途採用8名増」が、関西支社の5名増と、中部支社の3名増に一致する
2. **拠点と本社**：関西支社が採用を延ばすと、採用部門の費用43が、来年度に移る
3. **照合と質問**：照合で見つけた差と、記録した理由を、後で質問してたどる
4. **部門と組織変更**：見込みを入れた採用と人材開発が、4月に統合されると、どこを直すかをたずねる
5. **今年度と来年度**：拠点の見込みの合計17,459が、来年度の予算を作るときの出発点になる

<br>

<a id="session-1"></a>
<img src="docs/readme/session-1.svg" width="100%" alt="セッション1　4テーマの整理。0:00〜0:10、説明。答えること：4つの業務は、どこが違うか">

進行役が、終わったときに決めることと、4つの問いに答える場面を伝えます。「集める型」「作って届ける型」「たどる型」の見分け方を説明し、4つの業務を当てはめます。その間に、参加者はサインインを済ませます。

<br>

<a id="session-2"></a>
<img src="docs/readme/session-2.svg" width="100%" alt="セッション2　間接部門コストの入力と承認。0:10〜0:55、体験。答えること：Excelの配布と回収をやめても、入力、確認、集計が回るか">

> **場面**　12月の初め。11月までの実績が出ました。間接部門の担当者が、12月から3月の見込みを直し、経営管理が確認します。

<table>
  <tr><th align="center" nowrap>順番</th><th nowrap>役</th><th>すること</th><th>画面で起きること</th></tr>
  <tr><td align="center" nowrap>1</td><td nowrap>進行役</td><td>見本として、財務経理と、法務・コンプライアンスの見込みを直す</td><td>前回との差が、すぐに出る</td></tr>
  <tr><td align="center" nowrap>2</td><td nowrap>担当者</td><td>自分の部門の数字と、増減の理由を入れる</td><td>千円単位の間違い（114.9を114,900と入れる）は、止まる</td></tr>
  <tr><td align="center" nowrap>3</td><td nowrap>担当者</td><td>「提出」を選ぶ</td><td>経営管理の一覧に「確認待ち」と出る</td></tr>
  <tr><td align="center" nowrap>4</td><td nowrap>経営管理</td><td>一覧で見て、承認するか、差し戻す</td><td>総務・ファシリティの修繕費42.6は、差し戻されて、22.6に直る</td></tr>
  <tr><td align="center" nowrap>5</td><td nowrap>進行役</td><td>12部門の合計と、変更の履歴を見せる</td><td>間接部門全体が8,523から8,564に。いつ、誰が、いくらに変えたかが残る</td></tr>
  <tr><td align="center" nowrap>6</td><td nowrap>進行役</td><td>海外子会社の画面を見せる</td><td>現地通貨で入れると、円に換算される</td></tr>
</table>

<img src="docs/readme/screens-2.webp" width="100%" alt="セッション2の画面。左は、採用部門の担当者が、採用費の1月と2月を114.9と60.8に直したところ。右は、経営管理が一覧で、総務・ファシリティを差し戻したところ">

作業にかかった時間を、組ごとに測ります。今のやり方の時間と比べて、セッション7の効果の試算に使います。

<details>
<summary><b>5組が入れる数字</b></summary>
<br>

<table>
  <tr><th align="center" nowrap>組</th><th>部門</th><th>科目</th><th align="center" nowrap>月</th><th align="right" nowrap>今の見込み</th><th align="right" nowrap>入力する値</th><th align="right" nowrap>差</th><th>増減の理由</th></tr>
  <tr><td align="center" nowrap>1</td><td>採用</td><td>採用費</td><td align="center" nowrap>1月</td><td align="right" nowrap>96.3</td><td align="right" nowrap>114.9</td><td align="right" nowrap>+18.6</td><td>1〜2月入社の中途採用を8名増やす（関西と中部の案件増に対応）</td></tr>
  <tr><td align="center" nowrap>1</td><td>採用</td><td>採用費</td><td align="center" nowrap>2月</td><td align="right" nowrap>54.6</td><td align="right" nowrap>60.8</td><td align="right" nowrap>+6.2</td><td>1〜2月入社の中途採用を8名増やす（関西と中部の案件増に対応）</td></tr>
  <tr><td align="center" nowrap>2</td><td>人材開発</td><td>研修費</td><td align="center" nowrap>2月</td><td align="right" nowrap>44.7</td><td align="right" nowrap>26.7</td><td align="right" nowrap>−18.0</td><td>2月の管理職研修を来年度に延期</td></tr>
  <tr><td align="center" nowrap>3</td><td>社内IT</td><td>ソフトウェア利用料</td><td align="center" nowrap>1月</td><td align="right" nowrap>71.5</td><td align="right" nowrap>77.5</td><td align="right" nowrap>+6.0</td><td>生成AIの利用ライセンスを600名分追加（1月から）</td></tr>
  <tr><td align="center" nowrap>3</td><td>社内IT</td><td>ソフトウェア利用料</td><td align="center" nowrap>2月</td><td align="right" nowrap>71.5</td><td align="right" nowrap>77.5</td><td align="right" nowrap>+6.0</td><td>生成AIの利用ライセンスを600名分追加（1月から）</td></tr>
  <tr><td align="center" nowrap>3</td><td>社内IT</td><td>ソフトウェア利用料</td><td align="center" nowrap>3月</td><td align="right" nowrap>71.5</td><td align="right" nowrap>77.5</td><td align="right" nowrap>+6.0</td><td>生成AIの利用ライセンスを600名分追加（1月から）</td></tr>
  <tr><td align="center" nowrap>4</td><td>総務・ファシリティ</td><td>地代家賃</td><td align="center" nowrap>2月</td><td align="right" nowrap>115.8</td><td align="right" nowrap>119.9</td><td align="right" nowrap>+4.1</td><td>関西オフィスの増床（2月から）</td></tr>
  <tr><td align="center" nowrap>4</td><td>総務・ファシリティ</td><td>地代家賃</td><td align="center" nowrap>3月</td><td align="right" nowrap>115.8</td><td align="right" nowrap>119.9</td><td align="right" nowrap>+4.1</td><td>関西オフィスの増床（2月から）</td></tr>
  <tr><td align="center" nowrap>4</td><td>総務・ファシリティ</td><td>修繕費</td><td align="center" nowrap>3月</td><td align="right" nowrap>7.6</td><td align="right" nowrap>22.6</td><td align="right" nowrap>+15.0</td><td>関西オフィスの内装工事（固定資産に計上する分を除く）</td></tr>
  <tr><td align="center" nowrap>5</td><td>マーケティング・広報</td><td>広告宣伝費</td><td align="center" nowrap>3月</td><td align="right" nowrap>24.9</td><td align="right" nowrap>10.9</td><td align="right" nowrap>−14.0</td><td>3月の展示会をやめ、オンラインの施策に変更</td></tr>
</table>

</details>

<br>

<a id="session-3"></a>
<img src="docs/readme/session-3.svg" width="100%" alt="セッション3　全社の見込みと、来年度の予算。0:55〜1:45、体験とデモ。答えること：見込みの更新、案の比較、年次予算を、同じ画面で回せるか">

> **場面**　1月の初め。12月の実績が出ました。前半は、今年度の着地を見直します。後半は、同じ画面で、来年度（FY28）の予算を作ります。

<table>
  <tr><th align="center" nowrap>順番</th><th nowrap>役</th><th>すること</th><th>画面で起きること</th></tr>
  <tr><td align="center" nowrap>1</td><td nowrap>進行役</td><td>全社の着地見込みを開く</td><td>セッション2の入力で、6,060から6,019に変わっている</td></tr>
  <tr><td align="center" nowrap>2</td><td nowrap>進行役</td><td>12月を締める</td><td>見込みが実績に置きかわり、変えられなくなる。全社は5,982</td></tr>
  <tr><td align="center" nowrap>3</td><td nowrap>担当者</td><td>拠点の要員数、中途採用、稼働率を入れる</td><td>売上、人件費、利益が、計算し直される。全社は5,952</td></tr>
  <tr><td align="center" nowrap>4</td><td nowrap>経営管理</td><td>関西支社の3つの案を比べる</td><td>案2は、案1より拠点の利益が18少なく、全社の利益は25多い</td></tr>
  <tr><td align="center" nowrap>5</td><td nowrap>進行役</td><td>過去33か月から出した統計の予測を並べる</td><td>担当者の見込みと、見比べられる</td></tr>
  <tr><td align="center" nowrap>6</td><td nowrap>担当者</td><td>来年度の要員数、稼働率、計画の根拠を入れて、提出する</td><td>5拠点の合計が、1stの18,528から、2ndの19,078に変わる</td></tr>
  <tr><td align="center" nowrap>7</td><td nowrap>進行役</td><td>目標に足りない72を拠点に割り振り、ロックして、Excelに書き出す</td><td>Finalが、目標の19,150にそろう</td></tr>
</table>

<img src="docs/readme/screens-3.webp" width="100%" alt="セッション3の画面。関西支社の月次見込み、3つの案の比較、来年度の予算の3枚">

> [!TIP]
> 案2は、採用を4月以降に延ばす案です。減ったように見える採用費43は、来年度に移るだけです。**どの案がよいかを決める題材ではなく、拠点と本社の数字をつなげて見ると、判断の材料がそろうことを伝える題材です。**

<details>
<summary><b>拠点が入れる数字と、3つの案、来年度の予算</b></summary>
<br>

**拠点が入れる数字**

<table>
  <tr><th align="center" nowrap>組</th><th nowrap>拠点</th><th align="center" nowrap>月</th><th nowrap>要員数</th><th nowrap>中途採用</th><th nowrap>稼働率</th><th>理由</th></tr>
  <tr><td align="center" nowrap>1</td><td nowrap>東京本社</td><td align="center" nowrap>1月</td><td nowrap>1,313 → 1,315</td><td nowrap>18</td><td nowrap>78.6% → 77.4%</td><td>大型案件の開始が2月にずれるため、1〜2月の稼働率を下げる</td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>2月</td><td nowrap>1,315 → 1,316</td><td nowrap>11</td><td nowrap>80.6% → 79.6%</td><td></td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>3月</td><td nowrap>1,319 → 1,321</td><td nowrap>14</td><td nowrap>82.4%</td><td></td></tr>
  <tr><td align="center" nowrap>2</td><td nowrap>関西支社</td><td align="center" nowrap>1月</td><td nowrap>337 → 341</td><td nowrap>3 → 6</td><td nowrap>78.0%</td><td>製造業の案件増に合わせ、1〜2月の中途採用を5名増やす</td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>2月</td><td nowrap>337 → 342</td><td nowrap>2 → 4</td><td nowrap>80.0%</td><td></td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>3月</td><td nowrap>338 → 344</td><td nowrap>4</td><td nowrap>81.8%</td><td></td></tr>
  <tr><td align="center" nowrap>3</td><td nowrap>中部支社</td><td align="center" nowrap>1月</td><td nowrap>210 → 213</td><td nowrap>1 → 4</td><td nowrap>78.8% → 79.2%</td><td>自動車関連の案件増。1月の中途採用を3名増やし、稼働率も上げる</td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>2月</td><td nowrap>210 → 214</td><td nowrap>2</td><td nowrap>80.8% → 81.2%</td><td></td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>3月</td><td nowrap>211 → 214</td><td nowrap>2</td><td nowrap>82.6% → 82.8%</td><td></td></tr>
  <tr><td align="center" nowrap>4</td><td nowrap>九州支社</td><td align="center" nowrap>1月</td><td nowrap>97</td><td nowrap>1</td><td nowrap>77.0%</td><td>公共の案件を受注。2〜3月の稼働率を上げる</td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>2月</td><td nowrap>97 → 98</td><td nowrap>1</td><td nowrap>79.0% → 80.2%</td><td></td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>3月</td><td nowrap>97 → 98</td><td nowrap>1</td><td nowrap>80.6% → 82.2%</td><td></td></tr>
  <tr><td align="center" nowrap>5</td><td nowrap>北海道支社</td><td align="center" nowrap>1月</td><td nowrap>65 → 66</td><td nowrap>1</td><td nowrap>76.2%</td><td>変更なし（要員数だけ、12月の実績に合わせる）</td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>2月</td><td nowrap>65</td><td nowrap>0</td><td nowrap>78.2%</td><td></td></tr>
  <tr><td align="center" nowrap></td><td nowrap></td><td align="center" nowrap>3月</td><td nowrap>65 → 66</td><td nowrap>1</td><td nowrap>80.0%</td><td></td></tr>
</table>

**関西支社の3つの案**

|  | 基準案 | 案1　稼働率が下がる | 案2　案1に加え、採用を4月以降に延ばす |
|---|---:|---:|---:|
| 稼働率（1月、2月、3月） | 78.0%、80.0%、81.8% | 73.0%、75.0%、76.8% | 73.0%、75.0%、76.8% |
| 要員数（1月、2月、3月） | 341、342、344 | 341、342、344 | 335、332、330 |
| 1〜3月に入社する中途採用 | 14名 | 14名 | 0名 |
| 売上 | 7,538 | 7,433 | 7,386 |
| 人件費 | 3,789 | 3,789 | 3,761 |
| 外注費、経費 | 983 | 981 | 980 |
| **関西支社の利益** | **2,766** | **2,663** | **2,645** |
| 今年度に減る採用費（採用部門） | 0 | 0 | 43 |
| **全社の営業利益（今年度）** | **5,952** | **5,849** | **5,874** |
| 来年度に移る採用費 | 0 | 0 | 43 |

**来年度（FY28）の拠点の利益**

| 拠点の利益 | 今年度の着地 | 目標 | 1st | 2nd | Final |
|---|---:|---:|---:|---:|---:|
| 東京本社 | 11,864 | 13,013 | 12,597 | 12,920 | 12,970.0 |
| 関西支社 | 2,766 | 3,034 | 2,935 | 3,056 | 3,067.8 |
| 中部支社 | 1,722 | 1,889 | 1,824 | 1,891 | 1,898.3 |
| 九州支社 | 683 | 749 | 720 | 743 | 745.9 |
| 北海道支社 | 424 | 465 | 452 | 468 | 468.0 |
| **合計** | **17,459** | **19,150** | **18,528** | **19,078** | **19,150** |

</details>

<br>

<a id="session-4"></a>
<img src="docs/readme/session-4.svg" width="100%" alt="セッション4　照合とPL、変更への対応。1:55〜2:40、体験とデモ。答えること：どこまで自動にできるか。変更に、経営管理の担当者だけで対応できるか">

> **場面**　1月8日から12日。海外子会社4社の12月の数字が、連結会計システムに登録されました。見込みと照合し、差の理由を残して、PLを作ります。

<table>
  <tr><th align="center" nowrap>場面</th><th nowrap>形式</th><th>すること</th><th>画面で起きること</th></tr>
  <tr><td align="center" nowrap>A</td><td nowrap>デモ</td><td>連結会計システムから取り出した想定の4つのファイルを置き、取り込む</td><td>72行のうち、100万円以上の差がある8行だけが、一覧に出る</td></tr>
  <tr><td align="center" nowrap>B</td><td nowrap>デモ</td><td>同じデータから、2種類のPLを出す</td><td>マレーシア社とタイ社は事業別、インドネシア社とベトナム社はBU別</td></tr>
  <tr><td align="center" nowrap>C</td><td nowrap><b>体験</b></td><td>差の理由を記録し、共通費の配賦率を直す。5組目は、新しく加わるフィリピン社の科目と、2社のFTE（労働時間で換算した人数）を直す</td><td>マレーシア社の利益は、合計32.5のまま、製造業向けが11.3から14.7に変わる。フィリピン社のPLが加わる</td></tr>
  <tr><td align="center" nowrap>D</td><td nowrap>デモ</td><td>直した行だけを集めて、連結会計システムに登録するファイルを作る</td><td>1人あたりの売上が、マレーシア社は1.92 → 2.00、インドネシア社は0.74 → 0.93に変わる</td></tr>
  <tr><td align="center" nowrap>E</td><td nowrap>デモ</td><td>PLに「営業利益率」の行を足す</td><td>計算式、行、書式を、画面だけで変えられる</td></tr>
  <tr><td align="center" nowrap>F</td><td nowrap>デモ</td><td>直接部門の担当者のアカウントで、部門別のレポートを開く</td><td>自分の部門だけが見える</td></tr>
</table>

<img src="docs/readme/screens-4.webp" width="100%" alt="セッション4の画面。上は、照合の一覧。72行のうち8行に差があり、理由も同じ行に残っている。左下は、経営管理が変更の表で配賦率を直したところ。右下は、直した後の事業別PL">

差が出る理由は、4種類です。賞与の見積もり違い、検収の時期のずれ、換算レートの種類の違い、科目の違い。実際の会社でよく起きることを、再現しました。

<details>
<summary><b>差の理由、配賦率、KPIの数字</b></summary>
<br>

**差の理由**

| 組 | 子会社 | 科目 | 見込み | 連結会計 | 差 | 記録する理由 | 理由の種類 |
|---:|---|---|---:|---:|---:|---|---|
| 1 | マレーシア社 | 人件費（コンサルタント） | 134.1 | 131.1 | +3.0 | 見込みの賞与引当が多かった。1月に確定した額で登録した | 賞与引当の見積もり違い |
| 1 | マレーシア社 | 営業利益 | 29.5 | 32.5 | −3.0 | （上の科目の差による） |  |
| 2 | タイ社 | コンサルティング売上 | 188.5 | 179.5 | +9.0 | 1件の検収が1月にずれた。12月の売上から外して登録した | 検収の時期のずれ |
| 2 | タイ社 | 営業利益 | 33.6 | 24.6 | +9.0 | （上の科目の差による） |  |
| 3 | インドネシア社 | コンサルティング売上 | 139.0 | 140.9 | −1.9 | 見込みを月末レートで換算していた。期中平均レートで計算し直す | 換算レートの種類の違い |
| 3 | インドネシア社 | 人件費（コンサルタント） | 81.5 | 82.7 | −1.2 | 見込みを月末レートで換算していた。期中平均レートで計算し直す | 換算レートの種類の違い |
| 4 | ベトナム社 | 人件費（コンサルタント） | 66.2 | 70.2 | −4.0 | 外注費から振り替えた分 | 科目の違い |
| 4 | ベトナム社 | 外注費 | 26.8 | 22.8 | +4.0 | 外注者の一部を直接雇用に変えたため、人件費で登録した | 科目の違い |

**配賦率と対応表**

| 組 | 子会社 | 直すもの | 内容 |
|---:|---|---|---|
| 1 | マレーシア社 | 配賦率 | 製造業向け 52% → 47%、流通・サービス向け 31% → 36%、保守運用 17% |
| 2 | タイ社 | 配賦率 | 製造業向け 55% → 52%、流通・サービス向け 28% → 30%、保守運用 17% → 18% |
| 3 | インドネシア社 | 配賦率 | ERP BU 47% → 44%、デジタルBU 34% → 37%、BPO BU 19% |
| 4 | ベトナム社 | 配賦率 | ERP BU 38% → 35%、デジタルBU 35% → 38%、BPO BU 27% |
| 5 | フィリピン社 | 対応表の空欄 | 4090 Income from affiliates → グループ内売上、5010 Contractors → 外注費、6030 Recruitment and training → 採用・研修費 |

**KPIの調整**

| 子会社 | 報告された値 | 今の数え方 | 調整後の値 | 直す理由 | 1人あたりの売上 |
|---|---:|---|---:|---|---|
| マレーシア社 | 148 | 月末の在籍人数 | 142 | 在籍人数で数えていた。短時間勤務の12名を、所定労働時間で換算する | 1.92 → 2.00 |
| タイ社 | 167 | 所定労働時間で換算 | 変えない |  | 1.40 |
| インドネシア社 | 250 | 月末の在籍人数（外注を含む） | 200 | 外注の47名を含めていた。外注を除き、短時間勤務の6名を換算する | 0.74 → 0.93 |
| ベトナム社 | 225 | 所定労働時間で換算 | 変えない |  | 0.68 |

</details>

<br>

<a id="session-5"></a>
<img src="docs/readme/session-5.svg" width="100%" alt="セッション5　理由と影響をたどる。2:40〜3:05、デモと演習。答えること：差の理由と、組織変更の影響を、すぐに説明できるか">

> **場面**　数字はそろいました。会議で「なぜ違うのか」「4月に組織を変えたら、どこを直すのか」と聞かれます。

<table>
  <tr><th align="center" nowrap>場面</th><th nowrap>形式</th><th>すること</th></tr>
  <tr><td align="center" nowrap>A</td><td nowrap>デモ</td><td>「タイ社の12月のコンサルティング売上が、見込みと連結会計で違うのはなぜですか」とたずねる。答えの数字が、セッション4の一覧と同じことを確かめる</td></tr>
  <tr><td align="center" nowrap>B</td><td nowrap>デモ</td><td>「採用と人材開発を4月1日に統合すると、どこを直す必要がありますか」とたずねる。予算、見込み、担当者、帳票、見える範囲の5つが、まとめて出る</td></tr>
  <tr><td align="center" nowrap>C</td><td nowrap>演習</td><td>参加者が書いた用語カードを集め、意味がいちばんずれている言葉を1つ、その場でそろえる</td></tr>
  <tr><td align="center" nowrap>D</td><td nowrap>話し合い</td><td>ほかの業務を3つ挙げて、3つの型のどれに当たるかを確かめる</td></tr>
</table>

<img src="docs/readme/screens-5.webp" width="100%" alt="セッション5の画面。左は、質問1の答え。見込み188.5、連結会計179.5、差9.0と、理由、記録した人、日付。右は、質問2の答え。来年度の予算、今年度の見込み、担当者、帳票、見える範囲の5つ">

<br>

<a id="session-6"></a>
<img src="docs/readme/session-6.svg" width="100%" alt="セッション6　権限、費用、制約。3:15〜3:25、説明。答えること：本番で、何に気をつけるか">

担当者と経営管理の画面を並べて、見える範囲の違いを比べます。必要な容量を、人数から、その場で計算します。Ontologyと、計画シートの新しいエンジンは、正式に提供される前の機能（プレビュー）であることも伝えます。

<br>

<a id="session-7"></a>
<img src="docs/readme/session-7.svg" width="100%" alt="セッション7　判定、効果の試算、PoCの計画。3:25〜4:00、話し合い。答えること：何で作り、効果はどのくらいで、PoCで何を確かめるか">

<table>
  <tr><th align="center" nowrap>順番</th><th>話し合うこと</th><th>使うもの</th></tr>
  <tr><td align="center" nowrap>1</td><td>4つの業務を8つに分けて、それぞれ何で作るかを決める</td><td>判定シート</td></tr>
  <tr><td align="center" nowrap>2</td><td>減る作業時間と、かかる費用を見積もる</td><td>効果の試算表</td></tr>
  <tr><td align="center" nowrap>3</td><td>PoCの題材、範囲、担当者、合格の目安を決める</td><td>PoCの計画シート</td></tr>
</table>

<img src="docs/readme/divider.svg" width="100%" alt="">

## Ontology

<img src="docs/readme/ontology.svg" width="100%" alt="Ontologyに登録した11の要素と14の関係。質問1は、差の理由から、見込み、連結会計の数字、担当者へたどる。質問2は、組織変更と、組織変更で直すものから、組織へたどる">

Ontologyは、業務で使う言葉と、その関係、元になるデータの場所を、1か所で決める機能です（プレビュー）。人なら文脈でわかる「見込み」「Forecast」「着地」の違いや、「情シス」が「社内IT」のことだということを、AIにもわかるようにします。

### 答えは、どのくらい正しいか

<img src="docs/readme/accuracy.svg" width="100%" alt="正しい答えの割合の目安は、約95%。20回に1回は、間違えることがある。自社で使うときは、聞きたいことを集め、正しい答えを計算し、業務のわかる人が読む">

正しい答えの目安は、当日の2つの質問も、ほかの114問も、約95%です。20回に1回は、間違えることがあります。答えはAIが作るので、毎回少し変わります。このWorkshopのデータに合わせた定義での数字なので、自社のデータでは変わります。PoCでは、業務のわかる人が答えを読んで、測ってください。

> [!WARNING]
> **間違えやすい聞き方が、4つあります。**
> - 「この部門は、4月の組織変更で影響を受けますか」と聞くと、変わらない部門でも「受けます」と答えます。「組織変更の対象ですか」と聞けば、正しく答えます
> - 出来事の金額を「いくらですか」と聞くと、売上の差と、それを写した営業利益の差を足すことがあります（検収のずれなら、9.0を18と答える）。行ごとの金額を聞きます
> - 「売上にも影響していますか」と聞くと、差が0か小さいときに、「判断できない」と答えることがあります。会社と科目を言って、いくら違うかを聞きます
> - 事業別の売上など、Ontologyに入れていない分け方を聞くと、会社全体の数字を答えることがあります。「照合とPL」の「事業別PL」で見せます

問題と正解、数え方は[試験の説明](fabric/subsidiaries/eval/holdout/README.md)に、言いかえ方と、定義の直し方は[セッション4と5の説明](fabric/subsidiaries/README.md)の2.7と6章にあります。

<img src="docs/readme/divider.svg" width="100%" alt="">

## 資料

> [!TIP]
> HTMLの資料は、GitHubの画面では表示されません。ファイルを開いて、右上の「Download raw file」で保存し、ブラウザーで開いてください。どれも、ファイル1つで動きます。

どの資料も、このページの図と同じデザインです。色には役割があり、**緑**は計画、**黄**は説明と照合、**黄緑**は人が直すところ、**青**はOntologyを表します。

### 参加する方が使うもの

<table>
  <tr><th nowrap>資料</th><th align="center" nowrap>形式</th><th align="center" nowrap>使うとき</th><th>内容</th></tr>
  <tr><td nowrap><b><a href="docs/proposal/FabricPlanning_Workshop_Proposal.docx">企画書</a></b></td><td align="center" nowrap>Word</td><td align="center" nowrap>事前</td><td>Fabric Planningの向き・不向き、製品の選び方、4つの業務の変わり方、使うデータ、画面のイメージ、Ontologyの使いどころ、4つの問いとの対応、PoCの計画、開く前の準備</td></tr>
  <tr><td nowrap><b><a href="docs/materials/FabricPlanning_Worksheets.docx">配布シート</a></b></td><td align="center" nowrap>Word</td><td align="center" nowrap>事前、当日</td><td>当日の流れ、入力カード（5組分、両面）、用語カード、メモ、判定シート、PoCの計画シート</td></tr>
  <tr><td nowrap><b><a href="docs/step-guide/workshop-step-guide.html">操作手順</a></b></td><td align="center" nowrap>HTML</td><td align="center" nowrap>当日、復習</td><td>操作を1つずつ、画面の写真つきで説明。組を選ぶと、その組の数字だけが出る。画面での作り方も入っている</td></tr>
  <tr><td nowrap><b><a href="docs/materials/FabricPlanning_HandsOnGuide.docx">参加者用の手順書</a></b></td><td align="center" nowrap>Word</td><td align="center" nowrap>当日</td><td>上の操作手順のうち、参加者が行うところを、印刷して使う版</td></tr>
  <tr><td nowrap><b><a href="docs/materials/FabricPlanning_Slides.pptx">投影スライド</a></b></td><td align="center" nowrap>PowerPoint</td><td align="center" nowrap>当日</td><td>61枚。ノートに、時間、話す内容、操作</td></tr>
  <tr><td nowrap><b><a href="docs/materials/FabricPlanning_EffectEstimate.xlsx">効果の試算表</a></b></td><td align="center" nowrap>Excel</td><td align="center" nowrap>当日</td><td>減る作業時間、必要な容量と料金、費用に見合うかの計算</td></tr>
  <tr><td nowrap><b><a href="data/FabricPlanning_SampleData.xlsx">サンプルデータ</a></b></td><td align="center" nowrap>Excel</td><td align="center" nowrap>事前、当日</td><td>画面に出す数字と、その元になる明細。17シート</td></tr>
</table>

### 環境を作る方が使うもの

<table>
  <tr><th nowrap>資料</th><th align="center" nowrap>形式</th><th>内容</th></tr>
  <tr><td nowrap><b><a href="docs/build-guide/index.html">構築手順</a></b></td><td align="center" nowrap>HTML</td><td>同じ環境を、始めから作る手順。Ontologyの作り方と直し方、ほかの部門、会社、業務に広げるときに変えるところも入っている</td></tr>
  <tr><td nowrap><b><a href="docs/build-guide/agent-guide.md">AIエージェント用の構築手順</a></b></td><td align="center" nowrap>Markdown</td><td>GitHub Copilot、Codex、Claude Codeが読んで、同じ環境を作る手順。頼むときの文は、<a href="#環境を作る">環境を作る</a>の章にある</td></tr>
</table>

### 進行する方が使うもの

当日の答えが入っています。参加する方は、終わった後に見てください。

<table>
  <tr><th nowrap>資料</th><th align="center" nowrap>形式</th><th>内容</th></tr>
  <tr><td nowrap><b><a href="docs/step-guide/workshop-step-guide-facilitator.html">操作手順 進行役用</a></b></td><td align="center" nowrap>HTML</td><td>参加者用に、進行役の操作、答え、始めの状態への戻し方を加えた版</td></tr>
  <tr><td nowrap><b><a href="docs/materials/FabricPlanning_FacilitatorGuide.docx">進行ガイド</a></b></td><td align="center" nowrap>Word</td><td>準備、分刻みの進行と操作、つまずいたときの対処、想定される質問と答え、数字の早見表</td></tr>
  <tr><td nowrap><b><a href="docs/workshop-design.md">Workshop設計書</a></b></td><td align="center" nowrap>Markdown</td><td>進行、組の担当、入力カードの数字、画面の作り、アカウント、合うはずの数字、開く前に確かめること</td></tr>
  <tr><td nowrap><b><a href="fabric/README.md">Fabricで作るもの</a></b></td><td align="center" nowrap>Markdown</td><td>画面、データ、処理の一覧。作り方、合うはずの数字、始めの状態への戻し方</td></tr>
  <tr><td nowrap><b><a href="data/README.md">サンプルデータの説明</a></b></td><td align="center" nowrap>Markdown</td><td>データの中身、列、作り方。自社の様式に合わせる方法</td></tr>
</table>

<img src="docs/readme/divider.svg" width="100%" alt="">

## 環境を作る

<img src="docs/readme/rebuild.svg" width="100%" alt="空のフォルダーから作る15の手順。土台、計画シート、照合とPL、変更の表、Ontology、戻して確かめる、の順。70分以上をみておく">

Microsoft Fabricの空のフォルダーに、このリポジトリの中身だけで、同じ環境を作れるようにしてあります。時間は、処理だけで20分あまり、画面の操作と、数字の確認も入れて、70分以上をみておきます。作り方は、2つあります。**AIエージェントに頼む**か、**自分で動かす**かです。

### AIエージェントに頼む

<img src="docs/readme/agents.svg" width="100%" alt="AIエージェントに頼む流れ。プロンプトを貼ると、AIが、準備、つながる先を見せる、作る、仕上げ、の順に進める。貼った後に人がすることは、サインインする、返事をする、接続を作る、画面を見る、の4つ">

GitHub Copilot、Codex、Claude Codeのどれかに、下のプロンプトを貼ります。エージェントは、[エージェント用の手順書](docs/build-guide/agent-guide.md)を読み、15の手順を1つずつ、合うはずの数字と比べながら進めます。合わないときは、そこで止まって知らせます。

**先に用意すること**

| | 用意するもの | くわしい説明 |
|:---:|---|---|
| 1 | **PC**。このリポジトリをWindowsのPCに置き、Python 3.12と「ODBC Driver 18 for SQL Server」を入れる | 公式の[Python](https://www.python.org/downloads/windows/)、[ODBC Driver](https://learn.microsoft.com/ja-jp/sql/connect/odbc/download-odbc-driver-for-sql-server) |
| 2 | **ワークスペース**。作る人は「メンバー」か「管理者」で、Power BI Proを持つ。**前に作った環境が残っているワークスペースは、選ばない**（フォルダーを分けても、同じ名前のアイテムは2つ作れない見込み） | 「アカウントと権限」 |
| 3 | **フォルダーと容量**。フォルダーを2段で作り、中は空にしておく。容量を動かす | 手順2 |
| 4 | **管理者の設定**。構築手順の表にある設定を、管理者に確かめる。Azure OpenAIのデータを地域の外で処理する設定は、日本の容量で使うときだけ要る。ワークスペースの設定「Store new Plan items in OneLake」は、**ワークスペースの管理者**がオンにする（メンバーでは変えられない） | 「管理者にお願いする設定」 |

「くわしい説明」の2から4は、[構築手順](docs/build-guide/index.html)のページの名前です。

**使い方**

1. リポジトリのフォルダーで、使うツールを起動します。PCで動くツールに限ります（クラウドの中で動くエージェントは、サインインの画面を開けません）
2. 下のプロンプトをコピーし、「作る場所」の6行を、自分の値に書きかえます。`〈 〉` は消します
3. 貼り付けて、送ります

「作る場所」を書きかえた例です。

```text
- ワークスペースのURL：https://app.fabric.microsoft.com/groups/11111111-…/list
- ワークスペースの名前：Contoso Planning
- フォルダー：Fabric Plan / Workshop
- 会社のドメイン（テナントを調べるため）：contoso.com
- データベースへの接続 sample_workshop_sql：まだない
- READMEの「先に用意すること」の4つ：済んでいる
```

<details>
<summary><b>GitHub Copilot 用のプロンプト</b></summary>
<br>

ターミナルで `copilot` を起動して、貼り付けます。VS Codeのエージェントと、GitHub Copilotアプリでも、同じ文を使えます。コマンドを動かす前に確認が出たら、内容を見てから許可します。（[公式の使い方](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/overview)）

```text
このリポジトリにあるFabric Planning Workshopの環境を、
Microsoft Fabricの空のフォルダーに、最初から作ってください。

# 作る場所
- ワークスペースのURL：〈https://app.fabric.microsoft.com/groups/…〉
- ワークスペースの名前：〈画面の表示どおり〉
- フォルダー：〈1段目の名前〉 / 〈2段目の名前〉
- 会社のドメイン（テナントを調べるため）：〈例：contoso.com〉
- データベースへの接続 sample_workshop_sql：〈同じワークスペースにあればID、なければ「まだない」〉
- READMEの「先に用意すること」の4つ：〈済んでいる、または、まだのもの〉

# 進め方
1. はじめに、docs/build-guide/agent-guide.md を、9章の終わりまで読む。
   長いので、途中で切れたら、続きを読む。
   その順番、決まり、「合うはずの出力」に従う。
   docs/build-guide/index.html は、写真が入った大きいファイルなので、読み込まない。
2. 「作る場所」に〈 〉が残っていたら、始める前に私に聞く。
3. これからすること、かかる時間、私がすることを、短く示す。
   示したら、返事を待たずに、PCの中だけの準備を始めてよい。
4. サインインは、私がブラウザーで行う。
   パスワードや確認コードを、聞かない、入力しない、表示しない。
5. つながる先の名前と、フォルダーの中身を、私に見せる。
   私が「進めてよい」と返事をするまで、Fabricには何も作らない。
6. 手順は1つずつ、順番に行い、出力を「合うはずの出力」と比べる。
   違うとき、エラーのときは止まり、出た文字、考えられる理由、次の案を知らせる。
   ただし、手順書の7章に「もう一度動かす」とあるエラーは、1回だけやり直してよい。

# 守ること
- 作る、更新するのは、「作る場所」のフォルダーの中だけ。
  ほかのアイテム、共有、権限、管理者の設定、容量は変えない。アイテムを消さない。
- 自動で最後まで進める設定でも、サインインの前と、作り始める前は、必ず止まる。
- 環境の値のほかは、断りなくスクリプトを書きかえない。
- 値を書きかえたファイルを、コミットもプッシュもしない。
- 確かめていないことを、「できた」と書かない。

# GitHub Copilot での注意
- 長いコマンドは4分ほど（measure.py は、長いと20分）かかり、
  その間、表示が変わらない。終わるまで待つ。途中で止めない。
  前のコマンドが裏で動いている間は、同じ手順を動かさない。
- 私に決めてほしいことは、1つずつ、選べる形で聞く。

# 終わったら
手順書の5章のとおりに確かめて、次の5つを、表で知らせてください。
- 手順ごとの結果（時間、合った数字、エラー）
- できた画面のアドレス
- 私が画面で見る数字
- 確かめられなかったこと
- 私がこのあとすること
```

</details>

<details>
<summary><b>Codex 用のプロンプト</b></summary>
<br>

ターミナルで `codex` を起動して、貼り付けます。初めの設定では、コマンドはネットワークを使えません。サンドボックスの外で動かす許可を求められたら、内容を見てから許可します。（[公式の使い方](https://learn.chatgpt.com/docs/codex/cli)）

```text
このリポジトリにあるFabric Planning Workshopの環境を、
Microsoft Fabricの空のフォルダーに、最初から作ってください。

# 作る場所
- ワークスペースのURL：〈https://app.fabric.microsoft.com/groups/…〉
- ワークスペースの名前：〈画面の表示どおり〉
- フォルダー：〈1段目の名前〉 / 〈2段目の名前〉
- 会社のドメイン（テナントを調べるため）：〈例：contoso.com〉
- データベースへの接続 sample_workshop_sql：〈同じワークスペースにあればID、なければ「まだない」〉
- READMEの「先に用意すること」の4つ：〈済んでいる、または、まだのもの〉

# 進め方
1. はじめに、docs/build-guide/agent-guide.md を、9章の終わりまで読む。
   長いので、途中で切れたら、続きを読む。
   その順番、決まり、「合うはずの出力」に従う。
   docs/build-guide/index.html は、写真が入った大きいファイルなので、読み込まない。
2. 「作る場所」に〈 〉が残っていたら、始める前に私に聞く。
3. これからすること、かかる時間、私がすることを、短く示す。
   示したら、返事を待たずに、PCの中だけの準備を始めてよい。
4. サインインは、私がブラウザーで行う。
   パスワードや確認コードを、聞かない、入力しない、表示しない。
5. つながる先の名前と、フォルダーの中身を、私に見せる。
   私が「進めてよい」と返事をするまで、Fabricには何も作らない。
6. 手順は1つずつ、順番に行い、出力を「合うはずの出力」と比べる。
   違うとき、エラーのときは止まり、出た文字、考えられる理由、次の案を知らせる。
   ただし、手順書の7章に「もう一度動かす」とあるエラーは、1回だけやり直してよい。

# 守ること
- 作る、更新するのは、「作る場所」のフォルダーの中だけ。
  ほかのアイテム、共有、権限、管理者の設定、容量は変えない。アイテムを消さない。
- 自動で最後まで進める設定でも、サインインの前と、作り始める前は、必ず止まる。
- 環境の値のほかは、断りなくスクリプトを書きかえない。
- 値を書きかえたファイルを、コミットもプッシュもしない。
- 確かめていないことを、「できた」と書かない。

# Codex での注意
- pip、steps.py、check.py、measure.py は、ネットワークと、
  リポジトリの外にあるサインインの記録を使う。
  初めの設定のサンドボックスの中では動かないので、
  始めから、サンドボックスの外で動かす許可を私に求める。
- 「つながらない」「サインインの記録がない」と出たら、
  まず、サンドボックスの中で動かしていないかを見る。
  スクリプトの間違いと決めて、直さない。
- 日本語の文書は、UTF-8と指定して読む
  （PowerShellなら Get-Content -Encoding UTF8）。
- 長いコマンドは4分ほど（measure.py は、長いと20分）かかり、
  その間、表示が変わらない。終わるまで待つ。途中で止めない。
  前のコマンドが裏で動いている間は、同じ手順を動かさない。

# 終わったら
手順書の5章のとおりに確かめて、次の5つを、表で知らせてください。
- 手順ごとの結果（時間、合った数字、エラー）
- できた画面のアドレス
- 私が画面で見る数字
- 確かめられなかったこと
- 私がこのあとすること
```

</details>

<details>
<summary><b>Claude Code 用のプロンプト</b></summary>
<br>

ターミナルで `claude --permission-mode default` を起動して、貼り付けます。初めの設定のままだと、確認なしで進むことがあります。この起動のしかたなら、コマンドを動かす前に確認が出ます。（[公式の使い方](https://code.claude.com/docs/en/quickstart)）

```text
このリポジトリにあるFabric Planning Workshopの環境を、
Microsoft Fabricの空のフォルダーに、最初から作ってください。

# 作る場所
- ワークスペースのURL：〈https://app.fabric.microsoft.com/groups/…〉
- ワークスペースの名前：〈画面の表示どおり〉
- フォルダー：〈1段目の名前〉 / 〈2段目の名前〉
- 会社のドメイン（テナントを調べるため）：〈例：contoso.com〉
- データベースへの接続 sample_workshop_sql：〈同じワークスペースにあればID、なければ「まだない」〉
- READMEの「先に用意すること」の4つ：〈済んでいる、または、まだのもの〉

# 進め方
1. はじめに、docs/build-guide/agent-guide.md を、9章の終わりまで読む。
   長いので、途中で切れたら、続きを読む。
   その順番、決まり、「合うはずの出力」に従う。
   docs/build-guide/index.html は、写真が入った大きいファイルなので、読み込まない。
2. 「作る場所」に〈 〉が残っていたら、始める前に私に聞く。
3. これからすること、かかる時間、私がすることを、短く示す。
   示したら、返事を待たずに、PCの中だけの準備を始めてよい。
4. サインインは、私がブラウザーで行う。
   パスワードや確認コードを、聞かない、入力しない、表示しない。
5. つながる先の名前と、フォルダーの中身を、私に見せる。
   私が「進めてよい」と返事をするまで、Fabricには何も作らない。
6. 手順は1つずつ、順番に行い、出力を「合うはずの出力」と比べる。
   違うとき、エラーのときは止まり、出た文字、考えられる理由、次の案を知らせる。
   ただし、手順書の7章に「もう一度動かす」とあるエラーは、1回だけやり直してよい。

# 守ること
- 作る、更新するのは、「作る場所」のフォルダーの中だけ。
  ほかのアイテム、共有、権限、管理者の設定、容量は変えない。アイテムを消さない。
- 自動で最後まで進める設定でも、サインインの前と、作り始める前は、必ず止まる。
- 環境の値のほかは、断りなくスクリプトを書きかえない。
- 値を書きかえたファイルを、コミットもプッシュもしない。
- 確かめていないことを、「できた」と書かない。

# Claude Code での注意
- コマンドの時間切れは、初めの設定では2分。長い手順は4分ほどかかる。
  timeout を600000にして、終わるまで待つ。
  measure.py は、長いと20分かかるので、バックグラウンドで動かして待つ。
  前のコマンドが動いている間は、同じ手順を動かさない。
- 私に決めてほしいことは、AskUserQuestion で、選べる形で聞く。

# 終わったら
手順書の5章のとおりに確かめて、次の5つを、表で知らせてください。
- 手順ごとの結果（時間、合った数字、エラー）
- できた画面のアドレス
- 私が画面で見る数字
- 確かめられなかったこと
- 私がこのあとすること
```

</details>

<details>
<summary><b>途中で止まったときに、続きを頼むプロンプト</b>（3つのツールで共通）</summary>
<br>

```text
前の続きから進めてください。
docs/build-guide/agent-guide.md を9章の終わりまで読み、その決まりに従ってください。
はじめに、3.3の表の値が、今回の作る場所になっているかを、私に見せてください。
次に、6章「途中から続けるとき」のとおりに、今あるアイテムを調べて、
どの手順から始めるかを示してください。
私の返事を待ってから、続けてください。
```

</details>

> [!IMPORTANT]
> **本番で使う前に、練習用のワークスペースで、最後まで作ってください。** 合うはずの数字と比べ、合わない所があれば、先に直します。
> - プロンプトは、PCから動かす方法を先に使います。PCの方法でサインインできないときは、エージェントが、Fabricのノートブックに貼る方法に切りかえるかを聞きます
> - 3つのツールの画面と設定は変わるので、始める前に、それぞれの公式の説明も見てください

### 自分で動かす

くわしい手順は、[構築手順](docs/build-guide/index.html)にあります。流れだけを示すと、次のとおりです。

**1. データを検算し、環境の値を入れて、貼り付ける文字を作る**（PC）

```powershell
pip install pandas numpy xxhash
python data/generate/check_data.py
```

ここで、`fabric/tools/fabapi.py`、`fabric/planning/build_plan.py`、`fabric/subsidiaries/build/plan_def.py` の `〈 〉` の所を、自分の環境の値に書きかえます（構築手順の「環境ごとに変わる値」）。書きかえないと、次のコマンドは、足りない値を表示して止まります。

```powershell
python fabric/subsidiaries/build/plan_def.py
python docs/build-guide/notebook_cells.py 〈リポジトリの外のフォルダー〉
```

**2. できた文字をFabricのノートブックに貼り、順番に動かす**

```python
run("show")                                 # 手順2    つながる先を確かめる
run("base")                                 # 手順3    レイクハウスとSQLデータベース
run("files")                                # 手順4    データを置く
run("cost_model")                           # 手順5    モデル1
run("plan_sheets")                          # 手順6    計画シート9枚
run("cost_report")                          # 手順7    部門別コストレポート
run("model")                                # 手順8    モデル2
run("notebooks", "tables")                  # 手順9    ノートブックと、表
run("report", "copies")                     # 手順10   照合とPL
run("pipeline", "trigger")                  # 手順11   取り込みと、照合
run("plan")                                 # 手順12   変更の表
run("ontology")                             # 手順13   Ontology
run("reset_notebook")                       # 手順14   始めの状態に戻す仕組み
run("end"); run("start")                    # 手順15   終わりと始めの状態を、確かめる
run("plan_sheets")                          #          計画シートも、始めの状態に戻す
```

> [!NOTE]
> 上の「先に用意すること」の2から4は、自分で動かすときも要ります。手順12では、先に、データベースへの接続を、画面で1回だけ作ります。
>
> ここで作るのは、進行役が使うワークスペースです。参加者を入れる前に、参加者用のワークスペースにも、モデル1、計画シート、部門別コストレポートを作ります。作り方は、[設計書](docs/workshop-design.md)の5章にあります。リハーサルで、作る所から、始めの状態に戻す所まで試してください。

### フォルダーの地図

```text
fabric-fpa-workshop
├─ docs
│  ├─ proposal            企画書
│  ├─ materials           配布シート、手順書、スライド、試算表、進行ガイド
│  ├─ step-guide          操作手順（参加者用、進行役用）と、HTMLを作る道具
│  ├─ build-guide         構築手順（人用、AIエージェント用）と、HTMLを作る道具
│  ├─ readme              このページの図とアイコン。build_art.py で作る
│  └─ workshop-design.md  設計書
├─ data
│  ├─ raw                 元のシステムから取り出した想定の7ファイル
│  ├─ tables              整えた30の表
│  ├─ generate            データを作る、検算するスクリプト
│  └─ scene.json          画面に出る数字の正解
├─ fabric
│  ├─ planning            セッション2、3（モデル1、計画シート、部門別コストレポート）
│  ├─ subsidiaries        セッション4、5（取り込み、モデル2、変更の表、照合とPL、Ontology）
│  │  └─ eval             Ontologyの問題、正解、採点
│  └─ tools               Fabricにつなぐ道具
├─ LICENSE                MITライセンス
└─ THIRD_PARTY_NOTICES.md ほかの人の著作物と、商標
```

<img src="docs/readme/divider.svg" width="100%" alt="">

## 開く前の確認

Workshopを開く前に、自分の環境で、次の順に確かめます。合うはずの数字と、時間の目安は、[設計書](docs/workshop-design.md)の6章に、うまくいかないときの進め方は、7章にあります。

<table>
  <tr><th align="center" nowrap>順番</th><th>確かめること</th><th nowrap>見るところ</th></tr>
  <tr><td align="center" nowrap>1</td><td>練習用のワークスペースに、手順1から15まで作る。出てくる数字が、手順ごとの「合うはずの数字」と同じか</td><td nowrap>構築手順</td></tr>
  <tr><td align="center" nowrap>2</td><td>参加者用のワークスペースにも、モデル1、計画シート、部門別コストレポートを作る。始めの状態に戻せるか</td><td nowrap>設計書の5章</td></tr>
  <tr><td align="center" nowrap>3</td><td>参加者と同じ権限のアカウントで、見る、入力する、提出する、承認する。自分の部門だけが見えるか</td><td nowrap>設計書の7章</td></tr>
  <tr><td align="center" nowrap>4</td><td>別々のアカウントとPCで、5組が同時に入力する。全部残るか</td><td nowrap>設計書の7章</td></tr>
  <tr><td align="center" nowrap>5</td><td>日本語で打ち込む。ファイルを、画面から選んで置く</td><td nowrap>操作手順</td></tr>
  <tr><td align="center" nowrap>6</td><td>Ontologyに、当日の2つの質問をする。業務のわかる人が、答えを読む</td><td nowrap>操作手順 進行役用</td></tr>
  <tr><td align="center" nowrap>7</td><td>4時間を通して、時間を測る。終わったら、始めの状態に戻す</td><td nowrap>進行ガイド</td></tr>
  <tr><td align="center" nowrap>8</td><td>画面と仕様が変わっていないか（この教材は、2026年12月時点の画面と仕様に合わせてある）</td><td nowrap>公式の説明</td></tr>
</table>

## 使うときの注意

> [!CAUTION]
> Planを画面で開くか作ると、その人の30日分の利用が始まり、途中で取り消せません。大きさは、見るだけなら37 CU時間、入力すると168 CU時間、計画シートの設計を直すと847 CU時間です（[公式の説明](https://learn.microsoft.com/en-us/fabric/iq/plan/resources/billing-fabric-plan)）。CU時間は、Fabricの計算の力を使った量です。

- 自分の環境の値（ワークスペースのIDなど）を書きかえたファイルを、公開の場所に置かないでください。
- 参加した会社の業務の情報や、実際の数字を、このリポジトリに置かないでください。
- プレビューの機能を含みます。画面と仕様は変わるので、開く直前に、公式の説明で確かめてください。

## ライセンス

この教材は、[MITライセンス](LICENSE)です。著作権の表示とライセンスの文（`LICENSE` の中身）を残せば、自由に使い、直し、配れます。ただし、製品のアイコンとロゴ、画面の写真は、MITライセンスの対象ではなく、Microsoftの利用条件に従います。

操作手順の見せ方と、入力、承認、見込みの更新の進め方は、[FabricPlanWorkshop](https://github.com/yang-jiayi/FabricPlanWorkshop)と、その原典の[Fabric Planning Lab](https://github.com/Diaz506/fabric-planning-lab)（Diego Diaz氏、MITライセンス）を参考にしました。くわしくは、[ほかの人の著作物と、商標](THIRD_PARTY_NOTICES.md)にあります。

<br>

<p align="center">
  <img src="docs/readme/footer.svg" width="100%" alt="Fabric Planning Workshop。数字は、すべて架空の会社のものです。アイコンは、Microsoft Fabricの公式のものです">
</p>

<p align="center"><sub>製品のアイコンは、Microsoftが公開しているもの（<a href="https://learn.microsoft.com/en-us/fabric/fundamentals/icons">公式の説明</a>、<a href="https://www.npmjs.com/package/@fabric-msft/svg-icons">@fabric-msft/svg-icons</a>）です。形は変えていません。</sub></p>
