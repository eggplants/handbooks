# `-h` / `--si` / `--block-size`: サイズの単位

`df`、`du`、`ls -l` はどれも大きさを出すコマンドで、どれも同じ形の単位オプションを受け付ける。

```console
$ ls -l big.bin
-rw-r--r-- 1 alice alice 3000000 Nov  3 09:00 big.bin
$ ls -lh big.bin
-rw-r--r-- 1 alice alice 2.9M Nov  3 09:00 big.bin
$ ls -l --si big.bin
-rw-r--r-- 1 alice alice 3.0M Nov  3 09:00 big.bin
$ ls -l --block-size=K big.bin
-rw-r--r-- 1 alice alice 2930K Nov  3 09:00 big.bin
$ ls -l --block-size=1M big.bin
-rw-r--r-- 1 alice alice 3 Nov  3 09:00 big.bin
```

`-h` は 1024 を単位とする `K`、`M`、`G`（`1.0K` は 1024 バイト）で、`--si` は 1000 を単位とする `k`、`M`、`G`（`1.0k` は 1000 バイト）で書く。`--block-size=SIZE` は数と単位を明示する。`K` は 1024 バイト、`KB` は 1000 バイトを意味する。いずれも、切り上げて整数または小数 1 桁に丸める。

![1024 を単位にするか、1000 を単位にするか](../images/units.svg)

## 環境変数でそろえる

毎回付けたくないときは、環境変数で既定を決める。`DF_BLOCK_SIZE`、`DU_BLOCK_SIZE`、`LS_BLOCK_SIZE` はコマンドごとに、`BLOCK_SIZE` は三つのコマンドすべてに効く。優先順位はコマンド固有の変数が先である。`POSIXLY_CORRECT` を設定すると、`df` と `du` の既定は 1024 バイトから 512 バイトに変わる。

```console
$ df --output=size . 
1K-blocks
    65536
$ DF_BLOCK_SIZE=1M df --output=size .
1M-blocks
       64
$ DF_BLOCK_SIZE=1M BLOCK_SIZE=1K df --output=size .
1M-blocks
       64
$ POSIXLY_CORRECT=1 df --output=size .
512B-blocks
     131072
```

## `numfmt`: 数をあとから変換する

`numfmt` は標準入力や引数の数を、単位付きと単位なしの間で相互に変換する。

```console
$ numfmt --to=iec 1048576
1.0M
$ numfmt --to=si 1000000
1.0M
$ numfmt --from=iec 4K
4096
$ du -b big.bin | numfmt --to=iec --field=1
2.9M big.bin
$ ls -l big.bin | numfmt --field=5 --to=iec
-rw-r--r-- 1 alice alice    2.9M Nov  3 09:00 big.bin
```

## uutils では

単位のオプションはおおむね同じに動く。違うのは `--block-size` の表示と、環境変数の読み方である。GNU は `df -BM` の表示に `M` を付けた `64M` と出し、`BLOCK_SIZE=K` でも `65536K` と出す。

```console
$ df -BM --output=size .
1M-blocks
      64M
$ BLOCK_SIZE=K df --output=size .
1K-blocks
   65536K
$ ls -l --block-size=K big.bin
-rw-r--r-- 1 alice alice 2930K Nov  3 09:00 big.bin
```

uutils は、同じコマンドで単位を付けない `64`、`65536` を出す。`ls -l --block-size=K` の `2930K` も、`2930` になる。大きさを表す数を読み取るスクリプトは、この違いに注意する。

```console
$ df -BM --output=size .
1M-blocks
       64
$ BLOCK_SIZE=K df --output=size .
1K-blocks
    65536
$ ls -l --block-size=K big.bin
-rw-r--r-- 1 alice alice 2930 Nov  3 09:00 big.bin
```
