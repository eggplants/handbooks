# `sort`: 行を並べ替える

```console
$ sort fruits.txt
apple
apple
banana
cherry
$ sort -r fruits.txt
cherry
banana
apple
apple
$ sort -u fruits.txt
apple
banana
cherry
$ sort nums.txt
1
10
100
9
$ sort -n nums.txt
1
9
10
100
$ sort -nr nums.txt
100
10
9
1
```

`sort` は既定では行を文字列として比べる。`10` が `9` より前に来るのはそのためで、数として比べたいときは `-n` を付ける。`-u` は並べ替えたあと、同じ行を 1 つにする。

## 人間向けの単位や版数の比較

```console
$ sort -h sizes.txt
512
2K
1M
3G
$ sort ver.txt
v1.10
v1.2
v1.9
$ sort -V ver.txt
v1.2
v1.9
v1.10
$ sort -M mon.txt
Jan
Feb
Mar
```

`-h` は `K`、`M`、`G` を単位とみなす。`du -h | sort -h` でよく使う。`-V` は版数（`1.2` より `1.10` が後）、`-M` は月名で比べる。

## `-k`: 列を指定して並べる

```console
$ sort -k2n people.txt
bob 25 osaka
alice 30 tokyo
carol 35 kyoto
bob 40 nagoya
$ sort -k1,1 -k2,2nr people.txt
alice 30 tokyo
bob 40 nagoya
bob 25 osaka
carol 35 kyoto
$ printf 'b:2\na:10\nc:1\n' | sort -t: -k2n
c:1
b:2
a:10
```

`-k N` は N 番目の列から行末までを、`-k N,N` は N 番目の列だけを比べる。後ろの `n`、`r` はその列に限った指定である。列は既定では空白で区切り、`-t` で区切り文字を変える。2 つ目の例は 1 列目で並べ、同じなら 2 列目の大きい順にする。

**`-k2` だけを書くと、2 列目から行末までを一つの文字列として比べる。** 行頭の空白があるときや、列を一つだけ比べたいときは、`-k2,2` と書く。

## そのほかのオプション

| オプション | 内容 |
|---|---|
| `-s` | 比べて等しい行を、入力の順のまま残す（安定ソート） |
| `-c` | 並んでいるかだけを調べる。並んでいなければ終了ステータス 1 |
| `-m` | 並べ替え済みの複数のファイルを、再整列せずに併合する |
| `-o FILE` | 出力を FILE に書く。入力と同じファイルでも安全 |
| `-R` | ランダムに並べ替える |
| `-z` | 行の区切りを NUL にする |
| `--debug` | どの列をどう比べたかを注釈する |
| `-S SIZE`、`-T DIR`、`--parallel=N` | メモリ、一時ファイルの場所、並列数 |

```console
$ sort -c fruits.txt; echo $?
sort: fruits.txt:2: disorder: apple
1
$ sort -o fruits.txt fruits.txt; cat fruits.txt
apple
apple
banana
cherry
$ sort -k2n --debug people.txt | head -n 6
sort: text ordering performed using ‘C.UTF-8’ sorting rules
sort: key 1 is numeric and spans multiple fields
sort: numbers use ‘.’ as a decimal point in this locale
bob 25 osaka
    __
____________
alice 30 tokyo
      __
______________
```

`sort -o` は標準出力にリダイレクトする `sort f > f` と違って、読み終えてから書くので、同じファイルを指定できる。

## uutils では

数や単位の並べ替えは同じ結果になる。`--debug` の出力で違うのは、1 行目に出る照合規則の名前（GNU は `C.UTF-8`、uutils は `und.UTF-8`）と、メッセージの引用符の形（‘’ と ''）だけである。ロケールを指定したときの並びの違いは、[「ロケールと照合順序」](../common/locale.md)で見た。

```console
$ sort -k2n --debug people.txt | head -n 4
sort: text ordering performed using ‘C.UTF-8’ sorting rules
sort: key 1 is numeric and spans multiple fields
sort: numbers use ‘.’ as a decimal point in this locale
bob 25 osaka
    __
____________
alice 30 tokyo
$ sort -k2n --debug people.txt | head -n 4
sort: text ordering performed using ‘und.UTF-8’ sorting rules
sort: key 1 is numeric and spans multiple fields
sort: numbers use '.' as a decimal point in this locale
bob 25 osaka
    __
____________
alice 30 tokyo
$ sort -h sizes.txt
512
2K
1M
3G
$ sort -V ver.txt
v1.2
v1.9
v1.10
$ sort -k1,1 -k2,2nr people.txt
alice 30 tokyo
bob 40 nagoya
bob 25 osaka
carol 35 kyoto
```
