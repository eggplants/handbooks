# Webhook で外から Arcane を動かす

CI が新しいイメージを push し終えたら、本番の `web` を更新したい。そのために、CI に Arcane のログイン情報を渡したくはない。Arcane の Webhook は特定の操作 1 つだけを、URL 1 本で呼べるようにする。URL に含めるトークンが、その操作を許す鍵になる。前章の「一般的な Webhook」は Arcane から外へ送るもので（[「通知を受け取る」](README.md)）、この章の Webhook とは向きが逆である。

![CI などがトークンを含む URL に POST すると、Arcane は結びついた操作を 1 つだけ実行する](../images/webhook-trigger.svg)

## Webhook を作る

サイドバーの「システム」の下の「ウェブフック」で、「ウェブフックの作成」を押す。名前、エージェント、対象の種類、対象、アクションを選ぶ。CLI では `arcane-cli webhooks create` である。

![ウェブフックの一覧。deploy-web が、コンテナ web の更新に結びついている](../images/screen-webhooks.png)

対象の種類（`--target`）ごとに選べるアクション（`--action`）は、ソースでは次のように決まっている。ここにない組み合わせが作るときに断られるかは、動かして確かめていない。

| 対象の種類 | 対象（`--target-id`） | アクション |
|---|---|---|
| `container` | コンテナの名前または ID | `update`、`start`、`stop`、`restart`、`redeploy` |
| `project` | プロジェクトの ID | `update`、`up`、`down`、`restart`、`redeploy` |
| `updater` | なし | `run` |
| `gitops` | Git 同期の ID | `sync` |

コンテナを更新する Webhook を作る。トークンは作った直後の 1 回しか表示されないので、ファイルに残しておく。

```console
$ arcane-cli webhooks create --name deploy-web --target container --target-id web --action update --agent 0 --json | jq -r '(.data // .) | .token' | tee ~/webhook-token | cut -c1-24
arc_wh_a11058600c07e1e46
```

`arc_wh_` で始まる長い文字列がトークンである（出力には先頭の 24 文字だけを出した）。一覧に出るのは、先頭の数文字（接頭辞）だけである（画面で確かめた）。

## URL を呼ぶ

トークンを URL に付けて、POST で呼ぶ。ログインは要らない。トークンが唯一の鍵である。

```console
$ curl -s localhost:8400 | grep -o '<title>.*</title>'
<title>Welcome to nginx!</title>
$ curl -s -w '\n%{http_code}\n' -X POST localhost:3552/api/webhooks/trigger/$(cat ~/webhook-token)
{"success":true,"data":{"status":"accepted"}}
202
$ curl -s localhost:8400
v2
```

応答は 202 で、本体の `status` は `accepted` だった。そのあとで確かめると、`web` のページが新しいイメージの内容（`v2`）に変わっていた。202 が表すのは、受け付けたことだけである。操作はバックグラウンドで動き、結果はアクティビティに記録される（[「何が起きたかを調べる」](../events/README.md)）。呼んだ側は、更新が成功したかどうかを、応答からは知れない。

トークンが違うと、404 が返る。

```console
$ curl -s -w '\n%{http_code}\n' -X POST localhost:3552/api/webhooks/trigger/arc_wh_nope
{"success":false,"error":"invalid webhook token"}
404
```

CLI からは、`arcane-cli webhooks trigger` で同じ呼び出しができる（動かして確かめていない）。

## 結果を確かめる

呼び出しが受け付けられても、操作が失敗することがある。たとえば、プロジェクトの Webhook を、プロジェクトの名前で作ると、作成は成功し、呼び出しも `accepted` で受け付けられる。ところが、バックグラウンドの操作は失敗する。

```console
$ arcane-cli webhooks create --name restart-shop-by-name --target project --target-id shop --action restart --agent 0 --json | jq -r '(.data // .) | .token' > ~/shop-token
$ curl -s -X POST localhost:3552/api/webhooks/trigger/$(cat ~/shop-token)
{"success":true,"data":{"status":"accepted"}}
$ arcane-cli activities list --agent 0 --type project_restart -n 1 --json | jq -r '.data[0] | [.type, .status, .latestMessage] | @tsv'
project_restart	failed	project not found
```

アクティビティに、`project not found` で失敗した記録が残った。プロジェクトの Webhook には名前ではなく、プロジェクトの ID を渡す。ID は `arcane-cli projects list` の ID 列で分かる。

```console
$ arcane-cli webhooks create --name restart-shop --target project --target-id $(arcane-cli projects list --agent 0 --json | jq -r '(.data // .)[] | select(.name=="shop") | .id') --action restart --agent 0 --json | jq -r '(.data // .) | .token' > ~/shop-token
$ curl -s -X POST localhost:3552/api/webhooks/trigger/$(cat ~/shop-token)
{"success":true,"data":{"status":"accepted"}}
$ arcane-cli activities list --agent 0 --type project_restart -n 1 --json | jq -r '.data[0] | [.type, .status, .latestMessage] | @tsv'
project_restart	success	Project restarted
```

CI に Webhook を組み込むときは、一度、本物の呼び出しを試して、アクティビティが `success` になることを確かめておく。

## トークンの扱い

トークンを知っていれば、誰でもその操作を呼べる。パスワードと同じように扱い、CI のシークレットに入れて、ログに出さない。一覧に出るのは接頭辞だけで、トークンそのものを、あとから見る方法はない。

漏れたかもしれないときは、Webhook を消して、作り直す。止めるだけなら、`webhooks update` の `--enabled=false` で無効にできる（動かして確かめていない）。

```console
$ arcane-cli webhooks delete $(arcane-cli webhooks list --agent 0 --json | jq -r '.data[] | select(.name=="deploy-web") | .id') --agent 0 --yes

  ✓ Webhook 7b1f799d-3708-4875-addd-1ef5d0cfb8a9 deleted successfully
$ curl -s -w '\n%{http_code}\n' -X POST localhost:3552/api/webhooks/trigger/$(cat ~/webhook-token)
{"success":false,"error":"webhook not found"}
404
```

消したトークンは 404 になる。削除には名前ではなく、一覧の ID を渡す。
