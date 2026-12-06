# `-o` / `-r`: 一致した部分を取り出して置き換える

出力の行から、一致した部分だけが必要なことがある。`-o`（`--only-matching`）は、一致した部分だけを出力する。

```console
$ rg -o 'timeout = \d+' acme.toml
7:timeout = 120
11:timeout = 60
15:timeout = 300
```

## `-r`: 置換して出力する

`-r`（`--replace`）は、一致した部分を、指定した文字列に置き換えて出力する。

```console
$ rg -r 'T' 'timeout' acme.toml
7:T = 120
11:T = 60
15:T = 300
```

**`-r` は、再帰（recursive）を表すオプションではない。** `rg` は初期設定で再帰的に検索するので、`-r` の出番はない。`rg -rn PATTERN` と書くと、一致した部分が `n` に置き換わる。行番号がほしいなら `rg -n PATTERN` と書く。

置換が及ぶのは、行のうち一致した部分だけである。行全体を置き換えたいときは、パターンに行全体を含める。

```console
$ rg -r 'TASK' '^.*task.*$' src/acme/tasks.py
11:TASK
17:TASK
20:TASK
25:TASK
27:TASK
```

`-o` を付けると、置換した部分だけを出力する。

```console
$ rg -o -r 'TASK' 'task' src/acme/tasks.py | head -3
TASK
TASK
TASK
```

## グループを使う

パターンのグループで取り出した部分は、置換の文字列に `$1`、`$2` のように書いて使える。`$0` は、一致した全体を表す。

```console
$ rg -r '$1' 'timeout = (\d+)' acme.toml
7:120
11:60
15:300
```

グループに名前を付けると、`$name` の形で参照できる。

```console
$ rg -o -r '$v:$k' '(?P<k>\w+) = (?P<v>\d+)' acme.toml
3:8080:port
7:120:timeout
11:60:timeout
15:300:timeout
```

`$1a` は、グループ 1 のあとに `a` が続くのではなく、`1a` という名前のグループとして読まれる。そのようなグループはないので、空の文字列に置き換わる。後ろに文字が続くときは `${1}a` と書く。

```console
$ rg -r '$1a' '(t)ime' src/acme/utils.py
1:import 
18:            .sleep(delay)
$ rg -r '${1}a' '(t)ime' src/acme/utils.py
1:import ta
18:            ta.sleep(delay)
```

`$` そのものを出力するには `$$` と書く。

## ファイルは書き換わらない

**`-r` が変えるのは出力だけで、ファイルの中身は書き換わらない。** `rg` には、ファイルを書き換える機能がない。ファイルを書き換えるには、`rg` で対象のファイルを絞り、`sed` などに渡す（[「`xargs` と `sed` で一括置換する」](../recipes/replace-files.md)）。

## `--passthru`: 一致しない行も出力する

`--passthru` を付けると、一致しない行も含めて、入力のすべての行を出力する。`-r` と組み合わせると、ファイル全体を、置換を反映した形で出力できる。

```console
$ rg --passthru -r 'TIMEOUT' 'timeout' acme.toml
1-[server]
2-host = "127.0.0.1"
3-port = 8080
4-
5-[tasks.build]
6-cmd = "make build"
7:TIMEOUT = 120
8-
9-[tasks.test]
10-cmd = "pytest -q"
11:TIMEOUT = 60
12-
13-[tasks.deploy]
14-cmd = "bin/acme-deploy production"
15:TIMEOUT = 300
```
