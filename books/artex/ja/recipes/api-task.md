# `curl` と `jq` で API からタスクを作る

夜のうちに標的を一つ調べさせて、朝には所見の一覧だけを受け取りたい。画面は開かない。ARTEX の画面は、すべて同じ API の上に載っているので、ログインとタスクの作成と結果の取得は、`curl` と `jq` だけでできる。

流れは四つである。トークンを取る。タスクを作る。終わるまで待つ。所見と報告書を取る。最後に、四つを一つのシェルスクリプトにまとめる。

実行例は `http://127.0.0.1:8787` の ARTEX に向けて書いた。パスワードは環境変数 `ARTEX_PASSWORD` に入れておく。`read -rs ARTEX_PASSWORD; export ARTEX_PASSWORD` と打てば、画面にもシェルの履歴にも残らない。

## トークンを取る

`POST /api/auth/login` に、ユーザー名 `ARTEX` とパスワードを渡すと、トークンが返る。パスワードを `curl` の引数に書くと、`ps` で見えるので、`jq` で本文を作って、標準入力（`-d @-`）から渡す。

```console
$ BASE=http://127.0.0.1:8787
$ TOKEN=$(jq -n '{username:"ARTEX",password:env.ARTEX_PASSWORD}' \
    | curl -sS --fail-with-body -X POST $BASE/api/auth/login \
        -H 'Content-Type: application/json' -d @- | jq -r .token)
$ echo "${#TOKEN} chars, starts with ${TOKEN:0:10}"
147 chars, starts with eyJhbGciOi
```

トークンは JWT で、有効期間は 7 日である。以後の要求には `Authorization: Bearer` で付ける。付けないと、401 が返る。

```console
$ curl -s -w '\n%{http_code}\n' $BASE/api/tasks
{"error":"Authentication is required"}
401
```

毎回付けるのは面倒なので、関数にしておく。`--fail-with-body` は、HTTP のエラーのとき、`curl` を終了コード 22 で終わらせる。

```console
$ api() { curl -sS --fail-with-body \
    -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' "$@"; }
```

パスワードを誤ると、`{"error":"Incorrect username or password"}` が 401 で返る。短い間に誤りが続くと、ログインは一時的に止まる。逆プロキシの後ろに置いたときの扱いは、[「アクセスの制限: バインドアドレスと CORS」](../ops/network.md)にある。

## タスクを作る

`POST /api/tasks` に、説明と目標を渡す。ID は数字ではなく文字列で返る。

```console
$ ID=$(jq -n '{name: "top page headers",
    description: "Read the top page of http://acme-shop:8080/ once.",
    goal: "Record what the response headers of http://acme-shop:8080/ reveal about the server"}' \
  | api -X POST $BASE/api/tasks -d @- | tee /dev/stderr | jq -r .id)
{"id":"50","exploration_id":50,"name":"top page headers", ...(以下は省略)
$ echo $ID
50
```

応答はタスクの全体で長い。上の出力は先頭だけを示した。`status` は `created` で、まもなく `running` に変わる。

渡せる項目は画面の「New task」のシートに対応する。画面の入力がそのまま API の項目になるので、使い方は[「タスクを作る: 目標、スコープ、制約」](../tasks/create.md)を見る。違うのは、単位と、既定の扱いである。

| 項目 | 内容 |
|---|---|
| `description`、`goal` | 説明と目標。説明が空だと、説明は「未命名任务」になる |
| `name` | 一覧で見分ける名前。省くと、名前なしになる |
| `timeout_seconds` | 時間切れまでの**秒**数。画面は分で指定する。0 か省略で、無制限 |
| `plan_heartbeat_seconds` | プランナーを定期的に起こす間隔の秒数。0 か省略で 600。600 より小さい値は、600 に引き上げられる |
| `seed_first_intent` | `true` で、作った直後に説明と目標を一つのインテントとして出す。省くと `false` |
| `coverage_enabled` | 調べた割合の計算。省くと `true`。作るときにだけ決まる |
| `llm_profile_ids` | このタスクが使うプロファイルの ID を、順に並べる。先頭が今のモデル。`llm_profile_id` に一つだけ渡してもよい |
| `category_id` | タスクの分類の ID |
| `source_task_ids` | 引き継ぐ前のタスクの ID。最大 8 件 |
| `company_ids` | 結びつける会社の ID。最大 32 件 |
| `intercept_rules` | このタスクだけの資産のルール。項目は `enabled`、`action`（`block` か `allow`）、`kind`、`pattern`、`note` |

`timeout_seconds` に 600 を渡したタスクは、最初に動き出してから 10 分後が期限になった。ログに `[deadline] task 46 首次运行,截止于 2026-12-10 00:10:57` と出て、最初の実行が 00:00:57 だった。

