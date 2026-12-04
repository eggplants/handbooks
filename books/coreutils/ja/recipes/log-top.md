# アクセスログから上位を集計する

ログが数百万行ある。どの IP が最も多くアクセスしているか、どのパスが 404 を返しているかを知りたい。

```console
$ cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -n 3
      4 192.0.2.10
      3 198.51.100.7
      3 192.0.2.11
$ awk '$9 == 404 {print $7}' access.log | sort | uniq -c | sort -rn
      2 /missing.html
$ cut -d' ' -f9 access.log | sort | uniq -c | sort -k2n
      6 200
      1 301
      2 304
      2 404
      1 500
$ awk '{s += $10} END {print s}' access.log
15770
$ cut -d'"' -f2 access.log | cut -d' ' -f1 | sort | uniq -c
     10 GET
      2 POST
```

1 つ目はアクセス元（1 列目）ごとの回数を多い順に並べる。2 つ目は `awk` で 404 の行だけを取り出して、パスを数える（`awk` は coreutils ではない）。3 つ目はステータスコード別の回数を、コードの順に並べる。4 つ目は転送バイト数の合計（`awk` を使う）である。5 つ目はリクエストの行から HTTP メソッドを取り出して数える。

## 変形と注意

**`uniq -c` は先に `sort` しないと正しく数えない。** `sort | uniq -c` は`sort | uniq -c | sort -rn` と書いて、多い順にするのが定番である。同数の行は、`-r` が最後の比較も逆にするので、名前の逆順に並ぶ。

`LC_ALL=C` を付けると、ロケールの照合規則を使わずにバイト順で並べるので、結果が環境によって変わらない。

```console
$ cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -k1,1nr -k2,2 | head -n 3
      4 192.0.2.10
      3 192.0.2.11
      3 198.51.100.7
```

`sort -k1,1nr -k2,2` は回数の多い順で、同数なら名前の昇順に並べる。結果が毎回同じになる。

## uutils では

ここで使ったコマンドは、uutils でも GNU と同じ出力になる。

```console
$ cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -k1,1nr -k2,2 | head -n 3
      4 192.0.2.10
      3 192.0.2.11
      3 198.51.100.7
```
