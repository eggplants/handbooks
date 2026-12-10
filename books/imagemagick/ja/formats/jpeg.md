# JPEG

JPEG は写真を小さく保存するための、劣化のある形式である。画質を決めるのは、`-quality` である。

```console
$ for q in 30 60 80 92 100; do magick scene.png -quality $q q$q.jpg; printf 'q%s: %s バイト、PSNR ' $q $(wc -c < q$q.jpg); magick compare -metric PSNR scene.png q$q.jpg null: 2>&1 | cut -d' ' -f1; done
q30: 2580 バイト、PSNR 30.9735
q60: 3874 バイト、PSNR 32.6954
q80: 5349 バイト、PSNR 34.4129
q92: 11476 バイト、PSNR 42.8204
q100: 29575 バイト、PSNR 54.2155
```

`-quality` は、1 から 100 までで、大きいほど画質がよく、ファイルも大きい。PSNR は元の画像との近さで、dB の単位で、大きいほど元に近い。上の見本では 92 から 100 で、ファイルが 2.5 倍以上になり、PSNR は 42.8 から 54.2 になった。どの値にするかは絵の内容と使い方で決まる。画質を指定しなければ、次の節のとおりに決まる。

## 指定しないときの品質

**品質を指定しないと、入力が JPEG なら、入力の推定品質が使われる。** 入力が JPEG でなければ 92 である。

```console
$ magick q60.jpg resaved.jpg
$ magick scene.png frompng.jpg
$ magick identify -format '%f: 推定品質 %Q\n' q60.jpg resaved.jpg frompng.jpg
q60.jpg: 推定品質 60
resaved.jpg: 推定品質 60
frompng.jpg: 推定品質 92
```

品質 60 の JPEG を、`-quality` なしで保存し直すと、品質 60 のまま保存された。PNG から作った `frompng.jpg` は 92 である。`%Q` は、JPEG の量子化テーブルから推定した品質で、JPEG ファイルにだけ意味がある。

## `-sampling-factor`: 色の間引き

JPEG は明るさに比べて、色の情報を粗く持つことが多い。これを色の間引き（クロマサブサンプリング）と呼ぶ。`4:2:0` は、色を縦横とも半分に間引き、`4:4:4` は、間引かない。

```console
$ magick scene.png -quality 92 -sampling-factor 4:2:0 s420.jpg
$ magick scene.png -quality 92 -sampling-factor 4:4:4 s444.jpg
$ ls -l s420.jpg s444.jpg | awk '{print $5, $9}'
8253 s420.jpg
11476 s444.jpg
$ magick identify -format '%f: %[jpeg:sampling-factor]\n' s420.jpg s444.jpg q80.jpg q92.jpg
s420.jpg: 2x2,1x1,1x1
s444.jpg: 1x1,1x1,1x1
q80.jpg: 2x2,1x1,1x1
q92.jpg: 1x1,1x1,1x1
```

`4:2:0` のほうが約 3 割小さくなった。`%[jpeg:sampling-factor]` は、`2x2,1x1,1x1` なら `4:2:0` で、`1x1,1x1,1x1` なら `4:4:4` である。何も指定しなかったときは、品質 80 が `4:2:0`、92 が `4:4:4` になっている。品質が 90 以上のときは、色を間引かない決まりである。

## プログレッシブ

`-interlace Plane` を付けると、全体のぼんやりした画像から、少しずつ鮮明になっていくプログレッシブ JPEG になる。回線が遅いときに、表示の途中が見やすい。

```console
$ magick scene.png -interlace Plane prog.jpg
$ magick identify -format '%f: %[interlace]\n' prog.jpg q92.jpg
prog.jpg: JPEG
q92.jpg: None
$ ls -l prog.jpg q92.jpg | awk '{print $5, $9}'
11608 prog.jpg
11476 q92.jpg
```

`%[interlace]` が `None` でなければ、プログレッシブである（JPEG では `JPEG` と出る）。ファイルの大きさはほとんど変わらない。

## ファイルの大きさの上限

`-define jpeg:extent=` に、ファイルの大きさを渡すと、その大きさ以下に収まる、いちばん高い品質を選ぶ。

```console
$ magick scene.png -define jpeg:extent=8KB ext.jpg
$ magick identify -format '%f: 推定品質 %Q、%b\n' ext.jpg
ext.jpg: 推定品質 88、6904B
```

## 保存し直すたびに劣化する

JPEG は、保存するたびに少しずつ画質が落ちる。10 回保存し直して、元の画像との近さを測る。

```console
$ cp q92.jpg gen0.jpg
$ for i in 1 2 3 4 5 6 7 8 9 10; do magick gen$((i-1)).jpg -quality 92 gen$i.jpg; done
$ magick compare -metric PSNR scene.png q92.jpg null:
42.8204 (0.356836)
$ magick compare -metric PSNR scene.png gen10.jpg null:
42.3745 (0.353121)
```

`compare` は、画像に違いがあると終了コード 1 で終わる（[「`magick compare`: 画像の差を測る」](../meta/compare.md)）。PSNR は、42.8 から 42.4 に下がった。1 回ごとの変化は小さい。編集の途中は PNG のような劣化のない形式で持ち、公開用に一度だけ JPEG にするとよい。

## 余計な情報を消す

撮影情報などのメタデータは `-strip` で消せる（[「EXIF と向き」](../meta/exif.md)）。

```console
$ magick phone.jpg -strip stripped.jpg
$ ls -l phone.jpg stripped.jpg | awk '{print $5, $9}'
7779 phone.jpg
7390 stripped.jpg
```
