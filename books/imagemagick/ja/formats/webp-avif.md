# WebP と AVIF

WebP と AVIF は JPEG や PNG より新しい形式で、同じ見た目をより小さなファイルで表せることがある。この環境ではどちらも読み書きできる。

```console
$ magick -list format | grep -E '^ *(WEBP|AVIF)\*? ' | cut -c1-90
     AVIF  rw+   AV1 Image File Format (1.17.6)
     WEBP* rw+   WebP Image Format (libwebp 1.3.2 [020F])
```

## 同じ品質で比べる

同じ絵を、JPEG、WebP、AVIF に書き出して、大きさと、元との近さ（PSNR）を並べる。

```console
$ magick scene.png -quality 80 cmp80.jpg
$ magick scene.png -quality 80 cmp80.webp
$ magick scene.png -quality 50 cmp50.avif
$ magick scene.png -quality 80 cmp80.avif
$ for f in cmp80.jpg cmp80.webp cmp50.avif cmp80.avif; do printf '%s: %s バイト、PSNR ' $f $(wc -c < $f); magick compare -metric PSNR scene.png $f null: 2>&1 | cut -d' ' -f1; done
cmp80.jpg: 5349 バイト、PSNR 34.4129
cmp80.webp: 2838 バイト、PSNR 35.3059
cmp50.avif: 1464 バイト、PSNR 34.3045
cmp80.avif: 2641 バイト、PSNR 35.4424
```

この風景の絵では、WebP は JPEG の半分ほど、AVIF の品質 50 は、さらに小さく、PSNR は JPEG と同じくらいだった。この結果はこの 1 枚での値で、写真の内容で変わる。実際の画像で、大きさと見た目を比べて決める。

`-quality` の値は、形式ごとに意味が違う。同じ数字を渡しても、同じ画質にはならない。

## WebP

WebP には劣化のある方式と、劣化のない方式（ロスレス）がある。`-define webp:lossless=true` で、ロスレスにする。

```console
$ magick scene.png -define webp:lossless=true lossless.webp
$ magick compare -metric AE scene.png lossless.webp null:
0 (0)
$ ls -l lossless.webp cmp80.webp | awk '{print $5, $9}'
2838 cmp80.webp
3630 lossless.webp
```

`compare` が 0 を出したので、ロスレスの WebP は元の画素と一致している。

WebP はアルファチャンネルも持てる。

```console
$ magick logo.png -quality 80 logo.webp
$ magick identify -format '%f: opaque=%[opaque]\n' logo.webp
logo.webp: opaque=False
```

そのほかの設定は `-define webp:` で渡す。`webp:method`（0 から 6。大きいほど遅く、小さくなる）、`webp:target-size`（ファイルの大きさの目安）、`webp:alpha-quality` などがある。

## AVIF

AVIF は AV1 という動画の圧縮を使う静止画の形式で、同じ見た目なら、さらに小さくなることが多い。書き出しは、JPEG や WebP より時間が掛かる。速さは `-define heic:speed=` で決められる。大きめの画像で、速い設定と遅い設定を比べる。

```console
$ magick scene.png -resize 400% big.png
$ magick big.png -quality 50 -define heic:speed=9 fast.avif
$ magick big.png -quality 50 -define heic:speed=0 slow.avif
$ ls -l fast.avif slow.avif | awk '{print $5, $9}'
5593 fast.avif
2652 slow.avif
```

数字が大きいほど速く、小さいほど、遅くて小さくなる。1280×800 のこの画像では、`speed=9` が 0.04 秒ほど、`speed=0` が CPU 時間で 9 秒ほどだった（この環境で 1 回ずつ測った値）。ファイルの大きさは 2 倍近く違った。

AVIF と同じ入れ物を使う HEIC は、この環境では、書き出したファイルが空になったので、取り上げない。
