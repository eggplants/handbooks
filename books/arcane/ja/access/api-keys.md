# API キーで自動化する

CI のジョブから、プロジェクト `ci-demo` の再デプロイだけを許したい。ジョブに管理者のパスワードを持たせると、漏れたときに Arcane のすべてを渡すことになる。API キーなら、必要な権限だけを持たせ、期限も付けられる。

## 権限を絞ったキーを作る

画面ではシステムの下の「APIキー」で作る。名前と説明、期限、権限を決める。権限はロールを作るときと同じ一覧から選ぶ。権限はプロジェクト 1 つには絞れない。絞れるのはエージェント単位までである（あとの節で扱う）。

![API キーの作成のシート。名前、説明、期限（Expires）を決め、権限の一覧から必要なものだけを選ぶ](../images/screen-apikey-new.png)

シートには「このキーが使用できる権限を選択してください。自身が保有していない権限を付与することはできません。」とある。この制限は動かして確かめていない。

CLI では `admin api-keys create` に、権限を `-p` で繰り返し渡す。期限は `--expires-at` に RFC 3339 の形で書く。キーは作ったときに 1 度しか表示されない。本に載せるにあたり、キーは先頭だけを残して省いた。出力のキーは `~/ci-deploy.key` に控えた。

```console
$ arcane-cli admin api-keys create ci-deploy -d 'CI から ci-demo を再デプロイする' -p projects:list -p projects:read -p projects:deploy --expires-at 2027-12-31T00:00:00Z | tee ci-deploy.out

  ✓ API key created successfully

  API Key Details
  ID                 39a25b3e-1d4f-47a6-ada2-dcc46a7358f9
  Name               ci-deploy
  Key                arc_cec2…
  Created            2026-12-10 00:22

  Store the token securely - it will not be shown again!
```

## キーで呼び出す

API キーは `X-API-Key` のヘッダーに入れる。ログインも、クッキーも要らない。

```console
$ P=$(arcane-cli projects list --agent 0 --json | jq -r '(.data // .)[] | select(.name=="ci-demo") | .id'); curl -s -o /dev/null -w '%{http_code}\n' -X POST -H "X-API-Key: $(cat ~/ci-deploy.key)" "localhost:3552/api/agents/0/projects/$P/deploy?action=redeploy"
200
```

再デプロイの呼び出しは通った。許していない操作は断られる（HTTP の 403。ソースで確かめた）。ユーザー一覧は `users:list` が要る。

```console
$ curl -s -H "X-API-Key: $(cat ~/ci-deploy.key)" localhost:3552/api/users | jq -r .detail
permission denied: users:list
```

ロールのときと同じく、`permission denied` のあとに、足りなかった権限の名前が出る。

## エージェントを絞ったキー

`<権限>@<エージェント ID>` と書くと、その権限を、1 台のエージェントにだけ付けられる。`@` を付けない権限はすべてのエージェントに及ぶ。

```console
$ E=$(arcane-cli agents list --json | jq -r '(.data // .)[] | select(.name=="docker02") | .id'); arcane-cli admin api-keys create ci-env -p projects:list@$E -p containers:list@$E | tee ci-env.out

  ✓ API key created successfully

  API Key Details
  ID                 315d59f1-d5b1-4cae-a02c-7e43529a8027
  Name               ci-env
  Key                arc_af04…
  Created            2026-12-10 00:22

  Store the token securely - it will not be shown again!
```

docker02 のコンテナの一覧は取れて、docker01 のコンテナの一覧は断られる。

```console
$ E=$(arcane-cli agents list --json | jq -r '(.data // .)[] | select(.name=="docker02") | .id'); curl -s -o /dev/null -w 'docker02: %{http_code}\n' -H "X-API-Key: $(cat ~/ci-env.key)" "localhost:3552/api/agents/$E/containers"
docker02: 200
$ curl -s -H "X-API-Key: $(cat ~/ci-env.key)" localhost:3552/api/agents/0/containers | jq -r .detail
permission denied: containers:list
```

## キーの一覧と失効

キーの一覧は `admin api-keys list` で見られる。キーを消すと、そのキーでの呼び出しは、すぐに断られる（HTTP の 401。ソースで確かめた）。

```console
$ arcane-cli admin api-keys list --json | jq -r '(.data // .)[] | select(.name | startswith("ci-")) | .name'
ci-env
ci-deploy
$ arcane-cli admin api-keys delete $(arcane-cli admin api-keys list --json | jq -r '(.data // .)[] | select(.name=="ci-deploy") | .id') --yes

  ✓ API key deleted successfully
$ curl -s -H "X-API-Key: $(cat ~/ci-deploy.key)" localhost:3552/api/agents/0/projects | jq -r .detail
Unauthorized: invalid API key
```

期限を過ぎたキーが使えなくなることは、動かして確かめていない。

## 管理者に結びつく固定のキー

Arcane を最初に起動するときから、CI などで使うキーを決めておきたいことがある。`ARCANE_ADMIN_STATIC_API_KEY` に値を渡すと、起動のたびに、最初の管理者のキーとして登録される。値は `arcane-cli generate apikey` で作れる。このコマンドはローカルで値を作るだけで、サーバーには何も送らない（ソースで確かめた）。

```console
$ arcane-cli generate apikey | sed -E 's/(arc_.{4}).*/\1…/'
arc_6066…
```

環境変数を外して起動し直すと、登録したキーは消える（ソースで確かめた）。固定のキーは管理者のすべての権限を持つので、権限を絞りたいキーには使わない。

## ログインしたユーザー自身のキー

`arcane-cli auth api-keys` はログインしているユーザー自身のキーを扱う。外部の OIDC プロバイダーで発行した短い期間のトークンを、CI から Arcane のトークンに交換する「フェデレーテッド認証情報」もある（`arcane-cli admin federated create`、`arcane-cli auth federated`）。どちらも動かして確かめていない。
