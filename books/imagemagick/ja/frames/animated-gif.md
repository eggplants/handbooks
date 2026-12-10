# `-delay` / `-loop` / `-layers`: アニメーション GIF を作る

動く丸を描いた 6 枚の画像から、アニメーション GIF を作る。連番の画像を並べて、`-delay` と `-loop` を付ける。

```console
$ for i in 0 1 2 3 4 5; do x=$((20+i*16)); magick -size 120x80 xc:white -fill '#3f7bdc' -draw "circle $x,40 $x,55" step-$i.png; done
$ magick -delay 12 -loop 0 step-*.png anim.gif
$ magick identify anim.gif
anim.gif[0] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[1] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[2] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[3] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[4] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[5] GIF 120x80 120x80+0+0 8-bit sRGB 16c 1833B 0.000u 0:00.000
$ magick montage step-*.png -tile 6x1 -geometry 96x64+3+3 -background '#fffaf0' -depth 8 strip.png
```

![青い丸が左から右へ少しずつ動く、6 コマの画像が 1 行に並ぶ](../images/anim-frames.png)

上の画像は 6 つのコマを並べたものである。GIF では、このコマが順に表示される。動きは手元で `anim.gif` を開くと確かめられる。

`step-*.png` は、シェルが名前の順に並べて展開する。10 枚以上のときは、`step-02.png` のように、桁をそろえた名前にしないと、`step-10.png` が `step-2.png` より前に並ぶ。

`-delay` は、フレームを表示する時間を、100 分の 1 秒の単位で決める。`-delay 12` は 0.12 秒である。`-loop 0` は、繰り返しの回数で、0 は永久に繰り返す。

```console
$ magick identify -format '%s: 遅延=%T\n' anim.gif | head -3
0: 遅延=12
1: 遅延=12
2: 遅延=12
$ magick -delay 50 step-0.png -delay 10 step-1.png step-2.png steps.gif
$ magick identify -format '%s:%T ' steps.gif
0:50 1:10 2:10
```

`%T` は、フレームの遅延である。`-delay` は設定なので、そのあとに読み込む画像から効く。1 枚目だけ 50、2 枚目以降は 10 にできる。

## `-layers optimize`: ファイルを小さくする

アニメーションのフレームは前のフレームとの差だけを持てば足りる。`-layers optimize` は、差の部分だけを切り出して、位置の情報を付ける。

```console
$ magick anim.gif -layers optimize opt.gif
$ magick identify opt.gif
opt.gif[0] GIF 120x80 120x80+0+0 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[1] GIF 47x31 120x80+5+25 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[2] GIF 47x31 120x80+21+25 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[3] GIF 47x31 120x80+37+25 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[4] GIF 47x31 120x80+53+25 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[5] GIF 47x31 120x80+69+25 8-bit sRGB 32c 1560B 0.000u 0:00.000
$ ls -l anim.gif opt.gif | awk '{print $5, $9}'
1833 anim.gif
1560 opt.gif
```

2 枚目以降が `47x31` の小さな画像になり、`120x80+5+25` のように、元のキャンバスのどこに置くかを持つようになった。この例は小さな単色の画像なので、ファイルの小さくなり方は少ない。背景が変わらず、一部だけが動くアニメーションほど、小さくなる。

![完全なフレームを並べたアニメーションを最適化すると、1 枚目だけが全体で、2 枚目以降は差の部分だけを位置つきで持つ](../images/animation.svg)

## `-coalesce`: フレームを元に戻す

最適化したアニメーションは、各フレームが前のフレームの上に重なる前提の、差の部分だけになっている。そのまま `-resize` や `-crop` を掛けると、差の部分ごとに別々に加工することになり、フレームを重ねたときに、位置や縁がずれる。

```console
$ magick opt.gif -resize 50% -coalesce wrong.gif
$ magick opt.gif -coalesce -resize 50% right.gif
$ magick compare -metric AE 'right.gif[3]' 'wrong.gif[3]' null:
23.6484 (0.00985349)
```

添字が 3 のフレーム（4 枚目）に、違いがあった。`AE` は差の大きさの合計で、約 23.6 である（画素の数ではない。[「`magick compare`: 画像の差を測る」](../meta/compare.md)）。`compare` は、画像に違いがあると終了コード 1 で終わる。

**最適化済みの GIF を加工するときは、先に `-coalesce` で、全部のフレームを完全な画像に戻す。** 加工してから、もう一度 `-layers optimize` で最適化する。

```console
$ magick opt.gif -coalesce -resize 50% -layers optimize small.gif
$ magick identify small.gif
small.gif[0] GIF 60x40 60x40+0+0 8-bit sRGB 128c 0.000u 0:00.000
small.gif[1] GIF 29x21 60x40+0+10 8-bit sRGB 128c 0.000u 0:00.000
small.gif[2] GIF 29x21 60x40+8+10 8-bit sRGB 128c 0.000u 0:00.000
small.gif[3] GIF 29x21 60x40+16+10 8-bit sRGB 128c 0.000u 0:00.000
small.gif[4] GIF 29x21 60x40+24+10 8-bit sRGB 128c 0.000u 0:00.000
small.gif[5] GIF 28x21 60x40+32+10 8-bit sRGB 128c 1986B 0.000u 0:00.000
```

フレームを、静止画に書き出すときも、`-coalesce` を先に付ける。

```console
$ magick anim.gif -coalesce frame-%02d.png
$ ls frame-*
frame-00.png
frame-01.png
frame-02.png
frame-03.png
frame-04.png
frame-05.png
```

## GIF の制約

GIF の色は 256 色までである。写真のフレームを GIF にすると、減色される（[「`-depth` / `-colors` / `-dither`: ビット深度と減色」](../color/depth.md)）。透明は、半透明がなく、透明か不透明かの 2 値である。

`magick` は、拡張子を変えるだけで、WebP のアニメーションにも変換できる。

```console
$ magick anim.gif anim.webp
$ magick identify anim.webp | wc -l
6
$ ls -l anim.gif anim.webp | awk '{print $5, $9}'
1833 anim.gif
2176 anim.webp
```

6 枚のフレームがそのまま残った。この小さな例では、WebP のほうが GIF より大きくなった。WebP は、256 色の制限がなく、半透明も持てる（[「WebP と AVIF」](../formats/webp-avif.md)）。
