# `magick`: 形式を変換する

手元の PNG をウェブに載せるために JPEG にしたい。`magick` に入力と出力のファイル名を並べて渡せば足りる。

```console
$ magick scene.png scene.jpg
$ magick identify scene.png scene.jpg
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
scene.jpg JPEG 320x200 320x200+0+0 8-bit sRGB 11476B 0.000u 0:00.000
```

出力の形式はファイル名の拡張子で決まる。`scene.jpg` という名前を渡したので JPEG で書かれた。この絵は単色の面が多く、PNG の 6394 バイトのほうが JPEG の 11476 バイトより小さい。どちらが小さくなるかは、形式の性質と絵の内容で決まる。

## 形式を明示する

拡張子と別の形式で書きたいときや、ファイルではなく標準出力へ書きたいときは、ファイル名の前に `形式:` を付ける。

```console
$ magick scene.png jpg:- | file -
/dev/stdin: JPEG image data, JFIF standard 1.01, aspect ratio, density 1x1, segment length 16, baseline, precision 8, 320x200, components 3
$ magick scene.png jpg:scene.dat
$ magick identify scene.dat
scene.dat JPEG 320x200 320x200+0+0 8-bit sRGB 11476B 0.000u 0:00.000
```

`-` は標準入力と標準出力を表す。`jpg:-` は、JPEG として標準出力へ書く指定で、`file -` はその中身を JPEG と判定した。`jpg:scene.dat` は拡張子に関係なく JPEG で書く。形式の接頭辞と `-` の詳細は[「入力と出力のファイル名」](../cli/filenames.md)にある。

JPEG の画質は、指定せず、入力も JPEG でなければ、92 で書かれる（入力が JPEG のときは、入力の推定品質が使われる。[「JPEG」](../formats/jpeg.md)）。`-quality` で変えると、数字が大きいほど画質がよく、ファイルも大きい。

```console
$ for q in 30 60 90; do magick scene.png -quality $q q$q.jpg; done
$ ls -l q30.jpg q60.jpg q90.jpg | awk '{print $5, $9}'
2580 q30.jpg
3874 q60.jpg
10383 q90.jpg
```

`-quality` の意味は形式ごとに違う。JPEG、PNG、WebP、AVIF のそれぞれは[「形式ごとの設定」](../formats/README.md)で説明する。

## 透明な画像を JPEG にする

**透明な部分を持つ PNG を JPEG にすると、透明だった部分が黒くなる。** JPEG は透明を持てないので、`magick` は透明の下にあった色（`logo.png` では黒）をそのまま書く。

```console
$ magick logo.png logo.jpg
$ magick logo.jpg -format '%[pixel:p{0,0}]\n' info:
srgb(0,0,0)
```

左上の画素が `srgb(0,0,0)`、黒である。白い背景に載せたいときは、背景色を決めてから透明を取り除く。

```console
$ magick logo.png -background white -alpha remove -alpha off logo-white.jpg
$ magick logo-white.jpg -format '%[pixel:p{0,0}]\n' info:
srgb(255,255,255)
```

`-alpha remove` が透明な部分を背景色で塗りつぶす。`-alpha off` はアルファチャンネルそのものを外す操作で、ImageMagick 6 から続く定番の書き方なので添えた。順番と理由は[「`-alpha` / `-background` / `-flatten`: 透明を扱う」](../color/alpha.md)にある。

## 上書きに確認はない

**出力のファイルがすでにあっても、`magick` は確認せずに上書きする。** 入力と出力に同じファイルを指定する間違いも防がれない。

```console
$ magick scene.png a.png
$ magick logo.png a.png
$ magick identify a.png
a.png PNG 128x128 128x128+0+0 8-bit sRGB 1815B 0.000u 0:00.000
```

二つ目のコマンドで、`a.png` は風景ではなくロゴになった。元の画像を残したいときは、別の名前か別のディレクトリに書く。

## `convert` との関係

ImageMagick 6 までの記事に出てくる `convert scene.png scene.jpg` は、`magick scene.png scene.jpg` と同じ意味である。7 では `convert` を実行すると警告が出る（[「ImageMagick とはなにか」](../intro/what-is-imagemagick.md)）。
