# `--mmap` / `--regex-size-limit` / `--dfa-size-limit`: メモリの使い方を調整する

## `--mmap` / `--no-mmap`: ファイルの読み方

`rg` は、コマンドラインにパスとして渡されたものが 10 個以下で、そのすべてがファイルのときに、メモリマップを使って読む。それ以外のときは、バッファに少しずつ読み込む。`--mmap` は、メモリマップを使う状況を増やし、`--no-mmap` は、使わなくする。

どちらで読んでいるかは `--trace` で確かめられる。

```console
$ rg --mmap TODO README.md --trace 2>&1 | rg -o 'searching via.*'
searching via memory map
searching via slice-by-line strategy
$ rg --no-mmap TODO README.md --trace 2>&1 | rg -o 'searching via.*'
searching via roll buffer strategy
```

メモリマップには、2 つの注意がある。1 つは、検索中のファイルがほかのプロセスに切り詰められると、`rg` が突然終了することがある点である。ログファイルのように、書き込み中のファイルを検索するときは、`--no-mmap` が安全である。もう 1 つは、バイナリの判定が変わる点で、[「`--binary` / `-a`: バイナリファイルを扱う」](../encoding/binary.md)で説明した。

## `--regex-size-limit`: 正規表現の大きさの上限

パターンが非常に大きいと、`rg` は、コンパイルした正規表現が上限を超えたことをエラーにする。`\pL` は、Unicode のすべての文字を表す、範囲の多い文字クラスなので、それを 1,000 回繰り返したパターンは大きくなる。上限を 1 MB にすると、コンパイルできない。

```console
$ rg --regex-size-limit 1M '\pL{1000}' README.md; echo "exit=$?"
rg: compiled regex exceeds size limit of 1048576
exit=2
$ rg '\pL{1000}' README.md; echo "exit=$?"
exit=1
```

2 つ目は、上限が初期設定のままで、コンパイルできて、一致する行がなかった（終了コード 1）。16.0.0 の初期設定は 100 MB（104,857,600 バイト）である。上限を上げるには、`--regex-size-limit 1G` のように、`K`、`M`、`G` の単位を付けて指定する。

上限を上げても、`rg` が、その分のメモリを使うわけではない。コンパイルに使ってよいメモリの上限を、広げるだけである。

## `--dfa-size-limit`: 正規表現のキャッシュの上限

`-f` で渡すパターンのファイルが大きくなると、検索が急に遅くなることがある。正規表現のエンジンが使うキャッシュが足りなくなり、遅いエンジンに切り替わる場合である。`--dfa-size-limit` で、キャッシュの上限を上げると、遅くならずに済むことがある。

```console
$ rg -f big-patterns.txt --dfa-size-limit 1G
```

この上限も単位を付けて指定する。指定した大きさのメモリを使うとは限らず、エンジンが必要ならそこまで使ってよい、という上限である。
