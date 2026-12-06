# `--vimgrep` でエディターへ渡す

検索結果の一覧から、該当の行を、エディターで開きたい。`--vimgrep` は、エディターが読める、`パス:行:桁:本文` の形で、結果を出力する。

```console
$ rg --vimgrep 'def \w+' src/acme/utils.py
src/acme/utils.py:4:1:def format_duration(seconds):
src/acme/utils.py:11:1:def retry(func, attempts=3, delay=1.0):
```

Vim はこの形を quickfix として読める。`-q` に、結果を書いたファイルを渡すと、Vim が起動したときに、一覧から行へ移れる。

```console
$ vim -q <(rg --vimgrep TODO)
```

Vim を起動したあとで、結果を読み込むには、`:cexpr system('rg --vimgrep TODO')` を実行する。`:grep` で `rg` を使うには、`grepprg` と `grepformat` を設定する。

```vim
set grepprg=rg\ --vimgrep
set grepformat=%f:%l:%c:%m
```

3 行のファイルに `TODO` が 2 行あるとき、`-q`、`:cexpr`、`:grep` の 3 つの方法は Vim 9.1 で、どれも桁つきで同じ一覧（`:clist` の出力）になった。

```text
 1 f.txt:1 col 1: TODO a
 2 f.txt:3 col 1: TODO c
```

## 同じ行に複数の一致があるとき

`--vimgrep` は、一致した部分ごとに 1 行を出力する。1 つの行に複数の一致があると、その行が、一致の数だけ繰り返し出力される。

```console
$ rg --vimgrep time src/acme/utils.py
src/acme/utils.py:1:8:import time
src/acme/utils.py:18:13:            time.sleep(delay)
$ rg --vimgrep -o '\w' src/acme/__init__.py | wc -l
33
```

2 つ目のコマンドは 3 行しかないファイルに対して、一致を 1 文字ずつにした。出力の行数は一致の数に比例して増える。

**一致の多いパターンに `--vimgrep` を使うと、出力の量が、入力の何倍にもなる。** 公式のマニュアルは、エディターとの連携には、`--json` を読むほうが `--vimgrep` よりも向くと勧めている（[「`--json` と `jq` で集計する」](json-jq.md)）。メモリの使用量が気になるときは、`-j 1` で、スレッドを 1 つにすると抑えられる。
