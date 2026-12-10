# ユーザーと権限

同僚の bob に、コンテナの一覧とログだけを見せたい。管理者のパスワードは渡したくないし、うっかり本番のコンテナを止められても困る。Arcane はユーザーにロールを割り当て、ロールが持つ権限だけを許す。ロールの割り当ては、マネージャー全体にもエージェント 1 台だけにも付けられる。

![ユーザーは割り当てで、OIDC のユーザーはグループのマッピングでロールを得る。ロールは権限の束で、足りない権限の操作は 403 になる。API キーは、ロールを通さずに権限を直接選ぶ](../images/access-model.svg)

## 組み込みのロール

最初から、6 つのロールがある。説明は画面の表示のままである。

| ロール | ID | 説明 |
|---|---|---|
| Admin | `role_admin` | Full administrative access |
| Deployer | `role_deployer` | Deploy and lifecycle containers and projects |
| Editor | `role_editor` | Read and write on Docker resources |
| Monitor | `role_monitor` | Observability-only access: logs, dashboards, events |
| No-Shell Editor | `role_no_shell_editor` | Editor without interactive container shell access |
| Viewer | `role_viewer` | Read-only access to all resources |

CLI で割り当てるときは、この ID を使う。画面ではシステムの下の「役割」で一覧できる。次の CLI の出力では、右端の PERMISSIONS が、ロールが持つ権限の数である。

![ロールの一覧。組み込みの 6 つと、あとから作った独自のロール logs-reader が並ぶ。右端の数字が権限の数](../images/screen-roles.png)

```console
$ arcane-cli admin roles list

┌──────────────────────┬─────────────────┬──────────┬───────┬─────────────┐
│ ID                   │ NAME            │ TYPE     │ USERS │ PERMISSIONS │
├──────────────────────┼─────────────────┼──────────┼───────┼─────────────┤
│ role_admin           │ Admin           │ built-in │ 1     │ 236         │
│ role_deployer        │ Deployer        │ built-in │ 0     │ 72          │
│ role_editor          │ Editor          │ built-in │ 0     │ 188         │
│ role_monitor         │ Monitor         │ built-in │ 0     │ 41          │
│ role_no_shell_editor │ No-Shell Editor │ built-in │ 0     │ 187         │
│ role_viewer          │ Viewer          │ built-in │ 0     │ 66          │
└──────────────────────┴─────────────────┴──────────┴───────┴─────────────┘

  Showing: 6/6 roles
```

## ユーザーを作る

システムの下の「Users」で「Create User」を押すか、API で作る。`arcane-cli admin users create` は 3.2.1 では 422 で断られた。CLI が空の `timeFormat` を送り、サーバーが `auto`、`12h`、`24h` のどれかを求めるためである。

```console
$ arcane-cli admin users create --username bob --email bob@example.com --display-name Bob --password 'Bob-passw0rd-2026!' 2>&1 | grep -o '"location":"[^"]*"'
"location":"body.timeFormat"
```

API には `timeFormat` を添えて送る。`X-API-Key` のヘッダーに、管理者の API キーを渡す。この本の環境ではあらかじめ作った管理者の API キーを `~/arcane-key` に保存してある。次の JSON は `~/bob.json` に保存して送る。

```json
{"username": "bob", "email": "bob@example.com", "displayName": "Bob", "password": "Bob-passw0rd-2026!", "timeFormat": "auto"}
```

```console
$ curl -s -X POST localhost:3552/api/users -H "X-API-Key: $(cat ~/arcane-key)" -H 'Content-Type: application/json' -d @bob.json | jq -c '{success, username: .data.username, roles: .data.roleAssignments}'
{"success":true,"username":"bob","roles":[]}
```

作っただけの bob は何もできない。bob でログインして、コンテナの一覧を取ろうとすると、権限が足りないと断られる。ログインは `/api/auth/login` に、ユーザー名とパスワードを送る。返ってきたクッキーを、以降の呼び出しに付ける。

```console
$ curl -s -c bob.jar -X POST localhost:3552/api/auth/login -H 'Content-Type: application/json' -d @bob-login.json | jq -c '{success}'
{"success":true}
$ curl -s -b bob.jar localhost:3552/api/agents/0/containers | jq -r .detail
permission denied: containers:list
```

`permission denied: containers:list` の `containers:list` が足りなかった権限の名前である。権限の名前は `リソース:操作` の形をしている。権限が足りない操作は HTTP の 403 で断られる（ソースで確かめた。上の出力は、応答の `detail` だけである）。

## ロールを割り当てる

`admin roles assign` で、ユーザーにロールを割り当てる。このコマンドはユーザーの手動の割り当てを、指定したものに置き換える。足すのではない。

```console
$ arcane-cli admin roles assign $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="bob") | .id') --role role_viewer

  ✓ User edd7a79f-edc4-4530-b795-a114dc33f36f now has 1 role assignment(s)
$ curl -s -b bob.jar -o /dev/null -w '%{http_code}\n' localhost:3552/api/agents/0/containers
200
$ curl -s -b bob.jar -X POST 'localhost:3552/api/agents/0/containers/web?action=stop' | jq -r .detail
permission denied: containers:stop
```

