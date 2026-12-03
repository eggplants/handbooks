# `mise trust`: 設定ファイルを信頼する

知らないリポジトリをクローンして `cd` しただけで、何かが実行されるとしたら困る。`mise.toml` は設定ファイルだが、できることはスクリプトに近い。`[env]` の `_.source` はシェルスクリプトを実行し、テンプレートの `exec()` はコマンドを実行し、`_.path` は `PATH` を書き換える。アクティベーションしたシェルは、ディレクトリを移るたびに設定を読むので、何もしなければ、`cd` が実行の引き金になる。

そこで mise はコードを実行しうる設定ファイルを、信頼されるまで読み込まない。

## 信頼されていない設定

クローンしてきたリポジトリに、次の `mise.toml` があるとする。

```console
$ cat mise.toml
[tools]
jq = "1.8"

[env]
API_BASE = "https://api.example.com"
```

端末のない場所で mise を実行すると、エラーになる。

```console
$ mise env
mise ERROR error parsing config file: ~/src/cloned/mise.toml
mise ERROR Config files in ~/src/cloned/mise.toml are not trusted.
Trust them with `mise trust`. See https://mise.jdx.dev/cli/trust.html for more information.
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

端末では同じ場面で `mise config files in <ディレクトリ> are not trusted. Trust them?` と尋ねられ、Yes、No、All から選ぶ。No を選ぶと、そのディレクトリは無視するものとして記録され、`mise trust` を実行するまで、尋ねられずに飛ばされる。

アクティベーションしたシェルは、尋ねない。警告を出して、その設定を飛ばす。

```console
$ cd ~/src/cloned
mise WARN ~/src/cloned/mise.toml is not trusted, run `mise trust` to enable it
$ echo "API_BASE=[$API_BASE]"
API_BASE=[]
```

## `mise trust`: 中身を読んでから信頼する

設定ファイルと、そこから呼ばれるタスクやスクリプトを読み、問題がなければ `mise trust` を実行する。

```console
$ mise trust
mise trusted ~/src/cloned
$ echo "API_BASE=[$API_BASE]"
API_BASE=[https://api.example.com]
```

信頼は、ファイルではなく、設定のあるディレクトリに対して記録される。同じディレクトリの `mise.local.toml` なども、まとめて信頼される。状態は `--show` で確かめられる。

```console
$ mise trust --show
~/src/cloned: trusted
```

取り消すには `mise untrust` を使う。

```console
$ mise untrust
mise untrusted ~/src/cloned
```

## 信頼がいらない設定

すべての `mise.toml` に信頼が要るわけではない。テンプレートの構文を含まず、次のものだけが書かれたファイルは、信頼なしで読み込まれる。

- `min_version`
- 値がバージョンの文字列（かその配列）だけの `[tools]`
- `[tasks]`

さきほどの `mise.toml` から `[env]` を消し、タスクを足してみる。

```console
$ cat mise.toml
[tools]
jq = "1.8"

[tasks.hi]
run = "echo hi"
$ mise ls --current
jq    1.8.2    ~/src/cloned/mise.toml      1.8
node  26.13.1  ~/.config/mise/config.toml  lts
$ mise tasks ls
hi
```

信頼していない状態でも、ツールとタスクは読み込まれている。タスクが信頼なしで読み込まれるのは、読み込むだけでは何も実行されないからである。タスクは実行すると決めたときにだけ動く。

これ以外のもの（`[env]`、`[settings]`、`[hooks]`、選択肢の付いたツールの指定など）が一つでもあれば、そのファイルには信頼が要る。

## 実行するコマンドは、暗黙に信頼する

**`mise install`、`mise exec`、`mise run` は、読み込んだ設定を、尋ねずに信頼する。** これらを実行することが、そのプロジェクトのコードを動かすという判断そのものだからである。知らないリポジトリではこれらを実行する前に、`mise.toml` とタスクの中身を読む。

`mise use` や `mise set` で自分が書いたファイルも、書いた時点で信頼される。[「基本的な使い方」](../basics/README.md)の章で、一度も `mise trust` を実行せずに済んだのは、この二つの規則による。

CI では、すべての設定が信頼されたものとして扱われる。mise は環境変数 `CI` などから、CI で動いていることを判断する。

## 場所で信頼する

自分の作業ディレクトリの下にあるプロジェクトを、まとめて信頼しておきたいときは、グローバル設定の `trusted_config_paths` に書く。

```toml
# ~/.config/mise/config.toml に書く
[settings]
trusted_config_paths = ["~/src/work"]
```

この設定はグローバル設定でだけ有効である。プロジェクトの `mise.toml` に書いても無視される。リポジトリが、自分で自分を信頼させることはできない。

## より厳しくする

信頼がいらない設定の例外をなくし、グローバル設定以外のすべての設定ファイルに信頼を求めるのが、パラノイドモード（`paranoid` の設定）である。反対に、`MISE_SAFE=1` を設定するセーフモードでは、プロジェクトの `[env]` や `[settings]` が無視され、`_.source` は実行されなくなる。信頼するかどうかを決める前に、知らないリポジトリの中を見て回るときに使える。
