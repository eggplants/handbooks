# `BEGINFILE` / `ENDFILE`: ファイルごとの処理

`gawk` に複数のファイルを渡すと、通常の入力と同じように、先頭のファイルから最後のファイルまで続けて読まれる。ファイルの切れ目で何かをしたい、読めないファイルを飛ばしたい、というときに使うのが、gawk 独自の `BEGINFILE` と `ENDFILE` である。

## ファイルの前後に実行する

`BEGINFILE` は、各ファイルの最初のレコードを読む前に実行される。`ENDFILE` は、そのファイルの最後のレコードを読んだあとに実行される。

```console
$ gawk 'BEGINFILE { print "start", FILENAME } ENDFILE { print "end", FILENAME, FNR }' staff.txt members.tsv
start staff.txt
end staff.txt 5
start members.tsv
end members.tsv 5
```

`NR` が全ファイルを通した行番号であるのに対し、`FNR` はファイルごとに 1 から数え直される。`ENDFILE` の中の `FNR` はそのファイルの行数になる。

## 読めないファイルを飛ばす

存在しないファイルを渡すと、gawk は致命的エラーで止まる。`BEGINFILE` の中で `ERRNO` を調べて `nextfile` を実行すれば、そのファイルを飛ばして続けられる。

```console
$ gawk 'BEGINFILE { if (ERRNO) { print "skip", FILENAME ": " ERRNO; nextfile } } { n++ } END { print n, "lines" }' staff.txt nofile.txt members.tsv
skip nofile.txt: No such file or directory
10 lines
```

`ERRNO` には、直前のエラーの内容が文字列で入る。

## `nextfile`: ファイルの残りを読まない

`nextfile` は、今のファイルの残りを読まずに、次のファイルへ進む。ファイルごとに先頭の数行だけを見たいときに便利である。

```console
$ gawk 'FNR == 1 { print FILENAME } FNR == 2 { nextfile }' staff.txt members.tsv
staff.txt
members.tsv
```
