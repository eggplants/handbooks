# PDF と SVG を読む

PDF と SVG は解像度を持たないベクター形式なので、読み込むときに、画素の大きさを決める必要がある。その大きさを決めるのが `-density` である。

## PDF

PDF を読むには、Ghostscript が要る。ここでは、手元に PDF がない場合に備えて、Ghostscript で 3 ページの PDF を作る。

```console
$ printf '%%!PS\n/Helvetica findfont 48 scalefont setfont\n20 60 moveto (One) show showpage\n20 60 moveto (Two) show showpage\n20 60 moveto (Three) show showpage\n' > pages.ps
$ gs -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sPAPERSIZE=a7 -sOutputFile=pages.pdf pages.ps
$ magick "pages.pdf[0]" page.png
$ magick identify page.png
page.png PNG 210x297 210x297+0+0 8-bit Grayscale Gray 3010B 0.000u 0:00.000
```

`pages.pdf[0]` の `[0]` は 0 から数えたページ番号である。A7 の用紙は 210×297 ポイントで、既定の解像度 72 のときは、そのまま 210×297 ピクセルになった。大きく読むには、`-density` を入力のファイル名より前に書く。

```console
$ magick -density 150 "pages.pdf[0]" page150.png
$ magick identify page150.png
page150.png PNG 438x619 438x619+0+0 8-bit Grayscale Gray 5316B 0.000u 0:00.000
```

210 × 150 ÷ 72 = 437.5 と 297 × 150 ÷ 72 = 618.75 を丸めて、438×619 になった。

**`-density` を入力の後ろに書くと、読み込んだあとの画像に、解像度の値を付けるだけになる。** 大きさは変わらない。

```console
$ magick "pages.pdf[0]" -density 150 late.png
$ magick identify -format '%wx%h、解像度 %x\n' late.png
210x297、解像度 150
```

画素の数は 210×297 のままで、解像度の値だけが 150 になった。

### ページを指定する

**複数ページの PDF を、ページを指定せずに読むと、最初の 1 ページだけが読み込まれる。** ImageMagick 7.1.2-36 と Ghostscript 10.02.1 で確かめた。`magick pages.pdf out-%d.png` は、`out-0.png` 1 枚だけを書いた。

全ページを書き出すには、ページ番号を指定して、一つずつ読む。ページ数は Ghostscript で調べる。

```console
$ gs -q -dNODISPLAY -dNOSAFER -c '(pages.pdf) (r) file runpdfbegin pdfpagecount = quit'
3
$ for n in 0 1 2; do magick -density 100 "pages.pdf[$n]" page-$n.png; done
$ ls page-*
page-0.png
page-1.png
page-2.png
```

### 背景は透明になる

PDF のページは、白い背景が透明として読み込まれる。PNG に書くと、背景が透明な画像になる。

```console
$ magick page.png -format '%[pixel:p{0,0}] opaque=%[opaque]\n' info:
graya(0,0) opaque=False
```

白い背景がほしいときは、読み込む前に `-background white` を決めて、読んだあとで `-alpha remove` を付ける。

```console
$ magick -background white "pages.pdf[0]" -alpha remove page-white.png
$ magick page-white.png -format '%[pixel:p{0,0}] opaque=%[opaque]\n' info:
gray(255) opaque=True
```

![A7 の用紙に、One という文字が描かれた画像。背景は白](../images/page-white.png)

## SVG

SVG も、`-density` で大きさが決まる。SVG の基準の解像度は 96 なので、`-density 192` で 2 倍になる。

```console
$ magick identify icon.svg
icon.svg SVG 128x128 128x128+0+0 16-bit sRGB 215B 0.000u 0:00.000
$ magick -density 192 -background none icon.svg icon2x.png
$ magick identify icon2x.png
icon2x.png PNG 256x256 256x256+0+0 16-bit sRGB 9956B 0.000u 0:00.000
```

128×128 の SVG が 256×256 になった。`-density` で読み込む大きさを変えると、輪郭は鮮明なままである。一方、PNG にしてから `-resize 200%` で拡大すると、ぼやける。

SVG を読むと、背景は `-background` の色（既定は白）になる。透明にしたいときは、読み込む前に `-background none` を付ける。

```console
$ magick icon.svg -format '%[pixel:p{0,0}]\n' info:
srgba(255,255,255,1)
$ magick -background none icon.svg -format '%[pixel:p{0,0}]\n' info:
srgba(0,0,0,0)
```

使っている SVG の描画機能は `magick -list format | grep -i svg` で確かめられる。

```console
$ magick -list format | grep -i -E '^ *(SVG|MSVG|RSVG)\*? ' | cut -c1-90
     MSVG* rw+   ImageMagick's own SVG internal renderer
     RSVG* rw+   Librsvg SVG renderer (RSVG 2.58.0)
      SVG  rw+   Scalable Vector Graphics (RSVG 2.58.0)
```

ImageMagick 自前の `MSVG` と、librsvg による `RSVG` がある。この環境では `SVG` の説明に `RSVG 2.58.0` と出ているので、librsvg で描画される。

PDF と SVG には、悪意のあるファイルを渡されたときの危険がある。信頼できない入力を扱うときは、`policy.xml` で読み込みを制限する（[「`policy.xml`: 何を許すかを決める」](../config/policy.md)）。
