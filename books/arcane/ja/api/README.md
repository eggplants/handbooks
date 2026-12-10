# API を直接呼ぶ

CLI にない操作を使いたい、あるいは `arcane-cli` を入れられない場所（CI のコンテナなど）から Arcane を動かしたい。Arcane の画面も CLI もすべての操作を、HTTP の API で行っている。同じ API を、`curl` で直接呼べる。

## 認証の 3 つの形

API は次のどれかで認証する。

| 形 | 使い方 | 向いている場面 |
|---|---|---|
| API キー | `X-API-Key: arc_…` のヘッダー | スクリプト、CI。権限を絞れる（[「API キーで自動化する」](../access/api-keys.md)） |
| Bearer トークン | `Authorization: Bearer <JWT>` のヘッダー。`POST /api/auth/login` が返す `data.token` | 短いあいだだけ使うスクリプト |
| クッキー | `POST /api/auth/login` が返すクッキー | ブラウザー。画面はこれを使う |

ログインはユーザー名とパスワードを送る。

```console
$ curl -s -X POST localhost:3552/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"Arcane-alice-2026"}' | jq -c '{success, keys: (.data | keys)}'
{"success":true,"keys":["expiresAt","refreshToken","status","success","token","user"]}
```

OpenAPI の定義は `/api/openapi.json` で取れる。エージェントでは無効で、マネージャーだけが返す（ソースで確かめた）。

```console
$ curl -s localhost:3552/api/openapi.json | jq -c '{title: .info.title, version: .info.version, paths: (.paths | length)}'
{"title":"Arcane API","version":"3.2.1","paths":352}
```

## エージェントの ID とパス

リソースを扱う API のパスは `/api/agents/<エージェント ID>/…` の形をしている。マネージャーのホストは、ID が `0` である。コンテナの一覧は `/api/agents/0/containers`、docker02 なら `/api/agents/<docker02 の ID>/containers` になる。ユーザー、ロール、認証の設定など、エージェントを選ばないものは、`/api/users`、`/api/roles` のように `agents` を挟まない。

操作は HTTP のメソッドと、`action` のクエリで表す。コンテナは名前か ID でパスに書く。`api-demo` という名前のコンテナを用意して、止めて、また起動する。

```console
$ curl -s -o /dev/null -w '%{http_code}\n' -X POST -H "X-API-Key: $(cat ~/arcane-key)" 'localhost:3552/api/agents/0/containers/api-demo?action=stop'
200
$ docker ps -a --filter name=api-demo --format '{{.Names}}: {{.Status}}'
api-demo: Exited (0) Less than a second ago
$ curl -s -o /dev/null -w '%{http_code}\n' -X POST -H "X-API-Key: $(cat ~/arcane-key)" 'localhost:3552/api/agents/0/containers/api-demo?action=start'
200
$ docker ps -a --filter name=api-demo --format '{{.Names}}: {{.Status}}'
api-demo: Up Less than a second
```

## 応答の形

成功した応答は `success` と `data` を持つ。一覧はさらに `pagination` を持つ。1 回に返す件数は `limit` で、読み始める位置は `start` で決める。

```console
$ curl -s -H "X-API-Key: $(cat ~/arcane-key)" 'localhost:3552/api/agents/0/containers?limit=2&start=0' | jq -c '{success, n: (.data | length), pagination}'
{"success":true,"n":2,"pagination":{"totalPages":5,"totalItems":10,"currentPage":1,"itemsPerPage":2,"grandTotalItems":10,"hasNextPage":true}}
```

失敗した応答は、エンドポイントによって形が違う。`title`、`status`、`detail` を持つ JSON を返すものは、`detail` に理由が入る（権限が足りないときの `permission denied: containers:stop` はこの形である。例は[「ユーザーと権限」](../access/README.md)にある）。存在しないパスなどは `{"success": false, "error": "…"}` を返す。

```console
$ curl -s -H "X-API-Key: $(cat ~/arcane-key)" localhost:3552/api/nothing-here
{"success":false,"error":"API endpoint not found: /api/nothing-here"}
```

## 回数の制限

ログインなど、認証に関わるパスには接続元の IP アドレスごとに、1 分あたりの回数の制限がある。ソースで確かめた主なパスは、次のとおりである。`/api/auth/login` と、パスワードの変更、パスキーのログイン、`/api/oidc/callback` が 1 分に 5 回（バースト、つまり連続で受け付ける上限も 5）で、トークンの更新と OIDC のデバイス認可が 1 分に 30 回である。超えると、429 が返る。

```console
$ for i in 1 2 3 4 5 6 7; do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:3552/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'; done; echo
401 401 401 401 401 429 429
```

リバースプロキシの後ろで動かすと、すべてのクライアントが、プロキシの 1 つの IP アドレスから来たように見える。このとき、この制限は全員で共有になる（[「リバースプロキシの後ろに置く」](../ops/README.md)）。

## ログインも API キーも使わずに Webhook で呼ぶ

CI から、ログインも API キーも使わずに、1 つの操作だけを呼ぶ方法もある。Webhook である（[「Webhook で外から Arcane を動かす」](../notify/webhooks.md)）。
