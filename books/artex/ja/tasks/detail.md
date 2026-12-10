# タスクの画面: 進み具合を見る

席を離れて戻ってきたとき、最初に知りたいことは三つある。まだ動いているのか。どこまで進んだのか。何か見つかったのか。タスクの詳細はこの三つに答えるために、十のタブに分かれている。

一覧の行の目のアイコン（View task details）を押すと、詳細に入る。

## ヘッダー

詳細の上の帯には左から、一覧に戻る矢印、タスクの名前、番号、LLM の設定、状態、アーカイブのボタン、「Pause」が並ぶ。止まっているタスクでは「Pause」が「Resume」になる。`Done` で終わったタスクでは灰色の「Completed」になり、`Failed` と `Timed out` で終わったタスクでは「Ended」になる。

LLM の設定のボタンは、このタスクが使うモデルの並びを見て、変えるためのものである。何も変えていないあいだは「Follow default configuration」と出て、システム全体の有効なプロファイルに従う（エージェントにプロファイルを結びつけてあれば、そちらが先になる）。並びを変えると、次の LLM の呼び出しから効く。

## 十のタブ

| タブ | 見るもの |
|---|---|
| Sessions | エージェントの会話。「Main agent」「Planner」「System audit」「Workers」の順に並ぶ。ワーカーは、インテントごとに一つのセッションを持つ |
| Overview | 説明、目標、制約、範囲、資産のルール、カバレッジ、トークンの使用量、いまの状態 |
| Exploration path | 探索グラフを一枚の図にしたもの。読み方は[「二つのグラフ: 探索の記録と資産の地図」](../how/graphs.md)にある |
| Broadcast | グラフにノードが加わった順の一覧 |
| Findings | このタスクの所見。引き継ぎ元のタスクの所見は、読み取り専用で並ぶ |
| Retests | 所見の再テストを起動し、これまでの結論を見る |
| Test assets | このタスクに結びついた資産の一覧。「Add test asset」で足せる |
| Asset coverage graph | 範囲の資産を、調べた、まだ調べていない、範囲の外、の三つに色分けした図 |
| Intercept approval | 承認の判断を待つツールの要求と、判断が下された要求の記録 |
| Report | このタスクの所見と、資産の種類ごとの件数（全タスクの合計）をまとめた報告書。韓国語の見出しで出る（[「Findings: 所見とレポートを読む」](../basics/read-results.md)） |

### Overview

「Overview」は縦に長い一枚の画面である。上から、「Task description and goals」、「Goal management」、「Action constraints」、「Task-level asset intercept / allow」、「Asset test coverage」、「LLM token usage」、「Test scope」、「Heartbeat」が並ぶ。

目標、制約、資産のルールは、ここで足し、直し、消せる。範囲は、足すことと消すことだけができる。目標を足したり直したりすると、プランナーに知らせが届き、タスクは再開する。消したときは、知らせは届くが、再開しない。制約の変更は次の計画の回から効く。

「LLM token usage」には、モデルごとの呼び出し回数と、入力、出力、キャッシュの読み出し、ヒット率が出る。「Heartbeat」にはエンジンの状態（動いていなければ `Idle`）、動いているワーカーの数、最後の活動の時刻、満たされた目標の数が出る。タスクが終わっていれば、終わった時刻も加わる。

### Broadcast

グラフに加わったノードが、新しい順に並ぶ。

![Broadcast のタブ。下から、出発点、目標、インテント、ヒント、事実、所見が並び、右端に、それぞれを書いたものの名前が出る](../images/screen-task-broadcast.png)

一行はノードの種類、番号、状態の三つの印と、本文からなる。右端の名前はそのノードを加えたものを指す。`system` は ARTEX、`goals` は目標を分ける役、`planner` はプランナー、`work#3` はワーカー、`human` は人（メインのエージェント経由のヒントなど）である。上の欄で、本文、出所、ノードの番号を検索でき、`Goal`、`Intent`、`Fact`、`Finding`、`Hint`、`Digest` のボタンで種類を絞れる。

行頭の矢印で一行を開くと、ノードの番号、種類、出所、時刻に加えて、そのノードの上流（つながる相手と線の名前）と、中身の JSON（`payload`）が出る。事実なら、確かめた観察の概要、詳細、証拠、確度が、そこに入っている。「Exploration path」が関係を見る図であるのに対して、「Broadcast」は、何がいつ加わったかを読む一覧である。

### 資産のタブ

「Test assets」はこのタスクに結びついた資産を、種類（Root domain、IP、Subdomain、App、Service、Endpoint）のタブで分けて見せる。検索欄には `domain=example AND status_code>=400` のような式を書ける。「Source」の列は、その資産がどう結びついたかを示す。この例では、最初に開く Root domain のタブの `acme-shop` の行が、自動で結びついた資産として「System association」と出る。説明から ARTEX が取り出した標的の Service の行は、「Task initialization」と出る。

![Asset coverage graph のタブ。acme-shop のドメインと、その :8080 のサービスが、線で結ばれている。左上に、範囲の数と調べた数、色の凡例がある](../images/screen-task-coverage.png)

「Asset coverage graph」は、同じ資産を、つながりのある図にする。凡例の色は、緑が調べた資産、灰色が調べていない資産、点線の薄い丸が範囲の外の資産である。丸はドラッグで動かせ、スクロールで拡大と縮小ができる。灰色の「⋯」はたたまれたノードで、押すと広がる。

## 止まったインテントをやり直す

ワーカーがモデルの呼び出しに失敗したまま終わったなどで、インテントが `Execution error` で止まると、「Overview」に「Blocked / errored intents」の枠が出る。枠の「Rerun」を押すと、そのインテントを `Pending` に戻し、ワーカーが改めて受け取る。「Rerun all」は止まったものをすべて戻す。枠には先頭の 20 件だけが並ぶが、「Rerun all」は残りも含めて戻す。

やり直しで消えるものはない。止まるまでに書き戻された事実、所見、資産は、グラフに残る。