Viewer は一覧を取れるが、止められない。割り当てを変えたあと、bob にログインし直させる必要はなかった。同じクッキーのまま、次の呼び出しから結果が変わった。

## 独自のロールを作る

Viewer はほとんどのリソースを読める。bob に見せたいのは、コンテナの一覧とログだけである。必要な権限だけを持つロールを作る。

```console
$ arcane-cli admin roles create --name logs-reader -d 'Read container logs' -p containers:list -p containers:read -p containers:logs

  ✓ Role logs-reader created
  ID                 0e00500d-e535-4325-b7c4-72d04ac7b5b8
  Permissions        3
```

権限の名前は `arcane-cli admin roles permissions` で一覧できる。画面の「Create Role」では、同じ一覧がチェックボックスで並ぶ。リソースには `containers` のように「エージェントごと」に付けられるものと、`users` のように「グローバル」にだけ付くものがある。

![ロールの作成の画面。名前と説明を入れ、右の一覧から権限を選ぶ。リソースごとに「グローバル」か「エージェントごと」の札が付いている](../images/screen-role-new.png)

作ったロールを、bob に割り当てる。

```console
$ arcane-cli admin roles assign $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="bob") | .id') --role $(arcane-cli admin roles list --json | jq -r '(.data // .)[] | select(.name=="logs-reader") | .id')

  ✓ User edd7a79f-edc4-4530-b795-a114dc33f36f now has 1 role assignment(s)
$ curl -s -b bob.jar -o /dev/null -w '%{http_code}\n' localhost:3552/api/agents/0/containers
200
$ curl -s -b bob.jar localhost:3552/api/agents/0/projects | jq -r .detail
permission denied: projects:list
```

コンテナの一覧は取れるが、プロジェクトの一覧は断られる。

作ったロールの権限は `admin roles update` で変えられる。組み込みのロールは変えられず、消せない。この 2 つは、ソースで確かめた。動かしてはいない。

## エージェントを絞って割り当てる

ロールの割り当ては、`--role <ロール ID>:<エージェント ID>` の形で、エージェントを絞れる。bob に、docker02 のコンテナだけを操作させる。

```console
$ arcane-cli admin roles assign $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="bob") | .id') --role role_deployer:$(arcane-cli agents list --json | jq -r '(.data // .)[] | select(.name=="docker02") | .id')

  ✓ User edd7a79f-edc4-4530-b795-a114dc33f36f now has 1 role assignment(s)
$ arcane-cli admin roles assignments $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="bob") | .id')

┌───────────────┬──────────────────────────────────────┬────────┬──────────────────┐
│ ROLE          │ SCOPE                                │ SOURCE │ CREATED          │
├───────────────┼──────────────────────────────────────┼────────┼──────────────────┤
│ role_deployer │ 955bd902-65f3-4ec5-b656-42a7f790e624 │ manual │ 2026-12-10 01:44 │
└───────────────┴──────────────────────────────────────┴────────┴──────────────────┘
```

「SCOPE」の列に、`global` ではなく、docker02 のエージェント ID が出た。確かめるために、docker02 に nginx のコンテナ `d2web` を作ってある。docker02 のコンテナは止めて、また起動できる。docker01 のコンテナは止められない。

```console
$ E=$(arcane-cli agents list --json | jq -r '(.data // .)[] | select(.name=="docker02") | .id'); curl -s -b bob.jar -o /dev/null -w 'docker02 stop: %{http_code}\n' -X POST "localhost:3552/api/agents/$E/containers/d2web?action=stop"; curl -s -b bob.jar -o /dev/null -w 'docker02 start: %{http_code}\n' -X POST "localhost:3552/api/agents/$E/containers/d2web?action=start"
docker02 stop: 200
docker02 start: 200
$ curl -s -b bob.jar -X POST 'localhost:3552/api/agents/0/containers/web?action=stop' | jq -r .detail
permission denied: containers:stop
```

このほか、ロールの割り当てはプロジェクトやコンテナなど、特定のリソース 1 つに絞る形も型の定義にある（`resourceType` と `resourceId`）。CLI の `--role` がこの形を受け付けないことは、ソースで確かめた。リソースを絞った割り当ては、動かして確かめていない。

## ユーザーの一覧

画面の「Users」には、ユーザーごとに割り当てられたロールが出る。ロールのないユーザーは「アクセス不可」と表示される。外部のログインで入ったユーザーは、[「OIDC でシングルサインオンにする」](oidc.md)で扱う。次の画面は独自のロールを割り当てた時点のものである。

![ユーザーの一覧。arcane は Admin、bob は logs-reader、OIDC で入った kilgore はロールがなく「アクセス不可」と出ている](../images/screen-users.png)

「Groups」ではユーザーをグループにまとめて、グループにロールを割り当てられる。動かして確かめていない。

パスワードの条件はシステムの下の「認証」の「概要」で決める。既定では 12 文字以上で、大文字、小文字、数字、記号を 1 つずつ含む。ログインが切れるまでの時間（Session Timeout）も、同じ画面で決める。既定は 1440 分で、設定できる範囲は 15 分から 525600 分である。
