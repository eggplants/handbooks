# OIDC でシングルサインオンにする

社内には、すでに ID プロバイダー（Keycloak、Google Workspace など）がある。Arcane のために、ユーザーとパスワードをもう 1 つ増やしたくない。Arcane は OIDC に対応していて、プロバイダーで認証されたユーザーを、初回のログインで自動的に作る。プロバイダーが返すグループの情報から、ロールも割り当てられる。

ここでは、手元で動かせる OIDC プロバイダーの Dex（v2.45.1）を使う。Dex の「モック」のコネクターはパスワードを聞かずに、固定のユーザー Kilgore Trout を、グループ `authors` の一員として通す。

## プロバイダーに Arcane を登録する

プロバイダー側には Arcane を「クライアント」として登録する。決めるのは、クライアント ID、クライアントシークレット、リダイレクト URI の 3 つである。リダイレクト URI は Arcane の URL に `/auth/oidc/callback` を付けたものになる。ここでは、次の設定で Dex を起動した。

```yaml
issuer: http://10.89.77.2:18085/dex
storage:
  type: sqlite3
  config:
    file: /var/dex/dex.db
web:
  http: 0.0.0.0:18085
oauth2:
  skipApprovalScreen: true
staticClients:
  - id: arcane
    name: Arcane
    secret: arcane-oidc-secret-2026
    redirectURIs:
      - http://10.89.77.2:3552/auth/oidc/callback
connectors:
  - type: mockCallback
    id: mock
    name: Example
```

リダイレクト URI はログインの要求の `Origin` ヘッダーから組み立てる。なければ `X-Forwarded-Host` と `X-Forwarded-Proto`、さらに `Host` の順に決め、どれも無いときだけ `ARCANE_APP_URL` を使う（ソースで確かめた）。プロバイダーに登録した URI と 1 文字でも違うと、プロバイダーが断るはずである（Dex では確かめていない）。次のコマンドで、Dex が Arcane の読む設定を返すことを確かめておく。

```console
$ curl -s http://10.89.77.2:18085/dex/.well-known/openid-configuration | jq -c '{issuer, authorization_endpoint, device_authorization_endpoint}'
{"issuer":"http://10.89.77.2:18085/dex","authorization_endpoint":"http://10.89.77.2:18085/dex/auth","device_authorization_endpoint":"http://10.89.77.2:18085/dex/device/code"}
```

## Arcane に設定する

システムの下の「認証」の「OIDC」のタブで設定する。「OIDC Authentication」のスイッチを入れ、Client ID、Client Secret、Issuer URL を入力する。Issuer URL を渡すと、Arcane は、プロバイダーの `/.well-known/openid-configuration` から、認可やトークンのエンドポイントを自分で見つける。

![OIDC の設定。Client ID、Client Secret、Issuer URL、プロバイダー表示名、Scopes、グループのクレームを入力する](../images/screen-oidc-settings.png)

項目の名前は、画面では訳が混ざっている。「団体による主張」は英語では Groups Claim で、プロバイダーが返すグループの情報を、どのクレームから読むかを決める（既定は `groups`）。

CLI では `settings update` に、設定を書いた JSON を渡す。認証の設定は環境ごとの設定とは別の範囲にあるため、`--scope authentication` を付ける。

```console
$ cat oidc.json
{"oidcClientId": "arcane", "oidcClientSecret": "arcane-oidc-secret-2026", "oidcIssuerUrl": "http://10.89.77.2:18085/dex", "oidcScopes": "openid email profile groups", "oidcProviderName": "Example", "oidcEnabled": "true"}
$ arcane-cli settings update --scope authentication --agent 0 -f oidc.json --yes

  ✓ Settings updated successfully
```

4 つの点に注意する。

