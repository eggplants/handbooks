# `sort` / `uniq` / `cut` / `wc`: パイプでつなぐ

coreutils の多くのコマンドは、ファイルを引数にもらうことも、標準入力から読むこともできる。標準出力を次のコマンドの標準入力へ流すパイプ（`|`）でつなぐと、一つ一つは小さなコマンドが、集計の道具になる。

「どのパスが何回アクセスされたか」を、`access.log` から求めてみよう。

```console
$ cut -d' ' -f7 access.log
/index.html
/about.html
/css/site.css
/missing.html
/api/login
/index.html
/about.html
/index.html
/api/login
/old.html
/css/site.css
/missing.html
$ cut -d' ' -f7 access.log | sort
/about.html
/about.html
/api/login
/api/login
/css/site.css
/css/site.css
/index.html
/index.html
/index.html
/missing.html
/missing.html
/old.html
$ cut -d' ' -f7 access.log | sort | uniq -c
      2 /about.html
      2 /api/login
      2 /css/site.css
      3 /index.html
      2 /missing.html
      1 /old.html
$ cut -d' ' -f7 access.log | sort | uniq -c | sort -rn
      3 /index.html
      2 /missing.html
      2 /css/site.css
      2 /api/login
      2 /about.html
      1 /old.html
```

1 行目では、`cut -d' ' -f7` が空白区切りの 7 番目の列（パス）を取り出す。そのまま `uniq -c` に渡すと、隣り合う同じ行しか数えない。そこで `sort` で同じ行を隣に集めてから、`uniq -c` で数え、最後に `sort -rn` で多い順に並べる。

![cut、sort、uniq -c、sort -rn が流れ作業のようにつながる](../images/pipeline.svg)

出力の先頭を 3 つだけ見るなら、`head` を足す。

```console
$ cut -d' ' -f7 access.log | sort | uniq -c | sort -rn | head -n 3
      3 /index.html
      2 /missing.html
      2 /css/site.css
$ cut -d' ' -f9 access.log | sort | uniq -c | sort -rn
      6 200
      2 404
      2 304
      1 500
      1 301
$ cut -d' ' -f1 access.log | sort -u | wc -l
4
```

2 つ目はステータスコードの集計、3 つ目は異なるアクセス元の数である。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ cut -d' ' -f7 access.log | sort | uniq -c | sort -rn | head -n 3
      3 /index.html
      2 /missing.html
      2 /css/site.css
```
