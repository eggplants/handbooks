# 環境変数の一覧

`docker run -e` に何を渡せるかはソースの `os.Getenv` を数えれば分かる。ARTEX の本体が読む環境変数は 18 個で、そのうち二つは、内部の用とテストの用である。ここに、公式の Compose とスクリプトが読むものを足して、使う場面ごとに並べた。表の「既定」は変数を渡さなかったときの動きである。

## 起動に要るもの

| 変数 | 働き | 既定と注意 |
|---|---|---|
| `ARTEX_PG_DSN` | PostgreSQL の接続文字列。`postgres://ユーザー:パスワード@ホスト/DB?sslmode=disable` の形 | 既定の宛先は、ない。この変数が最優先で、次に `config.json` の `database.dsn`、`database` の各項目の順に探す。どれもなければ、起動に失敗する（ソースのコメントによる） |

## 初回設定

| 変数 | 働き | 既定と注意 |
|---|---|---|
| `ARTEX_ADMIN_PASSWORD` | 管理者のパスワードを、初回設定の画面を経ずに決める。ユーザー名は `ARTEX` | 8 文字以上。パスワードがデータベースにまだないときだけ読まれる。短いと、ログに警告を出して無視し、設定トークンの方式になる。値は `docker inspect` で見えるので、使い捨ての検証環境で使う |
| `ARTEX_SETUP_TOKEN` | 初回設定の画面が求める設定トークンを、この値に決める | 空なら、起動のたびに、乱数のトークンをログに出す。この変数を使うと、値はログに出ない |

画面での決め方は [「初回設定: 管理者のパスワードを決める」](../basics/setup.md)にある。

## LLM への接続

環境変数で渡した設定は画面にプロファイルとして出ない（[「LLM: モデルへの接続を登録する」](../basics/llm.md)）。環境変数は起動のときに一度だけ読まれ、API キーのある有効なプロファイルがあれば、そちらが優先する。

| 変数 | 働き | 既定と注意 |
|---|---|---|
| `ARTEX_LLM_PROVIDER` | 形式。`anthropic`、`openai`、`openai-responses` | 空なら、鍵から決まる。`ANTHROPIC_API_KEY` があれば `anthropic`、なくて `OPENAI_API_KEY` があれば `openai`。どちらの鍵もなければ、環境変数の LLM の設定は作られない。ソースの読みでは、ほかの文字列を渡すと、`anthropic` の形式として扱われる |
| `ANTHROPIC_API_KEY` | `anthropic` の形式の鍵 | なし |
| `OPENAI_API_KEY` | `openai` と `openai-responses` の形式の鍵 | なし。鍵を確かめないサーバーでも、空にしない（[「OpenAI 互換のローカルモデルにつなぐ」](../recipes/local-llm.md)） |
| `ARTEX_LLM_MODEL` | モデルの名前 | 空なら、形式ごとの既定。`anthropic` は `claude-opus-4-8`、`openai` は `gpt-4o`、`openai-responses` は `gpt-5` |
| `ARTEX_LLM_BASE_URL` | エンドポイント | 任意。OpenAI 互換の別のサービスや、手元のモデルに向けるときに使う。OpenAI の形式（`openai`、`openai-responses`）では `/v1` は補われない（`anthropic` は `/v1/messages` を足して呼ぶ） |
| `ARTEX_LLM_PROXY` | LLM への通信だけを通すプロキシ。`http`、`https`、`socks5` | 空なら直接つなぐ。`HTTPS_PROXY` のような標準の変数は見ない |
| `ARTEX_LLM_STREAM` | ストリーミングの切り替え | 既定はストリーミング。`0`、`false`、`off`、`no` のどれかで切る。スタブのように SSE に答えない相手には、切る必要がある（[「モデルなしで画面と流れを確かめる」](../recipes/stub-llm.md)） |

## 表示と通知、そのほか

| 変数 | 働き | 既定と注意 |
|---|---|---|
| `ARTEX_LANG` | 出力の言語の既定。`en`、`ko`、`zh`、`es` | `en`。画面の「Display language」が優先する。サーバーのコンソールのログは、この値だけに従う（`.env.example` のコメントによる） |
| `ARTEX_CORS_ORIGINS` | CORS で許すオリジンを、コンマで区切って書く | 空なら、`http://localhost:5173` と `http://127.0.0.1:5173` だけ。`*` は、すべてを許す（[「アクセスの制限: バインドアドレスと CORS」](../ops/network.md)） |
| `ARTEX_CONFIG` | `config.json` のパス | 空なら、カレントの `config.json`、実行ファイルの隣の `config.json` の順に探す |
| `ARTEX_SKILL_DIR` | スキルのディレクトリ | 空なら、`config.json` の `skill_dir`、なければ実行ファイルの隣の `skills` |
| `ARTEX_BTW_MAX_OUTPUT_TOKENS` | 横からの質問（`/btw`）の出力の上限（トークン） | 256 から 32768 の整数。範囲の外や、数でない値は無視する。ソースの文書によると、既定は 8192 |
| `ARTEX_NOTIFY_ALLOW_LOCAL` | `1` か `true` にすると、通知の宛先に、ローカルとリンクローカルのアドレスを許す | 既定では断る。本書では試していない（[「Notifications: 結果を外へ知らせる」](../extend/notify.md)） |

