# `_.file` / `_.path` / `_.source`: ファイルやスクリプトから読む

環境変数の値は、`mise.toml` に直接書けるものばかりではない。データベースの接続先は人によって違うので `.env` に置きたい。プロジェクトの `bin` ディレクトリを `PATH` に足したい。値をコマンドで計算したい。こうした要求には `[env]` の中の `_` で始まるキーを使う。mise はこれをディレクティブと呼んでいる。

```toml
[tools]
node = "24"

[env]
NODE_ENV = "development"
_.file = ".env"
_.path = ["bin", "node_modules/.bin"]
_.source = "scripts/env.sh"
```

`_` という名前になっているのは、環境変数の名前と区別するためである。相対パスはどのディレクティブでも、プロジェクトのルート（`mise.toml` のあるディレクトリ）から解決される。

## `_.file`: ファイルから変数を読む

`_.file` は、ファイルに書かれた変数を読み込む。

```console
$ cat .env
DATABASE_URL=postgres://localhost/hello
API_BASE=https://api.example.com
```

拡張子で形式が決まる。`.json`、`.yaml`、`.toml` は、最上位のキーが変数になる。それ以外の名前は、`名前=値` の行が並ぶ dotenv 形式として読まれる。

指定したファイルがなくても、エラーにはならない。`.env` を Git の管理から外しておき、置いた人の環境でだけ読まれる、という使い方ができる。パスには `.env.*` のようなグロブも書ける。複数のファイルを読むときは、配列にする。

```toml
[env]
_.file = [".env", ".env.local"]
```

## `_.path`: `PATH` にディレクトリを足す

`_.path` は、ディレクトリを `PATH` の先頭に足す。プロジェクトの `bin` に置いたスクリプトや、`node_modules/.bin` のコマンドを、名前だけで呼べるようになる。

```console
$ mise exec -- hi
hello from bin/hi
```

**`PATH` を変えるには、`[env]` に `PATH = "..."` と書くのではなく、`_.path` を使う。** `PATH` というキーは `mise exec` でも、アクティベーションしたシェルでも無視される。mise はディレクトリを出たときに元に戻せるよう、自分が足した `PATH` の要素を管理しているためである。

`_.path` のディレクトリはツールのディレクトリより前に置かれる。ツールより後ろに置きたいときは、`{ path = "bin", position = "append" }` と書く。

## `_.source`: スクリプトを実行して変数を得る

`_.source` は、bash のスクリプトを `source` したのと同じように実行し、そこで `export` された変数を取り込む。

```console
$ cat scripts/env.sh
export BUILD_ID="local-$(git rev-parse --short HEAD 2>/dev/null || echo nogit)"
```

スクリプトは、mise が環境を計算するたびに実行される。アクティベーションしたシェルでは、プロンプトのたびに実行されうるので、時間のかかる処理や、何度も実行すると困る処理は書かない。

## 結果を確かめる

三つのディレクティブを書いた状態で、`mise env` を実行する。

```console
$ mise env
export API_BASE='https://api.example.com'
export BUILD_ID=local-nogit
export DATABASE_URL='postgres://localhost/hello'
export NODE_ENV=development
export PATH='/home/alice/src/hello/bin:/home/alice/src/hello/node_modules/.bin:/home/alice/.local/share/mise/installs/node/24/bin:/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin'
```

`.env` の二つの変数、スクリプトが計算した `BUILD_ID`、`PATH` の先頭の二つのディレクトリが反映されている。

それぞれの値がどこから来たかは、`mise set` で分かる。

```console
$ mise set
NODE_ENV      development                ~/src/hello/mise.toml
DATABASE_URL  postgres://localhost/hello ~/src/hello/.env
API_BASE      https://api.example.com    ~/src/hello/.env
BUILD_ID      local-nogit                ~/src/hello/scripts/env.sh
```

## 評価の順番

ディレクティブは書いた順に評価される。`_.source` のスクリプトが設定した変数を、そのあとに書いた `_.path` で使う、といったことができる。

一つの `[env]` テーブルには同じキーを二度書けない。`_.source` を二か所で使いたいときや、スクリプトの結果を使った変数を、さらに別のスクリプトに渡したいときは、`[env]` の代わりに `[[env]]` を並べる。

```toml
[[env]]
_.source = "scripts/base.sh"

[[env]]
APP_URL = "https://{{ env.APP_HOST }}"
_.source = "scripts/urls.sh"
```

`[[env]]` のまとまりは上から順に評価される。二つめのまとまりは、`scripts/base.sh` が `export` した `APP_HOST` を使っている。一つのファイルの中で、`[env]` と `[[env]]` を混ぜることはできない。

## ディレクティブの選択肢

三つのディレクティブはパスの代わりに、選択肢を付けたテーブルも受け取る。

| 選択肢 | 使えるディレクティブ | 意味 |
|---|---|---|
| `tools = true` | `_.file`、`_.path`、`_.source` | ツールを読み込んだあとで評価する。ツールが設定する変数を使える |
| `redact = true` | `_.file`、`_.source` | 読み込んだ値をすべて、秘密の値として扱う |
| `find_up = true` | `_.file` | プロジェクトのルートから親ディレクトリへたどって、ファイルを探す |
| `position = "append"` | `_.path` | ツールのディレクトリより後ろに足す |

`redact` は、次の[「値の書き方: テンプレート、必須の変数、秘密の値」](values.md)で説明する。
