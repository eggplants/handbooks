# `-colorspace` / `-profile`: 色空間とプロファイル

写真を白黒にしたい。`-colorspace Gray` を付けると、色空間がグレースケールに変わる。

```console
$ magick photo.jpg -colorspace Gray gray.jpg
$ magick identify -format '%f: %[colorspace]\n' photo.jpg gray.jpg
photo.jpg: sRGB
gray.jpg: Gray
```

色空間は色を数値で表すときの座標系である。RGB なら赤・緑・青の三つの値で、グレースケールなら明るさの一つの値で、CMYK ならシアン・マゼンタ・イエロー・黒の四つの値で色を表す。`-colorspace` は、その座標系を変えて、画素の値を計算し直す。

```console
$ magick -list colorspace | tr '\n' ' '
Adobe98 CAT02LMS CIELab CMY CMYK DisplayP3 Gray HCL HCLp HSB HSI HSL HSV HWB Jzazbz Lab LCH LCHab LCHuv LinearGray LMS Log Luv OHTA Oklab Oklch ProPhoto Rec601YCbCr Rec709YCbCr RGB scRGB sRGB Transparent xyY XYZ YCbCr YDbDr YCC YIQ YPbPr YUV
```

ImageMagick が知っている色空間は、上のとおりである。よく使うのは `sRGB`、`Gray`、`CMYK` と、あとで説明する `RGB` である。

## `Gray`: 白黒にする

`-colorspace Gray` が使う式は赤 21.3%、緑 71.5%、青 7.2% を混ぜる Rec709Luma である。人の目は緑に敏感なので、緑の比重が大きい。

```console
$ magick xc:'#ff8000' -colorspace Gray -format '%[pixel:p{0,0}]\n' info:
gray(57.1637%)
$ magick xc:'#ff8000' -grayscale Rec709Luma -format '%[pixel:p{0,0}]\n' info:
gray(57.1637%)
```

`-grayscale 方式` でも同じ変換ができて、方式を選べる。`-colorspace Gray` は、この `Rec709Luma` と同じである。

## `sRGB` と `RGB`: 名前に注意する

画像ファイルに入っている値の大半は `sRGB` である。人の目に自然な明るさの段階になるよう、光の量に補正を掛けた値になっている。この補正を外して、光の量に比例させた値は `RGB`（リニア RGB）と呼ぶ。

**ImageMagick 7 の `RGB` はリニアな光の量である。** 名前だけを見ると、普通の RGB に思えるので注意する。

```console
$ magick xc:'gray(50%)' -colorspace RGB -format '%[pixel:p{0,0}]\n' info:
rgb(21.4041%,21.4041%,21.4041%)
$ magick xc:'gray(50%)' -colorspace RGB -colorspace sRGB -format '%[pixel:p{0,0}]\n' info:
srgb(50%,50%,50%)
```

`gray(50%)` は、`sRGB` で中間の明るさの灰色である。これをリニアに直すと、光の量は約 21% しかない。`-colorspace sRGB` に戻すと元の値になる。

![sRGB で 50% の灰色は、リニア RGB では光の量が約 21% にあたる。リニアの値は、sRGB の値よりずっと小さい](../images/linear-srgb.svg)

縮小やぼかしのように、画素を混ぜ合わせる操作は、リニアな値のうえで計算するほうが、光の混ざり方として正しい。リニアにしないと、白黒の縞が暗くなりすぎる。[「`-filter` / `-thumbnail` / `-sample`: 縮小の質と速さを選ぶ」](../geometry/resize.md)で、`-colorspace RGB` を挟む例を見た。

## `CMYK`: 印刷用の色

印刷所に渡す画像は CMYK を求められることがある。

```console
$ magick photo.jpg -colorspace CMYK cmyk.tif
$ magick identify cmyk.tif
cmyk.tif TIFF 320x200 320x200+0+0 8-bit CMYK 256278B 0.000u 0:00.000
$ magick photo.jpg -format '%[pixel:p{10,10}]\n' info:
srgb(88,162,223)
$ magick cmyk.tif -colorspace sRGB -depth 8 -format '%[pixel:p{10,10}]\n' info:
srgb(88,162,223)
```

画素の値は `sRGB` に戻すと元の値になった（`-depth 8` は、値を 8 ビットの整数に丸めて出力するための指定で、[「`-depth` / `-colors` / `-dither`: ビット深度と減色」](depth.md)で説明する）。`-colorspace CMYK` は、式による機械的な変換で、往復しても同じ値に戻る。ただし、印刷機のインクの出方は考えていないので、刷り上がりの色までは合わない。印刷の色を合わせたいときは、次の ICC プロファイルを使う。

## `-profile`: ICC プロファイルで変換する

ICC プロファイルは機器ごとの色の出方を記録したファイルである。`-profile` を使うと、プロファイルに沿った色の変換ができる。ここでは、ImageMagick のソースの `config/` ディレクトリにある、パブリックドメインの `sRGB.icm`（sRGB）と `cmyk.icm`（CMYK）を、作業ディレクトリに置いて使う。

```console
$ magick photo.jpg -profile sRGB.icm -profile cmyk.icm print.tif
$ magick identify -verbose print.tif | grep -E '^  Colorspace|Profile-icc|icc:description'
  Colorspace: CMYK
    Profile-icc: 961644 bytes
    icc:description: Chemical proof
```

`-profile` を二回書いた。**画像がプロファイルを持たないとき、最初の `-profile` は「この画像は sRGB である」と付けるだけで、変換はしない。** 二回目で、付いているプロファイルから CMYK のプロファイルへ変換する。`photo.jpg` はプロファイルを持たないので、この書き方になる。

sRGB の画像を CMYK にすると、CMYK で表せない色が出ることがある。往復して確かめる。

```console
$ magick print.tif -profile cmyk.icm -profile sRGB.icm -depth 8 back.png
$ magick back.png -format '%[pixel:p{10,10}]\n' info:
srgb(94,159,205)
```

元は `srgb(88,162,223)` だった画素が、別の値になって戻ってきた。CMYK で表せる色の範囲（色域）は sRGB より狭く、収まらない色は近い色に寄せられる。ICC による変換はこのように色域の違いまで計算に入れる。

## プロファイルを消す

プロファイルはファイルに埋め込まれて持ち回られる。`cmyk.icm` は 961,644 バイトもあるので、小さな画像では画像本体より大きくなる。ウェブ用の画像では、`-strip` で消すことが多い。

```console
$ magick print.tif -strip stripped.tif
$ magick identify -verbose stripped.tif | grep -c 'Profile-icc' || true
0
```

ただし、プロファイルを消すと、色の解釈は表示するソフトに任される。`sRGB` の写真なら、ほとんどのソフトが `sRGB` として扱うので問題にならない。印刷用や広色域の写真では、先に `sRGB` へ変換してから消す。
