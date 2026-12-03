# 環境変数

環境変数は、設定する場所が多すぎる。シェルの設定ファイル、`.env`、CI の設定画面、起動スクリプトの先頭。同じ変数があちこちで設定され、いま動いているプログラムがどの値を見ているのかが、分からなくなる。

mise の `[env]` はプロジェクトの環境変数を `mise.toml` に集め、どの入り口から実行しても同じ値が渡るようにする。

## `[env]` の変数が渡る場所

| 実行のしかた | `[env]` が渡るか |
|---|---|
| `mise exec -- <コマンド>` | 渡る |
| `mise run <タスク>` | 渡る。タスクが自分の `env` を持っていれば、それも足される |
| アクティベーションしたシェル | 渡る。ディレクトリを移るたびに更新される |
| shim | shim が起動したプログラムに渡る |

[「`mise set`: 環境変数を設定に書く」](../basics/set.md)で作った `NODE_ENV = "development"` で確かめる。

```console
$ mise exec -- sh -c 'echo $NODE_ENV'
development
```

## 設定ファイルの値は、元の環境より強い

**`[env]` に書いた値は、mise を起動した環境に同じ名前の変数があっても、それを置き換える。**

```console
$ NODE_ENV=production mise exec -- sh -c 'echo $NODE_ENV'
development
```

コマンドの前に `NODE_ENV=production` と書いても、`[env]` の `development` が使われる。「外から渡されたらそれを使い、なければこの値にする」としたいときは、値を `default` にする。

## 既定値と、変数を消す指定

```toml
[tools]
node = "24"

[env]
NODE_ENV = "development"
PORT = { default = "3000" }
NO_COLOR = false
```

`PORT` は既定値で、すでに空でない値が設定されていれば、そちらが残る。

```console
$ mise exec -- sh -c 'echo "port=$PORT no_color=[$NO_COLOR]"'
port=3000 no_color=[]
$ PORT=8080 mise exec -- sh -c 'echo "port=$PORT"'
port=8080
```

値を `false` にすると、その変数は消される。上の `NO_COLOR` はシェルやグローバル設定で設定されていても、このプロジェクトでは未設定になる。

## `mise env`: 結果を確かめる

`mise env` は、mise が設定する変数をすべて出力する。

```console
$ mise env
unset NO_COLOR
export NODE_ENV=development
export PATH='/home/alice/.local/share/mise/installs/node/24/bin:/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin'
export PORT=3000
```

出力はシェルの文になっているので、`eval "$(mise env)"` とすれば、いまのシェルに一度だけ反映できる。ほかのプログラムに渡すときは、`--json` や `--dotenv` で形式を変える。

```console
$ mise env --dotenv
NODE_ENV=development
PORT=3000
```

`--dotenv` の出力には `PATH` が含まれない。Docker の `--env-file` のように、`.env` 形式のファイルを受け取るツールへ変数を渡すのに使える。

## どのファイルの値が使われるか

同じ変数が複数の設定ファイルにあるときは、カレントディレクトリに近いファイル、同じディレクトリなら `mise.local.toml` のような上書き用のファイルが優先される。グローバル設定がいちばん弱い。順番の全体は[「設定ファイルの重なり方」](../config/README.md)で説明する。

一つのファイルの中では、`[env]` は上から順に評価される。あとの行は前の行で設定した値を参照できる。

## `MISE_` で始まる変数は `[env]` に書かない

`MISE_DATA_DIR` のような、mise 自身のふるまいを変える変数は、`[env]` に書いても効かない。mise は起動した時点でこれらを読み終えていて、`[env]` を読むのはそのあとだからである。シェルの設定や CI の環境変数として設定するか、`[settings]` に書く。
