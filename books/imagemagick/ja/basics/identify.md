# `magick identify`: 画像の情報を見る

ブログに載せる画像が何ピクセルで何バイトあるのかを知りたいとき、画像を開く必要はない。`magick identify` にファイル名を渡せば、一画像につき一行で答えが返る。

```console
$ magick identify scene.png photo.jpg phone.jpg
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
photo.jpg JPEG 320x200 320x200+0+0 8-bit sRGB 11476B 0.000u 0:00.000
phone.jpg JPEG 200x150 200x150+0+0 8-bit sRGB 7779B 0.000u 0:00.000
```

一行には、左から順に次の項目が並ぶ。`scene.png` の行で読むと、次のとおりである。

| 項目 | 例 | 意味 |
|---|---|---|
| ファイル名 | `scene.png` | 複数の画像を持つファイルでは `three.gif[0]` のように `[番号]` が付く |
| 形式 | `PNG` | ファイルの中身から判定した形式 |
| 大きさ | `320x200` | 幅×高さ（ピクセル） |
| ページジオメトリ | `320x200+0+0` | キャンバスの大きさと、その上での画像の位置（[「`-crop` / `-trim` / `+repage`: 切り抜く」](../geometry/crop.md)で使う） |
| ビット深度 | `8-bit` | 1 チャンネルあたりのビット数 |
| 色空間 | `sRGB` | 色の表し方 |
| ファイルサイズ | `6394B` | ディスク上のバイト数 |
| 時間 | `0.000u 0:00.000` | ユーザー CPU 時間と、経過時間 |

形式は拡張子ではなく、ファイルの先頭のバイト列から決まる。PNG のファイルを `fake.jpg` という名前にしても、`identify` は `PNG` と答える。

```console
$ cp scene.png fake.jpg
$ magick identify fake.jpg
fake.jpg PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
```

`phone.jpg` は 200×150 だが、スマートフォンで縦に構えて撮った写真である。向きは画素ではなく EXIF の `Orientation` という項目に入っていて、`identify` が見せる大きさには反映されない。

## `-format`: 必要な項目だけを出す

一行の出力は人が読むには足りるが、スクリプトから使うには、欲しい項目だけを出したい。`-format` に `%` で始まる指定を並べると、その形で出力する。

```console
$ magick identify -format '%f: %wx%h, %b\n' scene.png photo.jpg
scene.png: 320x200, 6394B
photo.jpg: 320x200, 11476B
$ magick identify -format '%[orientation]\n' phone.jpg
RightTop
```

`%f` はファイル名、`%w` と `%h` は幅と高さ、`%b` はファイルサイズ、`%[orientation]` は EXIF の向きである。使える指定は[「`-format`: パーセントエスケープで情報を取り出す」](../cli/escapes.md)に一覧がある。出力の末尾の改行は自動では付かないので、`\n` を書く。

## `-verbose`: すべてを出す

`-verbose` を付けると、色の統計、EXIF のタグ、ファイルの設定まで、数十行から数百行が出る。出力が長いので、`grep` で必要な行に絞って使うことが多い。

```console
$ magick identify -verbose phone.jpg | grep -E '^  (Format|Geometry|Colorspace|Orientation|Filesize):|exif:(Make|Model|DateTimeOriginal)'
  Format: JPEG (Joint Photographic Experts Group JFIF format)
  Geometry: 200x150+0+0
  Colorspace: sRGB
  Orientation: RightTop
    exif:DateTimeOriginal: 2026:11:03 14:21:05
    exif:Make: Acme
    exif:Model: Acme Phone 3
  Filesize: 7779B
```

`exif:` で始まる行は `-strip` で消さない限りファイルに残る撮影情報である（[「EXIF と向き」](../meta/exif.md)）。

## 読めないファイルとフレームの数

画像として読めないファイルを渡すと、エラーを出して終了コード 1 で終わる。

```console
$ echo hello > notes.dat
$ magick identify notes.dat
identify: no decode delegate for this image format `notes.dat' @ error/constitute.c/ReadImageInternal/739.
```

GIF や PDF のように複数の画像を持つファイルでは、一つずつ行が出る。

```console
$ magick -size 40x30 xc:red xc:green xc:blue three.gif
$ magick identify three.gif
three.gif[0] GIF 40x30 40x30+0+0 8-bit sRGB 2c 0.000u 0:00.000
three.gif[1] GIF 40x30 40x30+0+0 8-bit sRGB 2c 0.000u 0:00.000
three.gif[2] GIF 40x30 40x30+0+0 8-bit sRGB 2c 213B 0.000u 0:00.000
```

`three.gif[0]` から `three.gif[2]` が三つのフレームで、`[` `]` の中の番号は 0 から数える。ファイルサイズは最後のフレームの行にだけ出る。色空間のあとの `2c` はパレットの大きさ（色数）である。GIF のようにパレットを持つ画像と、256 色以下で保存された PNG、グレースケールの画像に付き、色数が多い普通のカラー画像には付かない。

**`magick identify` は、`-format` を付けるとヘッダーだけでなく画素まで読む。** 幅と高さだけがほしい大きな画像では、`-ping` を添えると速くなる。測り方は[「大きな画像を速く処理する」](../performance/large-images.md)にある。