- 発行元の URL を変えるときは、クライアントシークレットも同じ更新に入れる。1 つずつ設定すると、`Changing OIDC issuer URL requires re-entering the oidcClientSecret` で断られる。また、`oidcEnabled` を先に入れると、`oidcIssuerUrl is required when oidcEnabled is on` で断られる。1 つの JSON にまとめれば、順序を気にしなくてよい
- `--agent 0` を付ける。付けないと、CLI は、すべてのエージェントに対して同じ更新を送り、docker02 の分も出力に並ぶ。認証の設定はマネージャーに 1 つしかない
- グループの情報を受け取るには、スコープに、プロバイダーが求める名前（Dex なら `groups`）を入れる
- プロバイダーの署名鍵が変わると、ログインが `failed to verify signature` で失敗することがある。Dex を、ストレージをメモリにして起動し直したところ（署名鍵が作り直される）、Arcane が前の鍵を覚えているあいだは、ログインが失敗した。マネージャーを再起動すると直った。上の設定の Dex は鍵をファイルに保存するので、起動し直しても同じ鍵を使う

設定すると、ログイン画面に、プロバイダーのボタンが現れる。ボタンに出る名前は設定の「プロバイダー表示名」（`oidcProviderName`）で決まる。

![ログイン画面。ユーザー名とパスワードの下に、「Or continue with」と、OIDC プロバイダーのボタン Example が出ている](../images/screen-login-oidc.png)

## ログインしてユーザーが作られるまで

ボタンを押すと、ブラウザーは Arcane からプロバイダーのログイン画面へ移り、また Arcane に戻る。

![OIDC のログインの流れ。ブラウザーが Arcane に認可 URL を尋ね、プロバイダーで認証し、code と state を持って Arcane に戻る。Arcane は code をトークンに交換して、ユーザーを作る](../images/oidc-flow.svg)

画面を使わずに、同じ流れを確かめる。ブラウザーが受け持つ ①〜④ を、次のスクリプトが代わりにやる。

- ① と ②: 認可 URL を Arcane に尋ね（`POST /api/oidc/url`）、その URL からプロバイダーへ移る。モックのコネクターなら、リダイレクトを辿るだけで認証が済む
- ③: プロバイダーが `code` と `state` を付けて、Arcane のコールバックの URL へ戻す
- ④: `code` と `state` を Arcane に渡す（`POST /api/oidc/callback`）

⑤（`code` をトークンに交換する）と ⑥（ユーザーを作り、ロールを付け直す）は、Arcane が ④ の呼び出しの中で行う。

```sh
B=http://10.89.77.2:3552/api
O=http://10.89.77.2:3552
rm -f /tmp/arc.cookies /tmp/dex.cookies
AU=$(curl -s -c /tmp/arc.cookies -X POST $B/oidc/url -H 'Content-Type: application/json' -H "Origin: $O" -d "{\"redirectUri\":\"$O/auth/oidc/callback\"}" | jq -r .authUrl)
LOC="$AU"
for i in 1 2 3 4 5; do
  OUT=$(curl -s -c /tmp/dex.cookies -b /tmp/dex.cookies -o /dev/null -w '%{http_code} %{redirect_url}' "$LOC")
  LOC=${OUT#* }
  echo "hop$i: ${OUT%% *} -> ${LOC%%\?*}"
  case "$LOC" in *auth/oidc/callback*) break;; esac
  case "$LOC" in http*) ;; *) LOC="http://10.89.77.2:18085$LOC";; esac
done
CODE=$(echo "$LOC" | sed -E 's/.*[?&]code=([^&]*).*/\1/'); STATE=$(echo "$LOC" | sed -E 's/.*[?&]state=([^&]*).*/\1/')
curl -s -b /tmp/arc.cookies -X POST $B/oidc/callback -H 'Content-Type: application/json' -H "Origin: $O" -d "{\"code\":\"$CODE\",\"state\":\"$STATE\"}" | jq -c '{success, user: .user.username, email: .user.email, name: .user.displayName, roles: [.user.roleAssignments[]?.roleId]}'
```

```console
$ sh oidc-login.sh
hop1: 302 -> http://10.89.77.2:18085/dex/auth/mock
hop2: 302 -> http://10.89.77.2:18085/dex/callback
hop3: 303 -> http://10.89.77.2:3552/auth/oidc/callback
{"success":true,"user":"kilgore","email":"kilgore@kilgore.trout","name":"Kilgore Trout","roles":[]}
```

プロバイダーが返したメールアドレスと名前で、ユーザー `kilgore` が作られた。ロールは付いていない。

```console
$ arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="kilgore") | [.username, .email, (.roleAssignments | length)] | @tsv'
kilgore	kilgore@kilgore.trout	0
```

