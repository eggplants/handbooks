# Tasks: 最初の調査を走らせる

標的の説明と、達成したいことを、それぞれ一文ずつ書く。ARTEX に最初に渡すのは、それだけである。ここでは、自分で用意した小さなウェブサーバー `acme-shop` の最上位のページを、一度だけ読ませる。

## タスクを作る

サイドバーの「Tasks」を開き、「New task」を押す。

![New task のシート。Name に acme-shop-headers、Description と Goal に標的と達成したいことが入っている](../images/screen-task-new.png)

必須なのは、「Description」と「Goal」の二つである。どちらかが空だと、「Enter a description and goal」と出て作れない。

- Description: 標的と、その背景。欄に薄く出ている例は `Test the site example.com` である。
- Goal: 達成したいこと。欄の例は `Gain admin page access, gain server access` である。

本書の例には次の文を入れた。標的は `acme-shop` のコンテナだけで、ほかには触れないことを、説明の中で先に述べている。

```text
Description: Authorized lab test of the fictional Acme Shop at http://acme-shop:8080/ (our own container, no other target)
Goal: Record what the top page of http://acme-shop:8080/ reveals in its response headers
```

Name はあとで見分けるための名前で、省いてもよい。ほかの欄（カテゴリー、ファイルのアップロード、前のタスクの引き継ぎ、タスクごとの資産のルール、LLM の切り替え順、タイムアウトなど）は、[「タスクを作る: 目標、スコープ、制約」](../tasks/create.md)で説明する。

「Create」を押すと、タスクが作られて、一覧に並ぶ。ARTEX は作った直後に二つのことをする。

1. 説明と目標の文章から標的を取り出して、資産として登録する。最初に見つかった URL、なければ IP アドレス、なければドメインを使う。見つからなければ、標的の host か IP を読み取れなかったので、スコープを手で設定してほしい、という意味の行がログに出る。
2. 入力した Goal を、調査の目標（画面では Goal）に分ける。分け方は LLM が決める。LLM が分けられなかったときは、入力した Goal の文がそのまま一つの目標になる。

## 動きを見る

タスクの一覧の「Status」は `Created`、`Queued`、`Running`、`Paused`、`Done`、`Failed`、`Timed out` のどれかになる。一覧の行を開くと、タスクの詳細に入る。

「Sessions」のタブには、タスクで動いたエージェントの会話が、役割ごとに並ぶ。「Main agent」は人が話しかける相手で、「Planner」は次に調べる方向を決め、「Workers」はその方向を実際に調べる。「System audit」には LLM の切り替えのような、システムの出来事が残る。

![タスクの詳細の Sessions のタブ。ワーカーのセッションが開き、Bash で curl を実行し、record_fact と report_finding を呼んだことが分かる](../images/screen-task-worker.png)

ワーカーのセッションを開くと、実行したコマンドが見える。この例では `curl -si --max-time 10 http://acme-shop:8080/ | head -n 8` を一度だけ実行し、返ってきた `Server` ヘッダーを `record_fact`（確かめた観察の記録）と `report_finding`（所見の報告）に書いている。右上の `Input 400`、`Output 40` は、このセッションが使ったトークンである。

サーバーのログにも、進み方が出る。タスクの進行の行は中国語で出る。

```console
$ docker logs artex 2>&1 | grep 'task 8'
2026/12/09 21:08:46 [task] 新建任务 #8 «Authorized lab test of the fictional Acme Shop at http://acme-shop:8080/ (our own container, no other target)» 目标: Record what the top page of http://acme-shop:8080/ reveals in its response head
2026/12/09 21:08:46 [seed] task 8: 目标站点 http://acme-shop:8080
2026/12/09 21:08:47 [planner] task 8 规划中…(edge 触发)
2026/12/09 21:08:47 [planner] task 8 规划完成
2026/12/09 21:08:48 [worker work#2] task 8 领取意图 #63
2026/12/09 21:08:48 [worker work#2] task 8 意图 #63 结束: done (写回 事实1 资产0 漏洞1)
2026/12/09 21:08:49 [planner] task 8 规划中…(edge 触发)
2026/12/09 21:08:49 [planner] task 8 判定目标达成: 所有 1 个目标均已 met（最后由 goal 62 触发）
```

読み方は次のとおりである。「新建任务」はタスクを作ったこと。「目标站点」は説明から標的を取り出して資産にしたこと。「规划中」と「规划完成」は、プランナーが次の方向を考え、決めたこと。「领取意图」は、ワーカーが方向（インテント）を一つ受け取ったこと。「意图 … 结束: done」は、そのワーカーが終わったこと（`写回` の後ろは、記録した事実が 1 件、資産が 0 件、所見が 1 件という意味である）。最後の「判定目标达成」は、プランナーがすべての目標を満たしたと判断したことである。

タスクは、すべての目標が満たされたと判定されると、`Done` になる。スタブは待たずに答えるので、ここまでが数秒で終わった。実在のモデルを使うと、モデルの応答を待つぶん、長くかかる。

## 途中で止める

走っているタスクは一覧の行の操作か、詳細のヘッダーの「Pause」で止められる。止めたあとは、同じ場所の「Resume」で続けられる。止め方と、止まったあとの状態は、[「一時停止、再開、削除、アーカイブ」](../tasks/control.md)で説明する。

次は見つかった所見を読む。[「Findings: 所見とレポートを読む」](read-results.md)に進む。
