# 共通の約束

コマンドを一つずつ覚える前に、coreutils のどのコマンドにも通じる約束を知っておくと、迷う場面が減る。オプションと引数をどう読み分けるか、成功と失敗をどう伝えるか、文字と数をどのロケールで扱うか、大きさをどの単位で出すか、シンボリックリンクをどう扱うか。この章ではこの五つを順に見る。

ほとんどのコマンドは、`--help` で使い方を、`--version` でバージョンを標準出力に出して、終了ステータス 0 で終わる。例外は二つある。`false` は、使い方を出したあとも終了ステータス 1 で終わる。`test` は、`--help` を調べる対象の文字列として読むので、何も出さない。

```console
$ sort --help | head -n 4
Usage: sort [OPTION]... [FILE]...
  or:  sort [OPTION]... --files0-from=F
Write sorted concatenation of all FILE(s) to standard output.
$ sort --version | head -n 1
sort (GNU coreutils) 9.12
$ false --help >/dev/null; echo $?
1
$ test --help | wc -l
0
$ [ --help | head -n 1
Usage: test EXPRESSION
```

`[` は `test` の別名だが、閉じ括弧のない `[ --help` だけは、使い方を出す。

## uutils では

`--help` の書き方は GNU と違う。`--version` は実装名とバージョンだけを 1 行で出す。

```console
$ sort --help | head -n 4
Display sorted concatenation of all FILE(s). With no FILE, or when FILE is -, read standard input.

Usage: sort [OPTION]... [FILE]...
$ sort --version
sort (uutils coreutils) 0.13.0
```
