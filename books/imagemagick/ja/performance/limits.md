# `-limit`: メモリとディスクの上限を決める

4800×3000 の画像を読み込むと、ImageMagick はどれだけのメモリを使うのか。そして、メモリに収まらないほど大きな画像を渡されたら、何が起きるのか。この疑問に答えるのが、`-limit` で決める資源の上限である。

縮小した見本の画像を、拡大して、大きな画像を作る。

```console
$ magick scene.png -resize 1500% big.png
$ magick identify -format '%wx%h、ファイル %b\n' big.png
4800x3000、ファイル 544809B
```

## 画素が使うメモリ

ImageMagick は読み込んだ画像の画素を、ピクセルキャッシュという領域に置く。この本の ImageMagick は Q16-HDRI のビルドで、1 チャンネルを 4 バイトで持つ。赤、緑、青の 3 チャンネルの画像は、1 画素が 12 バイトになる。透明度を持つ画像は 4 チャンネルで、1 画素が 16 バイトになる。

```console
$ echo $((4800 * 3000 * 3 * 4))
172800000
```

4800×3000 の画像は約 173MB（172800000 バイト）を使う。PNG のファイルの大きさ（544809 バイト）の、300 倍以上である。ファイルが小さくても、読み込んだあとのメモリは画素の数で決まる。

## 置き場所は 3 つある

![画素の置き場所は、メモリ、メモリマップ、ディスクの順で、それぞれに上限がある。あふれると、あとの置き場所に移る](../images/pixel-cache.svg)

画素の置き場所はメモリ（ヒープ）、メモリマップ、ディスクの順である。`-limit memory` で決めた量まではメモリに置く。あふれたら、`-limit map` までは、ファイルをメモリに対応づけたメモリマップに置く。それもあふれたら、ディスクのファイルに置く。`area` は、1 枚の画像の、幅×高さの上限である。これを超える大きな画像は、メモリに置かれない。

どこに置かれたかは `identify -verbose` の `Pixel cache type` で分かる。`-limit` を `identify` のあとに書いて、上限を小さくして試す。

```console
$ magick identify -verbose big.png | grep 'Pixel cache type'
  Pixel cache type: Memory
$ magick identify -limit memory 1MiB -verbose big.png | grep 'Pixel cache type'
  Pixel cache type: Map
$ magick identify -limit area 1KP -verbose big.png | grep 'Pixel cache type'
  Pixel cache type: Map
$ magick identify -limit memory 1MiB -limit map 1MiB -verbose big.png | grep 'Pixel cache type'
  Pixel cache type: Disk
```

上限を決めないと、`Memory` である。`memory` を 1MiB にすると、メモリにはおさまらず、`Map` になった。`area` を 1KP（1000 画素）にしても、`Map` になる。`map` も 1MiB にして、メモリマップにもおさまらなくすると、`Disk` になった。

**ディスクに置かれると、処理は大幅に遅くなる。** 4800×3000 の画像に `-blur 0x2` を掛けて、この環境で 1 回ずつ測ると、メモリのままで約 2 秒、ディスクに置いて約 32 秒かかった。メモリの上限を小さくしすぎると、処理が止まらなくても、遅くなる。

## 一時ファイルの場所

ディスクに置くときのファイルは、`MAGICK_TEMPORARY_PATH` で決めたディレクトリに作られる。決めなければ、システムの一時ディレクトリが使われる。`-debug cache` を付けると、ファイルが作られる場所と大きさが、ログに出る。

```console
$ mkdir cache-dir
$ MAGICK_TEMPORARY_PATH=$PWD/cache-dir magick -debug cache -limit memory 1MiB -limit map 1MiB big.png -blur 0x2 out.png 2>&1 | grep extend | sed -E 's/magick-[^[]*\[[0-9]+\]/magick-XXXX/' | sort -u
  extend big.png[0] (/home/alice/work/cache-dir/magick-XXXX, disk, 172.8MB)
  extend out.png[0] (/home/alice/work/cache-dir/magick-XXXX, disk, 172.8MB)
$ ls cache-dir | wc -l
0
```

`big.png` と、処理の結果の `out.png` のそれぞれに、172.8MB のファイルが作られた。173MB は先ほど計算した大きさと同じである。ファイルの名前はそのたびに変わるので、ここでは `XXXX` に置き換えた。処理が終わると、ファイルは消される。

## ディスクの上限を超える

`-limit disk` で、ディスクの使用量にも上限を決められる。超えると、処理は止まる。

```console
$ magick -limit memory 1MiB -limit map 1MiB -limit disk 1MiB big.png -blur 0x2 out.png
magick: cache resources exhausted `big.png' @ error/cache.c/OpenPixelCache/4153.
```

`cache resources exhausted` は、ピクセルキャッシュの置き場所が足りないというエラーである。

## 時間の上限

`-limit time` は、処理にかけてよい秒数を決める。超えると、処理は止まる。

```console
$ magick -limit time 1 big.png -blur 0x30 out.png
magick: time limit exceeded `big.png' @ error/cache.c/GetImagePixelCache/1850.
magick: time limit exceeded `out.png' @ error/cache.c/GetImagePixelCache/1850.
```

`time limit exceeded` は、時間の上限を超えたことを表す。外から受け取った画像の処理が、いつまでも終わらない事故を防げる。

## 上限の決め方

何も決めなかったときの上限は、搭載しているメモリの大きさから決まる（[「環境変数」](../config/environment.md)）。コンテナにメモリの制限を掛けるときは、ImageMagick の `memory` と `map` もその制限より小さくなるように決める。上限は `-limit` で 1 回のコマンドごとに決める方法と、`policy.xml` や環境変数で、まとめて決める方法がある。

- コマンドごとに決める `-limit` は環境変数より優先される。
- どちらも、`policy.xml` の上限は超えられない（[「`policy.xml`: 何を許すかを決める」](../config/policy.md)）。
- 外から受け取る画像を処理するときは、`width`、`height`、`area`、`time` を、`policy.xml` で決めておく。