遮断のルールは作るときに渡すと、そのタスクのルールになる。`kind` の名前は [「Asset blocking: 触れてはいけない対象を除く」](../assets/blocking.md)の表と同じである。

```console
$ jq -n '{description: "...", goal: "...", intercept_rules: [
    {enabled: true, action: "block", kind: "fuzzy_domain",
     pattern: "blocked.example.com", note: "never touch"}]}' \
  | api -X POST $BASE/api/tasks -d @- | jq -c '{id, status}'
{"id":"49","status":"created"}
$ api $BASE/api/tasks/49/intercept-rules | jq -c '.rules[] | {kind, pattern, action}'
{"kind":"fuzzy_domain","pattern":"blocked.example.com","action":"block"}
```

誤った入力は 400 で返る。

- 壊れた JSON: `{"error":"bad json: unexpected EOF"}`
- 存在しないプロファイルの ID: `{"error":"LLM configuration #99999 not found, or its API Key is not set"}`
- 存在しない `kind`: `{"error":"작업 수준 가로채기 규칙이 올바르지 않습니다: Invalid kind value: domain"}`

ほかのエラーは英語で返ったが、三つ目だけは、前半が韓国語のまま返った。意味は「タスクごとの遮断ルールが正しくありません」である。

## 終わるまで待つ

`GET /api/tasks/{id}` の `status` を、数秒おきに読む。

```console
$ api $BASE/api/tasks/$ID | jq -c '{id, status, completed_at}'
{"id":"50","status":"done","completed_at":"2026-12-10T00:04:47Z"}
```

`status` が取る値は `created`、`queued`、`running`、`paused`、`done`、`failed`、`timeout` である。終わりを示すのは、`done`、`failed`、`timeout` の三つだけで、ソースもこの三つを終端の状態として扱う。`paused` は終わりではない。一時停止を解く人がいなければ、いつまでも変わらないので、待つループには時間の上限を付けておく。

ワーカーに少し待ちを入れた別のタスクで、状態の移り方を見た。作った直後が `created`、まもなく `running`、最後が `done` である。3 秒おきに読んで、`running` が 14 回続き、45 秒後に `done` になった。

目標がいくつ満たされたか、所見がいくつあるかは、一覧の `GET /api/tasks` から読む。応答は `active` と `tasks` を持つオブジェクトである。

```console
$ api $BASE/api/tasks | jq -c --arg id "$ID" '.tasks[]
    | select(.id == $id) | {id, status, goals_met, goals_total, findings}'
{"id":"50","status":"done","goals_met":1,"goals_total":1,"findings":{"critical":0,"high":0,"medium":0,"low":1}}
```

同じ項目は詳細の `GET /api/tasks/{id}` にもあるが、詳細の応答はこれらを埋めない。どの状態のタスクでも、いつも 0 である。件数は一覧から読む。目標そのものは `GET /api/tasks/{id}/goals` で読める。

```console
$ api $BASE/api/tasks/$ID/goals | jq -c '.goals[] | {id, state, text}'
{"id":"267","state":"met","text":"Record what the response headers of http://acme-shop:8080/ reveal about the server"}
```

## 所見と報告書を取る

タスクの所見は `GET /api/exploration/findings?task=ID` で、配列として返る。つなげた前のタスクの所見も、読み取り専用で含まれる。

```console
$ api "$BASE/api/exploration/findings?task=$ID" \
    | jq -c '.[] | {id, finding_id, severity, name, status}'
{"id":"270","finding_id":"44","severity":"low","name":"Server header discloses the implementation and its version","status":"pending"}
```

`id` は、探索の記録（グラフ）の中のノードの ID で、`finding_id` は、所見そのものの ID である。一つの所見を取る API や、書き出しの `ids` には、`finding_id` を渡す。

`task` の代わりに `task_id` を使うと、全体の一覧をタスクで絞り込める。絞り込み（`task_id`、`severity`、`status`、`vulnclass`、`q`（検索語）、`sort`）が効くのは、`page` か `limit` も渡したときだけである。どちらも渡さないと、絞り込みは無視されて、全タスクの所見が新しい順に最大 500 件、配列で返る。`page` か `limit` を渡すと、ページ付きのオブジェクトが返る。

```console
$ api "$BASE/api/exploration/findings?task_id=$ID&severity=low&page=1&limit=5" \
    | jq -c '{total, page, page_size, items: [.items[] | {id, severity}]}'
{"total":1,"page":1,"page_size":5,"items":[{"id":"44","severity":"low"}]}
```

このとき `id` は `finding_id` と同じ値になる。

タスクの報告書は `GET /api/report?task=ID` で、Markdown として返る。見出しや項目の名前は韓国語である。

