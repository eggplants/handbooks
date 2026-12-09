# `-format`: パーセントエスケープで情報を取り出す

写真の撮影日時と機種名を、画像の幅や高さと並べて一行に出したい。`-format` に、`%` で始まる指定（パーセントエスケープ）を並べると、画像の情報が文字列に置き換わる。

```console
$ magick phone.jpg -format 'file=%f base=%t ext=%e format=%m size=%wx%h bytes=%b depth=%z quality=%Q colors=%k\n' info:
file=phone.jpg base=phone ext=jpg format=JPEG size=200x150 bytes=7779B depth=8 quality=92 colors=3040
```

`info:` は、画像を書かずに、`-format` で整えた文字列を標準出力へ書く出力先である。`identify` で同じことをするときは、`magick identify -format '…' phone.jpg` と書く。出力の末尾の改行は付かないので、`\n` を書く。

## よく使う指定

| 指定 | 内容 |
|---|---|
| `%f` | ファイル名（`phone.jpg`） |
| `%t` | 拡張子を除いたファイル名（`phone`） |
| `%e` | 拡張子（`jpg`） |
| `%m` | 形式（`JPEG`） |
| `%w`、`%h` | 幅と高さ |
| `%G` | 幅と高さを `200x150` の形にしたもの |
| `%g` | ページジオメトリ（`200x150+0+0`） |
| `%b` | ファイルサイズ（`7779B`） |
| `%z` | ビット深度 |
| `%Q` | JPEG などの画質 |
| `%k` | 画像に含まれる色の数 |
| `%n` | リストの画像の数 |
| `%p` | リストの中での番号（0 から） |
| `%A` | アルファチャンネルの状態（`Blend` や `Undefined`） |
| `%#` | 画素の内容から計算したハッシュ値（SHA-256） |
| `%%` | `%` 自身 |

## `%[ ]`: 名前で指定する

`%` の後ろに 1 文字で収まらないものは、`%[名前]` と書く。

```console
$ magick phone.jpg -format '%[colorspace] %[type] %[orientation] %[exif:Model] %[pixel:p{10,10}] %[fx:w*h]\n' info:
sRGB TrueColor RightTop Acme Phone 3 srgb(88,162,223) 30000
```

| 指定 | 内容 |
|---|---|
| `%[colorspace]` | 色空間 |
| `%[type]` | 画像の種類（`TrueColor`、`Grayscale`、`PaletteAlpha` など） |
| `%[orientation]` | EXIF の向き |
| `%[exif:Model]` | EXIF のタグ。`exif:` のあとにタグ名を書く |
| `%[pixel:p{10,10}]` | 座標 (10,10) の画素の色 |
| `%[fx:w*h]` | `-fx` の式の結果。この例は幅 × 高さ |
| `%[mean]`、`%[min]`、`%[max]` | 画素値の平均、最小、最大 |
| `%[filename:名前]` | `-set filename:名前` で設定した値 |

**画素値の統計は、ImageMagick のビルドの精度で目盛りが変わる。** Q16 では 0 から 65535 の値で返る。0 から 1 に正規化した値がほしいときは、`%[fx:mean]` を使う。

```console
$ magick phone.jpg -format '%[mean] %[fx:mean]\n' info:
41912.6 0.639545
```

## 使える場所

`-format` のほかにも、パーセントエスケープを解釈する場所がある。

`-print` は、コマンドラインの途中の画像について、文字列を標準出力へ書く。出力を書く前に確かめたいときに使う。

```console
$ magick scene.png -resize 50% -print '%f: %wx%h\n' half.png
scene.png: 160x100
```

文字を描く `-annotate` と `label:` は渡した文字列の `%` を同じ規則で置き換える。

```console
$ magick scene.png -gravity SouthEast -fill white -undercolor '#00000080' -pointsize 14 -annotate +4+4 ' %f %wx%h ' labeled.png
```

![右下に「scene.png 320x200」と描き込んだ風景の画像](../images/labeled.png)

出力のファイル名にも使える。`%[filename:名前]` を使う方法は[「入力と出力のファイル名」](filenames.md)で説明した。

`-set` で、画像にプロパティを付ける場合の値にも使える。

```console
$ magick scene.png -set comment 'resized from %wx%h' -resize 50% -format '%[comment]\n' info:
resized from 320x200
```

`-set comment` は、`-resize` を実行する前の幅と高さを記録している。このように、パーセントエスケープはその場で評価される。
