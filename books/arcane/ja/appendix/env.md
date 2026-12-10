# 環境変数の一覧

マネージャーとエージェントが読む環境変数の一覧である。ソースの定義（`backend/internal/config/config.go`）から書き出した。既定値は何も指定しなかったときの値である。

## 読み込みの規則

- 名前に `_FILE` を付けた変数（`ARCANE_ENCRYPTION_KEY_FILE` など）で、値をファイルから読み込める項目がある。Docker のシークレットを使うときに便利である。ファイルから読める項目には、`_FILE` を付けた名前で読めると書いた。`ARCANE_TLS_CERT_FILE` は証明書のパスを渡す変数で、`_FILE` で値をファイルから読む仕組みとは別のものである。
- 名前が `ARCANE_` で始まらない昔の名前（`PROJECTS_DIRECTORY` や `ANALYTICS_DISABLED` など）は、v3 では読まれない。ただし、`PUID`、`PGID`、`DOCKER_CONFIG`、`HTTP_PROXY`、`TZ` のように広く使われる名前は、今も読まれる。マネージャーは起動のときに見つけて、置き換える名前を示して止まる。`ANALYTICS_DISABLED` と `UPDATE_CHECK_DISABLED` は、真偽が逆になった名前（`ARCANE_ANALYTICS_ENABLED`、`ARCANE_UPDATE_CHECK_ENABLED`）に置き換える。`JWT_SECRET` のように、役目を終えた変数は止まらずに、警告だけを出す。

```console
$ docker run --rm --name legacy-test -e ARCANE_ENCRYPTION_KEY=abcdefghijklmnopqrstuvwxyz0123456789abcd -e ANALYTICS_DISABLED=true -e JWT_SECRET=x ghcr.io/getarcaneapp/manager:v3.2.1 2>&1 | sed -E 's/^[0-9\/]+ [0-9:]+ //' | head -n 3
WARN Retired environment variable is set and no longer used; remove it from your environment env=JWT_SECRET
ERROR Failed to run Arcane error="legacy environment variables are no longer read:\nreplace ANALYTICS_DISABLED=true with ARCANE_ANALYTICS_ENABLED=false"
```

## 設定を環境変数で固定する

画面の Settings で変えられる設定の多くは、環境変数でも決められる。名前は設定のキーを大文字の `SNAKE_CASE` に直して、`ARCANE_` を付けたものである。`projectsDirectory` は `ARCANE_PROJECTS_DIRECTORY`、`analyticsEnabled` は `ARCANE_ANALYTICS_ENABLED` になる。

環境変数で決めた設定は画面と API から変えられなくなる。変えようとすると、`<キー> is set by environment variable <名前> and cannot be changed` と断られる（ソースで確かめた）。`ARCANE_UI_CONFIGURATION_DISABLED=true` を指定すると、すべての設定が読み取り専用になる。

## マネージャー