```console
$ api "$BASE/api/report?task=$ID" | head -n 5
# 침투 테스트 보고서: Read the top page of http://acme-shop:8080/ once.

- **작업 목표**: Record what the response headers of http://acme-shop:8080/ reveal about the server
- **생성 시각**: 2026-12-10 00:04:53
```

所見を CSV や JSON で書き出すには、`GET /api/exploration/findings/export` を使う。指定の仕方は、[「Findings: 所見を整理する」](../results/findings.md)に実行例がある。

## 一つのスクリプトにまとめる

ここまでを、一つにまとめる。説明と目標を引数に取り、終わったら、所見を一行ずつ出して、報告書を `report-ID.md` に保存する。進み具合は標準エラーに出す。

```bash
#!/usr/bin/env bash
# usage: ARTEX_PASSWORD=... ./run-task.sh DESCRIPTION GOAL
set -euo pipefail

BASE=${ARTEX_URL:-http://127.0.0.1:8787}
: "${ARTEX_PASSWORD:?set ARTEX_PASSWORD}"

TOKEN=$(jq -n '{username:"ARTEX",password:env.ARTEX_PASSWORD}' \
  | curl -sS --fail-with-body -X POST "$BASE/api/auth/login" \
      -H 'Content-Type: application/json' -d @- \
  | jq -r .token)

api() {
  curl -sS --fail-with-body -H "Authorization: Bearer $TOKEN" \
    -H 'Content-Type: application/json' "$@"
}

ID=$(jq -n --arg d "$1" --arg g "$2" \
    '{name:"api task", description:$d, goal:$g}' \
  | api -X POST "$BASE/api/tasks" -d @- | jq -r .id)
echo "created task $ID" >&2

while :; do
  STATUS=$(api "$BASE/api/tasks/$ID" | jq -r .status)
  echo "status: $STATUS" >&2
  case $STATUS in done|failed|timeout) break ;; esac
  sleep 5
done

api "$BASE/api/exploration/findings?task=$ID" \
  | jq -r '.[] | [.finding_id, .severity, .name] | @tsv'
api "$BASE/api/report?task=$ID" > "report-$ID.md"
echo "saved report-$ID.md" >&2
```

このスクリプトの待つループには、上限を付けていない。`paused` のタスクでは終わらないので、実際に使うときは、`timeout 3600 ./run-task.sh ...` のように、全体に時間の上限を付ける。

動かすと、次のように出る。所見の行だけが標準出力で、ほかは標準エラーである。

```console
$ ARTEX_PASSWORD=... ./run-task.sh \
    'Read the top page of http://acme-shop:8080/ once.' \
    'Record what the response headers of http://acme-shop:8080/ reveal about the server'
created task 48
status: created
status: running
status: running
status: running
status: running
status: running
status: running
status: running
status: running
status: done
42	low	Server header discloses the implementation and its version
saved report-48.md
```

実行例の `ARTEX_PASSWORD=...` は値を省いて書いた。実際には、環境変数に入れておくか、そのコマンドの前に付ける。

## 失敗したときの見え方

`--fail-with-body` を付けた `curl` は HTTP のエラーを終了コード 22 で返す。`set -e` を付けたスクリプトはそこで止まる。パイプの途中で止まるので、エラーの本文は画面に出ない。

| 状況 | 画面に出るもの | 終了コード |
|---|---|---|
| パスワードの誤り | `curl: (22) The requested URL returned error: 401` | 22 |
| `ARTEX_PASSWORD` が未設定 | `./run-task.sh: line 6: ARTEX_PASSWORD: set ARTEX_PASSWORD` | 1 |
| ARTEX に届かない | `curl: (7) Failed to connect to 127.0.0.1 port 9 after 0 ms: Could not connect to server` | 7 |

本文を読みたいときは、同じ要求を、`-sS --fail-with-body` を外して、単独で打つ。`curl -i` なら、応答のヘッダーも見える。

## 知っておくこと

- ID は文字列で返る。`jq` で比べるときは、`select(.id == $id)` のように、`--arg` で渡す。
- 終わりは `done`、`failed`、`timeout` の三つである。`paused` は終わりではないので、待つループには上限を付ける。
- 目標と所見の件数は、一覧から読む。詳細の応答ではどの状態のタスクでも 0 だった。
- `timeout_seconds` は秒である。画面は分で指定する。
- 報告書の見出しは韓国語である。報告書として渡すときは、見出しを書き換える。
- トークンの有効期間は 7 日である。長く動かすスクリプトは、期限が切れたら、ログインし直す。
- アカウントは `ARTEX` の一つだけなので、トークンがあれば、すべての操作ができる。トークンはパスワードと同じ重さで扱う。
