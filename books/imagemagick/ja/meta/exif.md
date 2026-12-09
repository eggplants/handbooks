# EXIF と向き

スマートフォンの写真には画素のほかに、撮影した日時、機種、向き、位置情報が入っている。これらはファイルの中の EXIF という領域に入っていて、画像を眺めているだけでは気づけない。ブログに載せる写真では、何が入っているかを知り、何を残して何を消すかを決める。

## EXIF を読む

`%[EXIF:*]` を `-format` に渡すと、EXIF のタグが一覧になる。

```console
$ magick identify -format '%[EXIF:*]' phone.jpg
exif:ColorSpace=65535
exif:ComponentsConfiguration=...
exif:DateTimeOriginal=2026:11:03 14:21:05
exif:ExifOffset=158
exif:ExifVersion=0232
exif:ExposureTime=1/250
exif:FlashPixVersion=0100
exif:FNumber=9/5
exif:GPSInfo=296
exif:GPSLatitude=35/1,0/1,0/1
exif:GPSLatitudeRef=N
exif:GPSLongitude=135/1,0/1,0/1
exif:GPSLongitudeRef=E
exif:GPSVersionID=....
exif:Make=Acme
exif:Model=Acme Phone 3
exif:Orientation=6
exif:PhotographicSensitivity=64
exif:ResolutionUnit=1
exif:XResolution=1/1
exif:YCbCrPositioning=1
exif:YResolution=1/1
```

行の形は `exif:タグ名=値` である。この見本の `phone.jpg` には機種（`Make`、`Model`）、撮影日時（`DateTimeOriginal`）、向き（`Orientation`）のほか、位置情報（`GPSLatitude`、`GPSLongitude`）が入っている。位置情報の値は架空で、北緯 35 度、東経 135 度である。値は度、分、秒を、分数で並べた形で書かれる。

一つのタグだけがほしいときは、タグ名を `%[exif:Model]` のように指定する。

```console
$ magick identify -format '%[exif:Model]、%[exif:DateTimeOriginal]\n' phone.jpg
Acme Phone 3、2026:11:03 14:21:05
```

ImageMagick は EXIF を、プロファイルの一つとして保持する。`-verbose` の出力で、その大きさを確かめられる。

```console
$ magick identify -verbose phone.jpg | grep 'Profile-'
    Profile-exif: 416 bytes
```

## 向きを直す

`phone.jpg` は 200×150 の横長だが、スマートフォンを縦に構えて撮った写真である。画素は横向きのまま保存され、EXIF の `Orientation` に、回して見る向きが書かれている。

```console
$ magick identify -format '%[orientation]（EXIF の値は %[exif:Orientation]）、%wx%h\n' phone.jpg
RightTop（EXIF の値は 6）、200x150
```

`RightTop` は、EXIF の値 6 の名前である。`magick -list orientation` が、1 から 8 の値の名前を、順に `TopLeft`、`TopRight`、`BottomRight`、`BottomLeft`、`LeftTop`、`RightTop`、`RightBottom`、`LeftBottom` と並べる。1 の `TopLeft` が回さずに見る向きである。

`-auto-orient` は、記録のとおりに画素を回し、`Orientation` を `TopLeft` に戻す（[「`-rotate` / `-flip` / `-flop`: 回す、裏返す」](../geometry/rotate.md)）。

```console
$ magick phone.jpg -auto-orient upright.jpg
$ magick identify -format '%[orientation]（EXIF の値は %[exif:Orientation]）、%wx%h\n' upright.jpg
TopLeft（EXIF の値は 1）、150x200
```

画素は回さずに、記録だけを書き換えたいときは、`-orient` を使う。すでに画素が正しい向きになっているのに、記録だけが古いままのファイルに使う。

```console
$ magick phone.jpg -orient TopLeft recorded.jpg
$ magick identify -format '%[orientation]、%wx%h\n' recorded.jpg
TopLeft、200x150
```

画素は 200×150 のまま、向きの記録だけが `TopLeft` になった。

## EXIF を消す

ウェブに載せる写真から、機種や位置情報を消したいときは、`-strip` を使う。EXIF だけでなく、色のプロファイルやコメントも消える。

```console
$ magick phone.jpg -strip stripped.jpg
$ magick identify -format '%[exif:*]' stripped.jpg | wc -l
0
$ magick identify -verbose stripped.jpg | grep -c 'Profile-' || true
0
```

`stripped.jpg` には、EXIF の行が 0 本で、プロファイルもない。

**`-strip` は、色のプロファイルも消す。** 色の再現を保ちたい写真では EXIF だけを消す。`+profile` に、消したいプロファイルの名前を渡す。

```console
$ magick phone.jpg -profile sRGB.icm withicc.jpg
$ magick identify -verbose withicc.jpg | grep 'Profile-'
    Profile-exif: 416 bytes
    Profile-icc: 3212 bytes
$ magick withicc.jpg +profile exif noexif.jpg
$ magick identify -verbose noexif.jpg | grep 'Profile-'
    Profile-icc: 3212 bytes
```

`+profile exif` は、EXIF だけを消し、色のプロファイルを残す。色のプロファイルの扱いは[「`-colorspace` / `-profile`: 色空間とプロファイル」](../color/colorspace.md)にある。

### 消す前に向きを直す

EXIF を消した写真は向きの記録も失う。画素が横向きのまま保存されている写真は、消したあとで、横倒しに表示される。消す前に、`-auto-orient` で画素を回しておく。

```console
$ magick phone.jpg -auto-orient -strip -resize 100x web.jpg
$ magick identify -format '%wx%h、向き %[orientation]、位置情報 %[exif:*]\n' web.jpg
100x133、向き Undefined、位置情報
```

縦長の 100×133 になり、向きの記録も位置情報も残っていない。

`-strip` を `-auto-orient` より先に書いても、7.1.2-36 では、画素が回る。読み込んだときの向きが `-strip` のあともメモリ上の画像に残るためである。一方、すでに EXIF のないファイルに `-auto-orient` を掛けても、向きの記録がないので、何も起きない。

```console
$ magick phone.jpg -strip -auto-orient first.jpg
$ magick stripped.jpg -auto-orient again.jpg
$ magick identify -format '%f: %wx%h\n' first.jpg again.jpg
first.jpg: 150x200
again.jpg: 200x150
```

向きを直せるのは、EXIF が残っているファイルを読み込んだときだけである。EXIF を消したファイルに、あとから `-auto-orient` を掛けても直らない。`-thumbnail` も、結果から EXIF を消すので、先に向きを直しておく（[「`-filter` / `-thumbnail` / `-sample`: 縮小の質と速さを選ぶ」](../geometry/resize.md)）。

## EXIF を書き換える

`-set exif:Artist` のように、タグを名指しして値を渡す指定は、出力に反映されない。

```console
$ magick phone.jpg -set exif:Artist alice artist.jpg
$ magick identify -format '%[exif:*]' artist.jpg | grep -c Artist || true
0
```

タグを書き換えたいときは、`exiftool` のような、EXIF を扱う専用のツールを使う。
