# 値の書き方: テンプレート、必須の変数、秘密の値

`mise.toml` に `LOG_DIR = "/home/alice/src/hello/log"` と書いてコミットすると、alice 以外の人の環境では動かない。値にはマシンによって変わる部分と、プロジェクトで決まっている部分が混ざっている。変わる部分を式で書けるようにするのがテンプレートである。

```toml
[tools]
node = "24"

[env]
APP_ROOT = "{{config_root}}"
LOG_DIR = "{{env.APP_ROOT}}/log"
CACHE_DIR = "${XDG_CACHE_HOME:-$HOME/.cache}/hello"
NODE_MAJOR = { value = "{{ tools.node.version | split(pat='.') | first }}", tools = true }
DATABASE_URL = { required = "Set DATABASE_URL in mise.local.toml" }
API_TOKEN = { value = "s3cret-token", redact = true }

[tasks.show]
run = 'echo "token=$API_TOKEN node=$NODE_MAJOR"'
```

以下、この設定を上の行から順に見ていく。

## テンプレート

`[env]` の値は Tera というテンプレートエンジンで処理される。二重の波括弧で囲んだ部分が式になる。

上の設定の `APP_ROOT` に使った `config_root` はプロジェクトのルートを表す変数である。`LOG_DIR` の `env.APP_ROOT` は環境変数 `APP_ROOT` を読んでいる。`[env]` は上から順に評価されるので、直前の行で設定した値を使える。

よく使う変数と関数には、次のものがある。

```text
{{ config_root }}          設定ファイルのあるプロジェクトのルート
{{ cwd }}                  mise を実行したディレクトリ
{{ env.HOME }}             環境変数
{{ os() }}                 OS の名前（linux、macos、windows）
{{ arch() }}               CPU の種類
{{ exec(command="...") }}  コマンドを実行した結果
```

## シェルと同じ形の展開

`CACHE_DIR` の行はシェルと同じ `$VAR` の形で書いている。

| 書き方 | 結果 |
|---|---|
| `$VAR`、`${VAR}` | `VAR` の値 |
| `${VAR:-default}` | `VAR` が未設定か空なら `default` |
| `${VAR-default}` | `VAR` が未設定なら `default`。空のときは空のまま |
| `$$` | `$` という文字 |

この展開はテンプレートを処理したあとに行われる。定義されていない変数を既定値なしで参照すると、書いたままの文字列が残り、警告が出る。

## `tools = true`: ツールの情報を使う

mise はツールを読み込む前に `[env]` を評価する。ツールのインストールに影響する変数（ビルドのための `CFLAGS` など）を、`[env]` で設定できるようにするためである。そのため、ふつうの値からはツールの情報を参照できない。

`tools = true` を付けた変数はツールを読み込んだあとで評価される。`NODE_MAJOR` の行は `tools.node.version`（`24.22.3`）を `.` で分けて、先頭を取り出している。

## `required`: 設定されていなければ止める

`DATABASE_URL` は、このファイルでは値を決めていない。`required` は、「この変数は、ほかの誰かが設定しなければならない」という宣言である。設定されていなければ、mise はエラーで止まる。

```console
$ mise env
mise ERROR Required environment variable 'DATABASE_URL' is not defined. It must be set before mise runs or in a later config file. (Required in: ~/src/hello/mise.toml)
Help: Set DATABASE_URL in mise.local.toml
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

`required` に渡した文字列が `Help:` として表示されている。文字列の代わりに `true` を書いてもよい。

値を設定する場所は mise を起動する環境、`mise.local.toml`、親ディレクトリやグローバルの設定、`_.file` で読む `.env` のどれでもよい。ここでは、`mise.local.toml` に書く。

```console
$ cat mise.local.toml
[env]
DATABASE_URL = "postgres://localhost/hello"
$ mise env
export API_TOKEN=s3cret-token
export APP_ROOT=/home/alice/src/hello
export CACHE_DIR=/home/alice/.cache/hello
export DATABASE_URL='postgres://localhost/hello'
export LOG_DIR=/home/alice/src/hello/log
export NODE_MAJOR=24
export PATH='/home/alice/.local/share/mise/installs/node/24/bin:/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin'
```

テンプレート、シェルの形の展開、ツールの情報が、それぞれ値になっている。

`mise exec`、`mise run`、`mise env` はエラーで止まるが、アクティベーションしたシェルは、警告を出すだけで動き続ける。変数が足りないだけでプロンプトが使えなくなるのを避けるためである。

## `redact`: 出力から隠す

`redact = true` を付けた変数は秘密の値として扱われ、タスクの出力の中では伏せ字になる。

```console
$ mise run show
[show] $ echo "token=$API_TOKEN node=$NODE_MAJOR"
token=[redacted] node=24
```

タスクには本当の値が渡っているが、mise が出力を表示するときに置き換えている。CI のログに値が残るのを防げる。

**`redact` は表示を隠すだけで、値を暗号化するわけではない。** `mise.toml` には平文で書かれており、`mise env` や `mise set API_TOKEN` は本当の値を表示する。上の例の `API_TOKEN` は説明のための書き方で、実際の秘密の値を `mise.toml` に書いてコミットするわけにはいかない。

## 秘密の値を置く場所

秘密の値をリポジトリに入れない方法は、段階に分けて考えるとよい。

1. Git の管理から外したファイルに置く。`mise.local.toml` か、`_.file` で読む `.env` に書き、`.gitignore` に足す。`mise.toml` には `required` で宣言だけを書いておけば、置き忘れたときにエラーで気づける。`_.file = { path = ".env", redact = true }` とすれば、読み込んだ値がすべて伏せ字の対象になる。
2. 暗号化してコミットする。mise は SOPS で暗号化した JSON、YAML、TOML のファイルを、`_.file` で読み込むときに復号できる。復号の鍵は `MISE_SOPS_AGE_KEY` などの環境変数で渡す。
3. 秘密管理のサービスから取得する。公式のドキュメントには、同じ作者による fnox というツールと組み合わせる方法が載っている。

本書では一番目だけを使う。二番目と三番目は、公式ドキュメントの Secrets の章（<https://mise.jdx.dev/environments/secrets/>）を参照してほしい。
