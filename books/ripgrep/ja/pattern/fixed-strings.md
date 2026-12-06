# `-F`: 文字列として探す

`[tasks.build]` という文字列を、設定ファイルから探したい。そのまま渡すと、`[` と `]` は文字クラスの記号として読まれて、`t`、`a`、`s`、`k`、`.`、`b`、`u`、`i`、`l`、`d` のどれかを含む行がすべて一致してしまう。

```console
$ rg '[tasks.build]' acme.toml
1:[server]
2:host = "127.0.0.1"
3:port = 8080
5:[tasks.build]
6:cmd = "make build"
7:timeout = 120
9:[tasks.test]
10:cmd = "pytest -q"
11:timeout = 60
13:[tasks.deploy]
14:cmd = "bin/acme-deploy production"
15:timeout = 300
```

`-F`（`--fixed-strings`）を付けると、パターンを、正規表現の記号を解釈しない文字列として探す。

```console
$ rg -F '[tasks.build]' acme.toml
5:[tasks.build]
```

`.`、`*`、`(`、`[`、`$` のような記号を含む文字列を探すとき、一つ一つにバックスラッシュを付ける代わりに、`-F` を付ければ済む。`-F` は `-e` や `-f` と組み合わせられ、渡したパターンのすべてを文字列として扱う。

```console
$ rg -F -e 'load_config(' -e 'get_timeout(' src/acme/tasks.py
12:    config = config or load_config()
13:    timeout = get_timeout(config, name)
26:    config = config or load_config()
```

`-F` を付けても、`-i`（大文字と小文字を区別しない）、`-w`（単語として）、`-x`（行全体）は使える。ただし、文字列として扱うのはパターンだけで、`-F` を付けた検索でも、ファイルの絞り込みや出力の形は変わらない。
