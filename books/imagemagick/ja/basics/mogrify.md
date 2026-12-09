# `magick mogrify`: 複数の画像をまとめて処理する

フォルダにある写真すべての幅をそろえたい。`magick` を一枚ずつ呼ぶ代わりに、`magick mogrify` にファイルを並べて渡せば、全部に同じ加工が掛かる。

```console
$ mkdir shots
$ cp scene.png photo.jpg shots/
$ magick mogrify -resize 50% shots/*.png shots/*.jpg
$ magick identify shots/scene.png shots/photo.jpg
shots/scene.png PNG 160x100 160x100+0+0 8-bit sRGB 7148B 0.000u 0:00.000
shots/photo.jpg JPEG 160x100 160x100+0+0 8-bit sRGB 4809B 0.000u 0:00.000
```

使い方は `magick` と同じだが、出力のファイル名を書かない。加工した結果は元のファイルに書き戻される。

**`magick mogrify` は、確認なしで元のファイルを上書きする。** 元に戻す方法はないので、試すときは先にコピーを作る。

## `-path`: 別のディレクトリに書く

元のファイルを残したいときは、`-path` で出力先のディレクトリを決める。

```console
$ mkdir small
$ magick mogrify -path small -resize 25% scene.png photo.jpg
$ magick identify scene.png small/scene.png
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
small/scene.png PNG 80x50 80x50+0+0 8-bit sRGB 3560B 0.000u 0:00.000
```

`scene.png` は 320×200 のまま残り、`small/scene.png` が 80×50 で書かれた。`-path` で指定するディレクトリは、あらかじめ作っておく。ないと、書き込みに失敗する。

```console
$ magick mogrify -path no-such-dir -resize 25% scene.png
mogrify: unable to open image 'no-such-dir/scene.png': No such file or directory @ error/blob.c/OpenBlob/3727.
mogrify: WriteBlob Failed `no-such-dir/scene.png' @ error/png.c/MagickPNGError/1308.
```

## `-format`: 形式を変えて書く

`-format` で出力の形式を決めると、拡張子を変えた新しいファイルができ、元のファイルはそのまま残る。

```console
$ magick mogrify -format webp -quality 80 scene.png photo.jpg
$ ls scene.* photo.*
photo.jpg
photo.webp
scene.png
scene.webp
```

`-path` と組み合わせると、別のディレクトリに別の形式で書ける。

```console
$ magick mogrify -path small -format png photo.jpg
$ ls small
photo.jpg
photo.png
scene.png
```

## 一枚ずつ呼ぶ場合との違い

`magick mogrify` は、出力のファイル名を自由に決められない。`photo.jpg` から `photo-small.jpg` を作るような、名前の付け替えがしたいときは、シェルのループで `magick` を一枚ずつ呼ぶ。

```console
$ for f in scene.png photo.jpg; do magick "$f" -resize 25% "small-$f"; done
$ ls small-*
small-photo.jpg
small-scene.png
```

処理の内容が同じなら、結果は `magick mogrify` と変わらない。ファイル名の付け方で選ぶとよい。

ファイル名のパターンと、読み込む画像の指定（`photo.jpg[0]` や `'*.png'` のような書き方）は、[「入力と出力のファイル名」](../cli/filenames.md)にまとめてある。