## 公式の Compose が読むもの

次の変数は ARTEX の本体ではなく、公式の `docker-compose.yml` が読む。`.env` に書く。

公式の `docker-compose.yml` が `artex` のコンテナに渡す環境変数は、`ARTEX_PG_DSN`、`ANTHROPIC_API_KEY`、`OPENAI_API_KEY`、`ARTEX_LLM_PROVIDER`、`ARTEX_LLM_MODEL`、`ARTEX_LLM_BASE_URL`、`ARTEX_LLM_PROXY`、`ARTEX_SETUP_TOKEN`、`ARTEX_ADMIN_PASSWORD`、`ARTEX_CORS_ORIGINS`、`ARTEX_LANG` の 11 個だけである。`ARTEX_LLM_STREAM` や `ARTEX_NOTIFY_ALLOW_LOCAL` のような、ほかの変数を `.env` に書いても、`docker-compose.yml` の `environment:` に足さなければ、ARTEX には届かない。

| 変数 | 働き | 既定と注意 |
|---|---|---|
| `ARTEX_TAG` | 取得するイメージのタグ。`ghcr.io/jiwoochris/artex-global:<タグ>` | `latest`。特定のバージョンに固定するには、`v` で始まるタグを書く |
| `ARTEX_BIND` | 8787 番を公開する、ホスト側のアドレス | `127.0.0.1`。8788 番は、この変数に関係なく `127.0.0.1` である |
| `POSTGRES_USER`、`POSTGRES_DB` | PostgreSQL のコンテナの、ユーザーとデータベースの名前。`ARTEX_PG_DSN` も、これから組み立てられる | どちらも `artex` |
| `POSTGRES_PASSWORD` | PostgreSQL のパスワード | 必須。渡さないと、Compose がエラーで止まる |

## 内部とテストの用

自分では設定しない。

| 変数 | 働き |
|---|---|
| `ARTEX_RESET_NEWPASS` | `reset-password.sh` が、新しいパスワードを SQL に渡すために使う。実行のあいだだけ設定され、終わると外される |
| `ARTEX_SELFUPDATE_SMOKE` | 更新のとき、ARTEX が、新しい実行ファイルを試しに起動する際に付ける。付いた起動は、更新の処理を飛ばす |
| `ARTEX_NOTIFY_BACKGROUND_DISABLED` | 設定すると、通知を配信する裏の処理を起動しない。統合テストのための切り替えである |

## ビルドの変数

`build.sh` が読む。本書ではビルドを動かしていない。

| 変数 | 働き |
|---|---|
| `ARTEX_TARGET_OS`、`ARTEX_TARGET_ARCH` | 単一のターゲットの OS と、CPU の種類 |
| `ARTEX_TARGETS` | 複数のターゲットを、`linux/amd64,windows/amd64` のように並べる |
| `ARTEX_RELEASE` | `1` で、既定の組み合わせ（Linux、macOS の amd64 と arm64、Windows の amd64）をビルドする。`--release` は、これに加えて zip も作る |
| `ARTEX_BUILD_VERSION` | バイナリに埋め込み、zip の名前にも使うバージョン |
| `ARTEX_OUTPUT`、`ARTEX_OUTPUT_DIR` | 出力のパスと、既定の置き場（既定は `dist`） |
| `ARTEX_PACKAGE`、`ARTEX_PACKAGE_DIR` | `1` で、ターゲットごとに zip を作る。zip の置き場 |
| `ARTEX_COMPRESS`、`ARTEX_UPX_ARGS` | UPX の使い方（`off`、`auto`、`required`）と、その引数（既定は `--best --lzma`） |
| `ARTEX_SKIP_FRONTEND`、`ARTEX_SKIP_NPM_CI` | 画面のビルドを省く。`npm ci` を省く |
| `ARTEX_GOSUMDB` | Go のチェックサムのデータベース（既定は `sum.golang.org`） |

## 知っておくこと

- 本体が読むのは 18 個である。ほとんどは起動の用と LLM の接続の用である。
- `ARTEX_ADMIN_PASSWORD` は、パスワードが決まる前の起動でだけ働く。二度目の起動で値を変えても、パスワードは変わらない。変えるには、[「パスワードを忘れたとき」](../ops/password.md)の手順を使う。
- `docker-compose.yml` の `ARTEX_LANG` のコメントは空なら韓国語、と書く。ソースの既定と、`.env.example` の説明と、検証環境の実際の値は、英語だった。
- `ARTEX_CORS_ORIGINS=*` は、内蔵の画面には要らない。別のオリジンに画面を置くときだけ設定する。
- `ARTEX_NOTIFY_ALLOW_LOCAL` は、通知の宛先に、ローカルのアドレスを許す。通知のエラーの文面がこの変数を案内している。