ロールがないユーザーは、何もできない（[「ユーザーと権限」](README.md)）。

## グループからロールを割り当てる

プロバイダーが返したグループの値に、ロールを結びつける。この結びつきを「役割のマッピング」と呼ぶ。システムの下の「認証」の「役割のマッピング」のタブで決める。

CLI の `arcane-cli admin oidc create` は 3.2.1 では 422 で断られた（`body.source` が `manual` か `env` でなければならないという）。CLI が空の `source` を送るためである。API で作る。

```console
$ arcane-cli admin oidc create --claim authors --role role_editor --agent 0 2>&1 | grep -o '"location":"[^"]*"'
"location":"body.source"
$ curl -s -X POST localhost:3552/api/oidc/mappings -H "X-API-Key: $(cat ~/arcane-key)" -H 'Content-Type: application/json' -d '{"claimValue": "authors", "roleId": "role_editor"}' | jq -c '{success, claim: .data.claimValue, role: .data.roleId, source: .data.source}'
{"success":true,"claim":"authors","role":"role_editor","source":"manual"}
```

マッピングはログインのたびに適用される。もう一度ログインすると、`kilgore` に `role_editor` が付く。マッピング自体の `source` が `manual` なのは、手で作ったことを表す。ロールの割り当ての「SOURCE」の列が `oidc` になるのは、プロバイダーのグループから付いたロールだからである。

```console
$ sh oidc-login.sh | tail -1
{"success":true,"user":"kilgore","email":"kilgore@kilgore.trout","name":"Kilgore Trout","roles":["role_editor"]}
$ arcane-cli admin roles assignments $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="kilgore") | .id')

┌─────────────┬────────┬────────┬──────────────────┐
│ ROLE        │ SCOPE  │ SOURCE │ CREATED          │
├─────────────┼────────┼────────┼──────────────────┤
│ role_editor │ global │ oidc   │ 2026-12-10 00:24 │
└─────────────┴────────┴────────┴──────────────────┘
```

マッピングを消して、もう一度ログインすると、付いていたロールは、ログインのときに外れた。

```console
$ arcane-cli admin oidc delete $(arcane-cli admin oidc list --json | jq -r '(if type=="object" then (.data // .) else . end)[0].id') --yes

  ✓ OIDC mapping deleted
$ sh oidc-login.sh | tail -1
{"success":true,"user":"kilgore","email":"kilgore@kilgore.trout","name":"Kilgore Trout","roles":[]}
$ arcane-cli admin roles assignments $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="kilgore") | .id')

  No role assignments for user ccc7e19c-9839-4b6c-9000-f6e4c885f44b
```

ログインのたびに置き換えられるのは、`oidc` の割り当てだけである。`roles assign` で手動で付けた割り当ては、`manual` として別に持たれ、この置き換えでは変わらない（ソースで確かめた）。

マッピングは環境変数でも決められる。`ARCANE_OIDC_ROLE_MAPPINGS` に、JSON の配列を渡す。`environmentId` を入れると、そのエージェントだけに付くロールになる。

```json
[
  {"claimValue": "authors", "roleId": "role_editor"},
  {"claimValue": "ops", "roleId": "role_deployer", "environmentId": "<エージェントの ID>"}
]
```

環境変数で決めたマッピングは、起動のたびに、そのとおりに作り直される。画面と API からは編集も削除もできない（ソースで確かめた）。Arcane は画面で作ったマッピングを作り直さない。

## 設定を決めるときの注意

- `oidcMergeAccounts`（「Link OIDC with Existing Accounts」）を有効にすると、メールアドレスが同じローカルのアカウントに、OIDC のログインを結びつける。プロバイダーが返すメールアドレスを信用できるときに限る。動かして確かめていない
- `authLocalEnabled`（「Local Authentication」）は、画面に「Keep enabled as a fallback.」と書いてある。無効にすると、プロバイダーが止まったときに、ログインできなくなる。無効にするのは、プロバイダーで入れることを確かめてからにする。動かして確かめていない
- ブラウザーのない端末では、`arcane-cli auth login` が、OIDC のデバイス認可でログインする。プロバイダーがデバイス認可のエンドポイントを持っているときに限る。動かして確かめていない
