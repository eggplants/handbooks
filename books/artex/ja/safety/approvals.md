# Approvals: 承認を待つ要求に答える

タスクの状態は `Exploring` のままである。ただ、ワーカーが一つ、動かない。サイドバーの「Approvals」に、橙色の「1」が付いている。そのワーカーは人の返事を待っている。

![Approval History の画面。サイドバーの Approvals に橙色の 1 が付き、見出しの横に 1 pending approval と出る。Awaiting action に、Bash の一件が Pending で並ぶ](../images/screen-approvals-badge.png)

## 要求が届く場所

承認の要求は二つの場合に出る。`Ask the user` のルールに当たった呼び出しと、モデルの判定が `ask` と答えた呼び出しである（「On model failure」を `Switch to ask` にしていれば、判定の失敗も、ここに入る）。

要求は三か所で気づける。

- サイドバーの「Approvals」。待っている件数が橙色の数字で出る。
- タスクの詳細の「Intercept approval」タブ。そのタスクの分だけが出る。「Sessions」の左の一覧でも、待っているワーカーの行に、盾のアイコンが付く。
- チャットの途中で出た要求は、会話の中のカードになる（ソースの記述による。本書の検証では、チャットでは試していない）。

![タスクの詳細の Intercept approval タブ。見出しは Interception Approval で、Awaiting action に Bash の一件が Pending で並ぶ](../images/screen-task-approval-tab.png)

待っているあいだ、その呼び出しを出したワーカーは、止まったままである。検証では、タスクの状態は、`running` のままだった。

## 答える

行の左の矢印を押すと、行が開く。左には、ツールの要求（`Bash` なら、`command` を入れた JSON）が、右には、「Review status」が出る。ルールの名前、理由、出どころの「Source」、要求の時刻、その時点のルールの名前（「Rule snapshot」）が並び、いちばん下に「Allow」と「Deny」がある。

![Awaiting action の行を開いた状態。左にツールの要求の JSON、右に Review status と、黒い Allow と赤い Deny のボタンがある](../images/screen-approvals-pending.png)

「Allow」を押すと、ツールが実行され、ワーカーは続きに進む。検証では、押した時刻に `curl` が動き、`HTTP/1.1 200 OK` がワーカーに返った。履歴の状態は `Allowed` になった。

![承認したあとの履歴。Status が Allowed になり、Decided at に時刻が入っている。下には、拒否された一件の Denied が並ぶ](../images/screen-approvals-history.png)

「Deny」を押すと、ツールは実行されず、ワーカーには、`Intercept rules` の拒否と同じ枠の文が返る。「人工审批未通过（用户拒绝或审批超时）」である。

