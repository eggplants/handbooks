# ブログ用の写真を整える

スマートフォンで撮った写真を、そのままブログに載せると、困ることが 4 つある。表示する環境によって横向きに見える、必要以上に大きい、撮影した場所が公開される、ファイルが重い。どれも、1 本のコマンドで直せる。

## 素材を用意する

手元に写真がないので、見本の `phone.jpg`（200×150）を 12 倍に拡大して、ノイズを足し、スマートフォンの写真に近い 2400×1800 の JPEG にする。

```console
$ magick -seed 7 phone.jpg -resize 1200% -attenuate 0.3 +noise Gaussian -quality 95 shot.jpg
$ magick identify -format '%f: %wx%h、%b\n' shot.jpg
shot.jpg: 2400x1800、2.89331MB
$ exiftool -s -Orientation -Model -GPSLatitude -GPSLongitude shot.jpg
Orientation                     : Rotate 90 CW
Model                           : Acme Phone 3
GPSLatitude                     : 35 deg 0' 0.00" N
GPSLongitude                    : 135 deg 0' 0.00" E
```

`shot.jpg` は、画素が 2400×1800 の横長のまま、EXIF に「時計回りに 90 度回して表示する」という向きが書かれている。撮影した機種と、位置情報も付いている。EXIF の読み方は[「EXIF と向き」](../meta/exif.md)にある。

## 1 本のコマンドで整える

```console
$ magick shot.jpg -auto-orient -resize '1200x>' -strip -interlace Plane -sampling-factor 4:2:0 -quality 82 web.jpg
```

オプションの役目は次のとおりである。

| オプション | 役目 |
|---|---|
| `-auto-orient` | EXIF の向きに合わせて画素を回し、向きの記録を消す |
| `-resize '1200x>'` | 幅が 1200 ピクセルを超えるときだけ縮める。小さい画像は、そのままにする |
| `-strip` | EXIF（位置情報を含む）、色のプロファイル、コメントを消す |
| `-interlace Plane` | プログレッシブ JPEG にする。読み込みの途中で、全体がぼんやり先に見える |
| `-sampling-factor 4:2:0` | 色の情報を間引いて、ファイルを小さくする |
| `-quality 82` | 品質を決める。82 はこの例で選んだ値で、写真に合わせて調整する |

それぞれの詳しい挙動は[「EXIF と向き」](../meta/exif.md)、[「`-resize`: 大きさを変える」](../basics/resize.md)、[「JPEG」](../formats/jpeg.md)にある。

直ったかどうかを確かめる。

```console
$ magick identify -format '%f: %wx%h、向き %[orientation]、品質 %Q、%b\n' shot.jpg web.jpg
shot.jpg: 2400x1800、向き RightTop、品質 95、2.89331MB
web.jpg: 1200x1600、向き Undefined、品質 82、131659B
$ exiftool -s -Orientation -Model -GPSLatitude web.jpg
$ magick identify -verbose web.jpg | grep Interlace
  Interlace: JPEG
```

`web.jpg` は、1200×1600 の縦長の画像になり、ファイルは 2.9MB から約 130KB に減った。向きの記録がなくなり、`exiftool` は何も出さない。位置情報も機種も残っていない。ここでの 130KB は拡大とノイズで作った素材での値で、実際の写真では写りによって変わる。

```console
$ magick \( shot.jpg -resize x240 \) \( web.jpg -resize x240 \) -bordercolor white -border 8 -background white +append compare.png
```

![左は、EXIF を読まない表示環境で見た元の写真で、横向きに倒れている。右は整えたあとの写真で、まっすぐ立っている](../images/blog-compare.png)

## まとめて処理する

フォルダの写真に同じ処理を掛けるには、`magick mogrify` に `-path` を付ける。`-path` を付けると、元のファイルは変わらず、指定したフォルダに同じ名前で書かれる（[「`magick mogrify`: 複数の画像をまとめて処理する」](../basics/mogrify.md)）。

```console
$ mkdir -p src web
$ cp shot.jpg src/a.jpg
$ cp photo.jpg src/b.jpg
$ magick mogrify -path web -auto-orient -resize '1200x>' -strip -interlace Plane -sampling-factor 4:2:0 -quality 82 src/*.jpg
$ magick identify -format '%f: %wx%h、%b\n' src/*.jpg web/*.jpg
a.jpg: 2400x1800、2.89331MB
b.jpg: 320x200、11476B
a.jpg: 1200x1600、131659B
b.jpg: 320x200、5779B
```

`b.jpg` は、もともと幅が 320 ピクセルなので、縮められずに、`-strip` と再圧縮だけが掛かった。`>` を付けない `-resize 1200x` だと、この画像は 1200 ピクセルに引き伸ばされる。

## 色のプロファイルは、消す前に変える

`-strip` は、色のプロファイルも消す。sRGB の写真なら、消しても色は変わらない。ウェブでは、プロファイルのない画像を sRGB として扱うのが普通だからである。

別の色空間のプロファイルが付いた写真は、先に sRGB に変換してから、`-strip` で消す。プロファイルのある写真の例として、CMYK の JPEG を作り、2 通りの順で処理して、元の `photo.jpg` と比べる。`sRGB.icm` と `cmyk.icm` の入手は[「`-colorspace` / `-profile`: 色空間とプロファイル」](../color/colorspace.md)にある。

```console
$ magick photo.jpg -profile sRGB.icm -profile cmyk.icm -quality 92 cmyk.jpg
$ magick cmyk.jpg -profile sRGB.icm -strip ok.jpg
$ magick cmyk.jpg -strip -profile sRGB.icm bad.jpg
$ magick identify -format '%f: %[colorspace]\n' cmyk.jpg ok.jpg bad.jpg
cmyk.jpg: CMYK
ok.jpg: sRGB
bad.jpg: CMYK
$ magick compare -metric RMSE ok.jpg photo.jpg null:
1602.31 (0.0244497)
$ magick compare -metric RMSE bad.jpg photo.jpg null:
39304.3 (0.599745)
```

先に `-profile sRGB.icm` で変換した `ok.jpg` は sRGB になり、元の `photo.jpg` との差が小さい（括弧の中が 0〜1 に直した値で、約 0.02）。先に `-strip` した `bad.jpg` は、プロファイルが消えてから変換しようとしたため、CMYK のままで、差が大きい（約 0.6）。**`-strip` は、色を変換する操作より後ろに書く。**
