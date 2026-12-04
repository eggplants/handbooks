# `system()` / `|&`: ほかのコマンドと話す

gawk のプログラムから、シェルのコマンドを呼びたい。出力だけを画面に出せばよいなら `system()`、結果を変数に取りたいなら `getline`、入力を渡して結果を受け取りたいなら、gawk 独自の `|&` を使う。

## `system()`: コマンドを実行する

`system("コマンド")` は、コマンドを実行して、終了ステータスを返す。

```console
$ gawk 'BEGIN { r = system("exit 3"); print "status", r; r = system("true"); print r }'
status 3
0
```

出力が混ざらないように、`system()` の前に、gawk が自分のバッファを出し切ってから実行される。

```console
$ gawk 'BEGIN { print "first"; system("echo second"); print "third" }'
first
second
third
```

## `|&`: 双方向のパイプ

`コマンド |& getline` と `print |& コマンド` を組み合わせると、一つのコマンドに入力を渡して、出力を読める。この組を「コプロセス」と呼ぶ。たとえば、`sort` に行を渡して、並べ替えた結果を読む。

```console
$ gawk 'BEGIN { cmd = "sort"; print "b" |& cmd; print "a" |& cmd; close(cmd, "to"); while ((cmd |& getline line) > 0) print "got", line; close(cmd) }'
got a
got b
```

`sort` は、入力が終わるまで結果を出さない。そのため、`close(cmd, "to")` で、`sort` への入力側だけを閉じて、入力の終わりを知らせる。そのあとで、出力側から読む。

## 注意: コプロセスは、入力を閉じないと読み終わらない

`sort` のように、入力を全部読んでから出力するコマンドは、`close(cmd, "to")` を呼ばないと、`getline` で待ち続ける。読みたいコマンドの動きを確かめてから使う。
