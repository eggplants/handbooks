# `--` / `-` / `--help`: 引数の読み方

`rm -rf` のオプションが順番を入れ替えても同じように効く。多くの人が当然だと思っているこの動作は、coreutils が C ライブラリの `getopt_long` というオプション解析の関数で引数を読んでいるから成り立つ。

## オプションの形と読み順

オプションには `-r` のような短い形と、`--recursive` のような長い形がある。短い形は `-rf` のようにまとめて書ける。長い形は、他のオプションと区別がつく長さまで縮められる。

```console
$ rm --verb f
removed 'f'
$ rm --v nosuch
rm: option '--v' is ambiguous; possibilities: '--verbose' '--version'
Try 'rm --help' for more information.
```

`--verb` は `--verbose` と解釈されて動く。`--v` は `--verbose` と `--version` のどちらにもなりうるので、エラーになる。

GNU のコマンドはオプションをファイル名より後ろに書いても読む。

```console
$ rm a.txt -v
removed 'a.txt'
```

**`POSIXLY_CORRECT` という環境変数を設定すると、この読み方が変わる。** 最初のファイル名より後ろの引数はすべてファイル名として扱われる。

```console
$ POSIXLY_CORRECT=1 rm -v c.txt -f; ls
removed 'c.txt'
rm: cannot remove '-f': No such file or directory
b.txt
```

`-f` というファイルを消そうとして失敗している。スクリプトを書くときに、オプションをファイル名より前に置く習慣をつけておくと、この違いに困らない。

## `--`: オプションの終わり

`-` で始まる名前のファイルは、そのままではオプションと読まれる。`--` を置くと、以降はファイル名として扱われる。パスの前に `./` を付けても、同じ結果になる。

```console
$ cat -n
$ cat -- -n
y
$ cat ./-n
y
```

最初の例の `cat -n` は`-n` を行番号を付けるオプションと読み、ファイルがないので標準入力を待つ。ここでは入力を渡していないので、何も出ない。

## `-`: 標準入力

引数に `-` だけを書くと、標準入力を意味するコマンドが多い。`cat` では、ファイルと標準入力を混ぜて並べられる。

```console
$ echo hi | cat n.txt - n.txt
one
two
hi
one
two
```

## `--help` / `--version`: 使い方とバージョンを出す

ほとんどのコマンドに `--help` と `--version` がある。`echo` と `test` は`bash` の組み込みコマンドとしても存在する。組み込みが優先されるので、シェルでふつうに `echo --version` と打っても、実行ファイルの `echo` は動かない。

```console
$ type -a echo
echo is /usr/local/bin/echo
echo is /usr/bin/echo
echo is /bin/echo
```

ここでは、組み込みを無効にしてあるので、実行ファイルのパスが出ている。`bash` で実行ファイルを呼ぶには、`/usr/bin/echo --version` のようにパスを付けるか、`env echo --version` と書く。

## uutils では

オプションの解析は `clap` という Rust のライブラリが行うので、エラーの出方が変わる。GNU は 1 行のメッセージを出すが、uutils は使い方まで含めた複数行のメッセージを出す。もう一つ、メッセージの引用符も違う。UTF-8 のロケールでは、GNU は ‘…’ で、uutils は '…' でファイル名を囲む。

```console
$ rm --v nosuch
error: unexpected argument '--v' found

tip: a similar argument exists: '--version'

Usage: rm [OPTION]... FILE...

For more information, try '--help'.
$ sort --foo
error: unexpected argument '--foo' found

  tip: to pass '--foo' as a value, use '-- --foo'

Usage: sort [OPTION]... [FILE]...

For more information, try '--help'.
$ ls --color=bogus
error: invalid value 'bogus' for '--color[=<color>]'

  [possible values: always, auto, never]

For more information, try '--help'.
```

`POSIXLY_CORRECT` は無視される。`-f` が後ろにあってもオプションとして読まれている。

```console
$ POSIXLY_CORRECT=1 rm -v d.txt -f; ls
removed 'd.txt'
-n
a.txt
b.txt
n.txt
```

`--help` と `--version` の出力は、GNU とは書き方が異なる。スクリプトがこれらの出力を機械的に読むときは、実装の違いに注意する。
