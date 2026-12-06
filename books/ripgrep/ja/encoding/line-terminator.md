# `--crlf` / `--null-data`: 行の区切りを変える

`rg` は、改行（LF）を行の区切りとして読む。区切りが別の文字のデータでは、`^` や `$` が期待どおりの位置に一致しない。

## `--crlf`: Windows の改行

Windows で作られたファイルは、行の終わりが CR LF（`\r\n`）である。`$` は LF の直前に一致するので、CR が残り、行末に一致しない。

```console
$ rg 'line$' legacy/crlf.txt; echo "exit=$?"
exit=1
```

3 行とも `line` で終わっているのに、一致しなかった。`--crlf` を付けると、`rg` は CR LF を行の区切りとして扱い、`$` が CR の直前に一致する。

```console
$ rg --crlf 'line$' legacy/crlf.txt
1:first line
2:second line
3:third line
```

`--crlf` を付けなくても、`line\r$` と書けば一致する。

## `--null-data`: NUL 区切りのデータ

`--null-data` は、行の区切りを、改行ではなく NUL バイトにする。`find -print0` や `git ls-files -z` のような、NUL 区切りの出力を検索するときに使う。

```console
$ git ls-files -z | rg --null-data tasks | tr '\0' '\n'
src/acme/tasks.py
tests/test_tasks.py
```

出力も NUL で区切られるので、ここでは `tr` で改行に直して表示した。NUL バイトを含むデータでも、`--null-data` を付けていれば、バイナリとして外れずに検索される。