API でも答えられる。待っている要求は `GET /api/intercept/pending`、答えは `POST /api/intercept/pending/{id}/decide` で、`decision` に `allowed` か `denied` を渡す。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/intercept/pending \
    | jq -c '.pending[] | {id,rule_id,task_id,agent_name,tool_name,status,reason}'
{"id":6,"rule_id":24,"task_id":"29","agent_name":"work#2 · #165","tool_name":"Bash","status":"pending","reason":"Needs a human: curl to acme-shop"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/intercept/pending/6/decide -d '{"decision":"denied"}'
{"ok":true}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/intercept/pending/6/decide -d '{"decision":"allowed"}'
{"error":"이미 처리되었거나 존재하지 않는 승인입니다. 기록을 새로 고쳐 주세요"}
```

二度目の呼び出しはすでに答えた要求への、二つ目の答えである。エラーの文は韓国語で、「すでに処理されたか、存在しない承認です。履歴を読み直してください」という意味になる。有効なのは先に届いた答えで、二つ目はここで断られる。

## 答えが来ないとき

待ちの終わり方は三通りある。

- 人が答える。上で見たとおりである。
- ルールに時間切れがあれば、時間が来たところで、決めておいた動作（`Auto-deny` か `Auto-allow`）が働く。履歴の状態は `Timed out` になる。8 秒に設定したルールでは、要求が出た時刻と決まった時刻の差が、ちょうど 8 秒だった。
- ワーカーが止められる。承認待ちのタスクを一時停止すると、待っていた要求は、拒否として閉じた。履歴の状態は `Denied`、実行の状態は `not_executed` で、理由には、韓国語の「作業が取り消されました」が入っていた。

時間切れのないルールでは、人が答えるまで、ワーカーが永遠に待つ。人のいない時間に走るタスクで、時間切れのない `Ask the user` のルールに当たると、そのワーカーは、答えが来るまで動かない。

## 履歴を読む

画面は見出しの下に、二つの絞り込みを持つ。「Approval status」は、`Pending`、`Allowed`、`Denied`、`Timed out` で、「Verdict source」は、`Model verdict`（モデルの判定）と `Rule verdict`（ルールの判定）である。

履歴には承認を待った要求だけでなく、ルールとモデルが決めた `Allow` と `Deny` の記録も入る。待たずに通った呼び出しと、待たずに止まった呼び出しを、あとから数えられる。何にも当たらず、モデルの判定も無効のまま通った呼び出しは、記録されない。

| 列 | 内容 |
|---|---|
| `#` | 記録の番号 |
| Tool | ツールの名前 |
| Source | タスクの番号と、どのワーカーの、どの意図か（`work#1 · #145`）。チャットの要求なら、会話の番号 |
| Matched rule | 当たったルールの名前と、理由。モデルの判定には、「Model verdict」のラベルが付く |
| Parameters | ツールの入力の JSON |
| Status | `Pending`、`Allowed`、`Denied`、`Timed out` |
| Requested at、Decided at | 要求の時刻と、決まった時刻 |

API は `GET /api/intercept/history` である。`page`、`size`、絞り込みの引数を何も渡さないと、最大 200 件が、`items` と `total` だけの形で返る。渡すと、`items`、`page`、`page_size`、`total` が返る（`size` は 1〜100、既定は 20）。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/intercept/history \
    | jq -c '.items[] | {id,rule_id,task_id,status,decision_source}'
{"id":6,"rule_id":24,"task_id":"29","status":"denied","decision_source":"rule"}
{"id":5,"rule_id":null,"task_id":"28","status":"allowed","decision_source":"model"}
{"id":4,"rule_id":null,"task_id":"27","status":"denied","decision_source":"model"}
{"id":3,"rule_id":null,"task_id":"26","status":"timeout","decision_source":"rule"}
{"id":2,"rule_id":null,"task_id":"25","status":"allowed","decision_source":"rule"}
{"id":1,"rule_id":null,"task_id":"24","status":"denied","decision_source":"rule"}
```

`rule_id` が `null` の行は二通りある。`decision_source` が `model` の行は、モデルの判定で、もともと当たったルールがない。`decision_source` が `rule` の行は、当たったルールをあとで消した行である。画面の「Matched rule」の列には、どちらにも「The rule was not recorded or has been deleted」と出る。ルールをあとで消した行では、記録の詳細（`GET /api/intercept/history/{id}`）の `audit` に、決まった時点のルールの名前が残る。

行を開いて「View context and execution result」を押すと、その呼び出しの前後が見える。`audit` には、ルールの名前、最初の動作（`initial_action`）と最後の動作（`effective_action`）、入力の SHA-256、そのときの会話の一部（許可した呼び出しには残らない。ソースの読みによる）、ツールの出力が入る。実行の状態は次のどれかで出る。

| 画面の表示 | 意味 |
|---|---|
| Not started yet | 承認を待っていて、まだ動いていない |
| Not executed | 拒否や時間切れで、実行されなかった |
| Allowed, awaiting execution result | 通ったが、結果がまだ来ていない |
| Execution succeeded、Execution failed | 実行して、成功、または失敗した |
| Execution result unknown、Couldn't correlate execution result | 同じ引数の呼び出しが同時にあり、結果をどれとも結びつけられない |

実行の前後のイベントは `GET /api/intercept/history/{id}/execution` で取れる。承認したタスクでは `tool_use` と、`tool_result` の二つが返った。モデルの判定には判定のときにモデルへ送った入力（「Model review input」）も残る。

## 知っておくこと

- 履歴の理由の文はルールに自分で書いたものなら、その言語になる。ARTEX が作る文は、韓国語である。ワーカーに返る枠の文は中国語である。
- 履歴はデータベースの `intercept_pending` のテーブルに入る。ルールを消しても、記録は消えない。会話を消すと、その会話の承認の記録も一緒に消える（ソースによる）。
