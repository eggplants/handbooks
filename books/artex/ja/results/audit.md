# Tool runs と LLM records: 起きたことを後から調べる

所見の証拠が弱いと思ったとき、次に知りたいのは、その所見を出したワーカーが、実際に何を実行し、モデルに何を送ったのかである。サーバーのログには、タスクの進み方が中国語の一行ずつで出るが、この検証ではコマンドの中身も、モデルへの入力も出なかった。この二つを後から読むための画面が「Tool runs」と「LLM records」である。前者は常に記録され、後者は既定ではオフである。

## Tool runs: ツールの実行を読む

サイドバーの「Tool runs」を開くと、見出しは「Tool execution」で、エージェントが呼んだツールの実行が、新しい順に並ぶ。`Bash` のようなコマンドだけでなく、プランナーの `add_intent`、ワーカーの `record_fact` や `report_finding`、メインのエージェントの `add_hint` など、タスクの中で呼ばれたすべてのツールが対象である。報告書を書くエージェントや再テストのエージェントが会話の中で呼んだツールは、別の表（`conversation_activities`）に入り、この一覧には並ばない（ソースによる）。

![Tool execution のページ。時刻、タスク、ワーカー、ツール、入力、状態の列があり、planner、work#3、mainagent の呼び出しが並ぶ](../images/screen-tool-runs.png)

表の列は時刻、タスク、ワーカー、ツール、入力、状態である。ワーカーの欄には `planner`、`work#3`、`mainagent` のように、呼んだ役割が出る。状態は、ツールが成功を返したか（`Success`）、失敗を返したか（`Failed`）である。入力の欄には、入力の一行目だけが出る。JSON で渡すツールは `{` だけに見えるので、行を開いて確かめる。

表の上には、次の部品がある。

| 部品 | 働き |
|---|---|
| Search tools / arguments… | ツールの名前と、入力の内容を検索する |
| Task ID | タスクの番号で絞る |
| Statistics | 絞り込みの結果を、ツールごとに集計する |

行を押すと、右から詳細が開く。

![Tool execution details。report_finding の呼び出しで、Input に JSON の入力、Output に、所見を記録したという返答が出ている](../images/screen-tool-runs-detail.png)

「Input」は、ツールに渡した引数の全体、「Output」は、ツールが返した文字列である。この例の `report_finding` の返答には、`evidence_status` が `not_bound` で、自動の紐づけがオフだという中国語の注記が付いている。通信を結びつける設定は [「Traffic: 通信を記録して証拠にする」](traffic.md)にある。

「Statistics」を押すと、ツールごとの呼び出し回数と、失敗の回数が、割合つきで出る。

![Tool call statistics。9 種類のツール、90 回の呼び出し、失敗 2。Bash が 12 回で最も多く、add_intent と add_task_scope、record_fact などが 11 回ずつ続く](../images/screen-tool-runs-stats.png)

「Failed」が付くのは、ツールが失敗を返した呼び出しである。この環境にはタスクを一時停止して、動いていた `Bash` を中断したものがあり、出力は `tool execution interrupted` だった。

この画面は、所見を疑うときの最初の手がかりになる。所見の証拠が、ワーカーが貼った文字列だけなら、同じ時刻の `Bash` の入力と出力を、ここで照らし合わせる。証拠に書かれたコマンドを、ワーカーが実際に実行したのか。出力は証拠の文字列と合っているのか。

API では、`GET /api/commands`（一覧）が `{commands,total}` を、`GET /api/commands/stats`（集計）が `{stats}` を返す。`task`（タスクの番号）と `q`（検索）は、どちらにも渡せる。`page` と `size` を読むのは、一覧だけである。

## LLM records: モデルとのやり取りを読む

ツールの実行の記録からは、ワーカーが何をしたかが分かる。なぜそうしたのかはモデルへの入力と、モデルの応答を読まないと分からない。サイドバーの「LLM records」は、LLM の呼び出しを、一回ずつ記録する画面である。この記録は既定ではオフで、表の上の切り替えを「Recording」にすると、その後の呼び出しから残る。

![LLM Records のページ。時刻、タスク、ワーカー、プロファイル、モデル、遅延、トークン、状態の列に、呼び出しが並ぶ。一行を開くと、下に Request と Response が並ぶ](../images/screen-llm-records.png)

表の列は時刻、タスク、ワーカー、プロファイル、モデル、遅延、トークン（入力と出力）、状態である。次の部品で、絞り込みと整理ができる。

| 部品 | 働き |
|---|---|
| Search Session ID | セッションの識別子で検索する |
| Model | モデルの名前で絞る |
| Select a task… | タスクで絞る |
| Delete task conversations | 選んだタスクの記録を、すべて消す |
| Recording | 記録のオンとオフ |

セッションの識別子は呼び出しの出どころを表す。タスクのプランナーは `exp17-planner`、ワーカーはインテントごとに `exp17-worker-i111` のようになる。報告書を書くエージェントや再テストのエージェントのような、会話型の呼び出しは `conv-16` のように、会話の番号になる。会話型の呼び出しはタスクに結びつかないので、「Task」と「Worker」の欄が `-` になる。

行を押すと、下に「Request」と「Response」が並ぶ。「Request」は、ARTEX が整えて残した形で、システムのプロンプト（`system`）、これまでのやり取り（`messages`）、使えるツールの名前（`tools`）とその数（`tools_count`）が入っている。ワーカーの呼び出しでは、ツールの名前が 30 個あった。ツールの定義は「Request」にはない。システムのプロンプトは中国語である。右上の「Raw」を押すと、モデルの提供元と実際にやり取りした HTTP の本文が出て、ツールの定義もここにある。「Raw」の記録は、この機能が入る前の記録には、ない。

「Delete task conversations」は、タスクを選んでから押す。確認のダイアログには「Permanently deletes all LLM call records for this task (including raw requests/responses). This action can't be undone.」と出る。

## 知っておくこと

LLM の記録には、モデルに送った本文がそのまま残る。標的の応答、ワーカーが読んだファイルの中身、見つかった資産の情報が、含まれうる。外に出してはならない情報を扱うなら、記録はオンにしない、または、確かめ終わったら、そのタスクの記録を消す。記録されるのは、モデルの提供元と交換した HTTP の本文で（ソースのコメントによる）、検証環境の API キーの文字列は、確かめた 5 件のどれにも含まれていなかった。

記録は PostgreSQL の `llm_records` に保存される。タスクをアーカイブするときは、そのタスクの記録もアーカイブに入る（[「一時停止、再開、削除、アーカイブ」](../tasks/control.md)）。タスクを消すときは、「LLM request/response records」のチェックボックスを入れると、記録も一緒に消える。

会話（Chat、報告書、再テストなど）の呼び出しの記録は、タスクに結びつかないので、「Delete task conversations」でも、タスクを消すときのチェックボックスでも消えない。ソースを読むかぎり、画面と API から消す手段は見つからなかった。