- `ARCANE_APP_URL`（既定は空。空のときは、`http://localhost:` にポート番号を付けた URL として扱う）: マネージャーの、外から見える URL（プロキシの後ろなら、プロキシの URL）。エージェントの登録トークンに埋め込まれる（[「別のホストを管理する」](../agents/README.md)）。OIDC のリダイレクト URI はリクエストのヘッダーから決まらないときだけ、この値を使う（[「OIDC でシングルサインオンにする」](../access/oidc.md)）
- `ARCANE_PORT`（既定 `3552`）: 画面、API、エージェントの接続を受けるポート
- `ARCANE_LISTEN`（既定は空）: 待ち受けるアドレス。空のときは、すべての IP アドレスで待ち受ける。`127.0.0.1` のようなループバックの IP を指定し、`ARCANE_TRUSTED_PROXIES` が空なら、ループバックのプロキシからの `X-Forwarded-*` を信頼する
- `ARCANE_TRUSTED_PROXIES`（既定は空）: `X-Forwarded-For` を信頼するプロキシの CIDR を、カンマ区切りで並べる。空のときは、接続元の IP を直接使う（`ARCANE_LISTEN` がループバックのときを除く）
- `ARCANE_TLS_ENABLED`（既定 `false`）: マネージャー自身が HTTPS を受ける。`ARCANE_TLS_CERT_FILE` と `ARCANE_TLS_KEY_FILE` の両方が要る
- `ARCANE_TLS_CERT_FILE`、`ARCANE_TLS_KEY_FILE`（既定は空）: サーバー証明書と秘密鍵のパス
- `ARCANE_ENVIRONMENT`（既定 `production`）: `production`、`development`、`test`
- `ARCANE_ENCRYPTION_KEY`（既定は空）: 保存する秘密の値を暗号化する鍵。本番では、32 文字以上のパスフレーズか、`hex:` または `base64:` で始まる 32 バイトの鍵が要る（[「Arcane の導入」](../intro/install.md)）。`_FILE` を付けた名前で、ファイルから読める。
- `ARCANE_DATABASE_URL`（既定は `data/arcane.db` の SQLite）: データベースの URL。Postgres を指定できる（[「Arcane の導入」](../intro/install.md)）。`_FILE` を付けた名前で、ファイルから読める。
- `ARCANE_DEFAULT_ADMIN_USERNAME`（既定 `arcane`）: 最初の管理者のユーザー名
- `ARCANE_DEFAULT_ADMIN_PASSWORD`（既定は空）: 最初の管理者のパスワード。最初の起動のときだけ効く（[「初回ログインと管理者パスワード」](../intro/first-login.md)）。`_FILE` を付けた名前で、ファイルから読める。
- `ARCANE_DEFAULT_ADMIN_DISABLED`（既定 `false`）: 最初の管理者を作らない
- `ARCANE_ADMIN_STATIC_API_KEY`（既定は空）: 管理者に結びつく固定の API キー（[「API キーで自動化する」](../access/api-keys.md)）。`_FILE` を付けた名前で、ファイルから読める。
- `ARCANE_OIDC_ROLE_MAPPINGS`（既定は空）: OIDC のクレームとロールの対応（[「OIDC でシングルサインオンにする」](../access/oidc.md)）。`_FILE` を付けた名前で、ファイルから読める。
- `ARCANE_JWT_REFRESH_EXPIRY`（既定 `168h`）: ログインの更新トークンの有効期間
- `ARCANE_ALLOW_CLI_PASSWORD_RESET`（既定 `false`）: サーバーのコマンドでの、管理者のパスワードの再設定を許す（[「管理者のパスワードを忘れたとき」](../access/recovery.md)）
- `ARCANE_ALLOW_CLI_MFA_RESET`（既定 `false`）: サーバーのコマンドでの、パスキーの多要素認証の解除を許す
- `ARCANE_UI_CONFIGURATION_DISABLED`（既定 `false`）: Settings の変更を禁止する
- `ARCANE_LOCAL_DOCKER_ENABLED`（既定 `true`）: `false` にすると、マネージャーのホストの Docker を管理しない。エージェントでは使えない
- `ARCANE_ALLOW_DOWNGRADE`（既定 `false`）: データベースのスキーマが起動するマネージャーより新しいときも、起動を許す。使う前に、データベースのバックアップを取る（[「Arcane を更新する」](../ops/upgrade.md)）
- `ARCANE_UPGRADE_KEEP_CONTAINER`（既定 `false`）: 自己更新で使う更新用のコンテナを、終わったあとも残す
- `ARCANE_BACKUP_VOLUME_NAME`（既定 `arcane-backups`）: `/backups` をマウントしていないときの、バックアップ用ボリュームの名前（[「バックアップの保存先とリカバリーキー」](../backups/README.md)）
- `ARCANE_GIT_WORK_DIR`（既定 `data/git`）: Git 同期がリポジトリを取得する作業ディレクトリ
- `ARCANE_LOG_LEVEL`（既定 `info`）: ログの詳しさ
- `ARCANE_LOG_JSON`（既定 `false`）: ログを JSON で出す
- `ARCANE_FILE_PERM`、`ARCANE_DIR_PERM`（既定 `0644`、`0755`）: Arcane が作るファイルとディレクトリの権限
- `ARCANE_ACTOR_PORT`（既定 `3551`）: 内部の通信に使うポート。何の通信かは確かめていない
- `ARCANE_APNS_RELAY_URL`（既定 `https://apns.getarcane.app`）: Apple のプッシュ通知（APNs）を、中継するサーバーの URL。設定の `apnsEnabled` が有効なときだけ使われる。動かして確かめていない
- `ARCANE_APNS_KEY_ALGORITHM`（既定 `ed25519`）: 中継サーバーへの要求に署名する鍵の方式。鍵は最初に使うときに作られ、暗号化して保存される
- `ARCANE_IN_CONTAINER`（既定 `false`）: コンテナの中で動いていることを明示する
- `PUID`、`PGID`（既定は空。指定しないときは `65532` で動く）: マネージャーが動くユーザー ID とグループ ID。プロジェクトのファイルの持ち主になる（[「Arcane の導入」](../intro/install.md)）
- `DOCKER_CONFIG`（既定は空）: Docker の設定を置くディレクトリ
- `HTTP_PROXY`、`HTTPS_PROXY`、`NO_PROXY`（既定は空）: 脆弱性のスキャンのコンテナに、そのまま渡される（ソースで確かめた）。マネージャー自身の通信に効くかは、確かめていない
- `TZ`（既定 `Local`）: タイムゾーン

## エージェント

- `ARCANE_AGENT`（既定 `false`）: エージェントとして動く
- `ARCANE_AGENT_TOKEN`（既定は空）: マネージャーが発行した登録トークン。`_FILE` を付けた名前で、ファイルから読める。
- `ARCANE_AGENT_TRANSPORT`（既定 `auto`）: マネージャーとの接続の方式。`auto` は gRPC を優先し、使えなければ websocket にする。`grpc` と `websocket` はどちらかに固定する
- `ARCANE_AGENT_RECONNECT_INTERVAL`（既定 `5`）: 切れたあとに、つなぎ直すまでの秒数
- `ARCANE_AGENT_MTLS_MODE`（既定 `disabled`）: 相互 TLS の使い方。`disabled`、`optional`、`required`
- `ARCANE_AGENT_MTLS_CA_FILE`、`ARCANE_AGENT_MTLS_CERT_FILE`、`ARCANE_AGENT_MTLS_KEY_FILE`（既定は空）: 相互 TLS の CA、クライアント証明書、秘密鍵のパス
- `ARCANE_AGENT_MTLS_SERVER_NAME`、`ARCANE_AGENT_MTLS_ASSETS_DIR`（既定は空）: 相互 TLS で確かめるサーバー名と、証明書類を置くディレクトリ
- `ARCANE_MANAGER_API_URL`（既定は空）: マネージャーの URL。非推奨で、登録トークンが URL を持つようになったので、不要になった

`ARCANE_AGENT_MTLS_*` の相互 TLS はこの本では動かして確かめていない。証明書類は `arcane-cli generate mtls` で作れる（[「CLI で操作する」](../cli/README.md)）。
