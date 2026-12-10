# `-filter` / `-thumbnail` / `-sample`: 縮小の質と速さを選ぶ

画像を縮める操作は `-resize` のほかにもあり、結果の質と速さ、メタデータの扱いが違う。

| 操作 | 縮め方 | 向いている場面 |
|---|---|---|
| `-resize` | フィルターで補間する。品質が高い | 通常の縮小と拡大 |
| `-thumbnail` | 大きく縮めるときは先に画素を間引き、最後は、`-filter` がなければ `LanczosSharp` で仕上げる（`-resize` の既定とは別）。EXIF などのメタデータを捨てる | 大量のサムネイル |
| `-sample` | 画素を間引く、または繰り返す。新しい色は増えない | ドット絵の拡大、速さを優先するとき |
| `-scale` | 画素のブロックを平均する（`Box` フィルターと同じ結果）。`-filter` は無視する | 速い縮小と、整数倍の拡大 |
| `-adaptive-resize` | データ依存の三角形分割で補間する。公式の文書は `-filter` で別の方式を選べると書くが、7.1.2-36 では付けても結果が変わらなかった | 輪郭を保ちたい縮小 |

## `-filter`: 補間の仕方を決める

`-resize` は、新しい画素の値を、周りの画素から計算する。計算の重みの付け方がフィルターである。`-filter` で、使うものを決める。

```console
$ magick -list filter | tr '\n' ' '
Bartlett Blackman Bohman Box Catrom Cosine Cubic Gaussian Hamming Hann Hermite Jinc Kaiser Lagrange Lanczos Lanczos2 Lanczos2Sharp LanczosRadius LanczosSharp MagicKernelSharp2013 MagicKernelSharp2021 Mitchell Parzen Point Quadratic Robidoux RobidouxSharp Sinc SincFast Spline CubicSpline Triangle Welch
```

主なフィルターは `Lanczos`、`Mitchell`、`Catrom`、`Triangle`、`Box`、`Point` である。`-filter` を指定しない `-resize` は拡大するとき、またはアルファチャンネルやパレットを持つ画像では `Mitchell`、それ以外の縮小では `Lanczos` を使う（`ResizeImage` のソースの分岐）。

`-filter` は設定なので、`-resize` より前に書く。細い線が並んだ柵の部分を切り出して、`Point`（最も近い画素を取る）と `Lanczos` で半分に縮め、見やすいように 4 倍に拡大して並べる。

```console
$ magick scene.png -crop 60x40+112+138 +repage fence.png
$ magick fence.png -filter Point -resize 50% -sample 400% point.png
$ magick fence.png -filter Lanczos -resize 50% -sample 400% lanczos.png
$ magick point.png lanczos.png +append filters.png
```

![柵の部分を半分に縮めて 4 倍に拡大した画像。左の Point は柵の線がほとんど消え、右の Lanczos は線が残る](../images/filters.png)

## `-thumbnail`: メタデータを捨てて速く縮める

`-thumbnail` は、結果から、コメントと EXIF などのプロファイルを取り除く。サムネイルに撮影情報は要らないので、ファイルも小さくなる。

```console
$ magick phone.jpg -resize 50% resized.jpg
$ magick phone.jpg -thumbnail 50% thumb.jpg
$ magick identify -verbose resized.jpg | grep -c 'exif:'
19
$ magick identify -verbose thumb.jpg | grep -c 'exif:' || true
0
$ ls -l resized.jpg thumb.jpg | awk '{print $5, $9}'
3558 resized.jpg
3138 thumb.jpg
```

`-resize` の結果には `exif:` の行が残り、`-thumbnail` の結果にはない。

**`-thumbnail` は、EXIF の向きの情報も捨てる。** 先に `-auto-orient` で向きを直しておかないと、スマートフォンの写真が横倒しのままになる（[「EXIF と向き」](../meta/exif.md)）。

## `-sample`: 補間せずに拡大する

ドット絵を拡大するときに、補間があると輪郭がにじむ。`-sample` は元の画素をそのまま繰り返すので、境目がくっきり残る。

```console
$ magick logo.png -resize 16x16 tiny.png
$ magick tiny.png -sample 800% sample.png
$ magick tiny.png -resize 800% resize.png
$ magick sample.png resize.png +append compare-sample.png
```

![16×16 に縮めたロゴを 800% に拡大した画像。左は -sample で画素が角張り、右は -resize で輪郭がなめらかにぼける](../images/compare-sample.png)

## 明るさを保って縮める

`-resize` は、既定では画素の値をそのまま平均する。値はガンマで折り曲げて保存されているので、明暗の細かい模様を縮めると、全体が暗くなる。黒と白の画素を一つに縮めて確かめる。

```console
$ magick -size 1x1 xc:black -size 1x1 xc:white +append bw.png
$ magick bw.png -filter Box -resize '1x1!' -format '%[pixel:p{0,0}]\n' info:
gray(50%)
$ magick bw.png -colorspace RGB -filter Box -resize '1x1!' -colorspace sRGB -format '%[pixel:p{0,0}]\n' info:
srgb(73.5357%,73.5357%,73.5357%)
```

一つ目は黒と白の中間の値、50% 灰色になる。二つ目はリニアな色空間に直してから縮め、元に戻したもので、光の強さとして平均した 73.5% の灰色になる。ImageMagick 7 で `-colorspace RGB` と書くとリニアな RGB を表し、ガンマのある sRGB は `sRGB` と書く。細かい縞や文字を縮めたときに明るさが違って見えるときは、リニアな空間で縮める。

## `-liquid-rescale`: 内容に合わせて縦横比を変える

`-liquid-rescale` は、画像の中の目立たない部分を優先して削り、縦横比を変える。人物や建物のような目立つものを、あまり歪めずに残せる。

```console
$ magick scene.png -liquid-rescale '60x100%!' liquid.png
$ magick identify liquid.png
liquid.png PNG 192x200 192x200+0+0 8-bit sRGB 5980B 0.000u 0:00.000
```

![幅を 60% にした風景。家と木の形はほとんど変わらず、何もない空と丘の幅が詰められている](../images/liquid.png)

この操作には、`liblqr` を組み込んだビルドが要る。`magick -version` の `Delegates (built-in)` に `lqr` がなければ使えない。
