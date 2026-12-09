# サムネイルを一括で作る

一覧ページに並べるサムネイルは、元の画像の縦横比がまちまちでも、同じ大きさの正方形にそろえたい。横長の風景、縦長の写真、透明な部分のあるロゴを、同じ手順で、160×160 の JPEG にする。そのあと、1 枚から複数の大きさを作る方法と、何枚もの画像を同時に処理する方法を試す。

## 素材を用意する

縦横比の違う 4 枚を、`photos/` に置く。

```console
$ mkdir photos thumbs
$ cp scene.png photos/landscape.png
$ cp phone.jpg photos/portrait.jpg
$ magick scene.png -crop 120x200+100+0 +repage photos/tall.png
$ cp logo.png photos/logo.png
$ magick identify -format '%f: %wx%h、向き %[orientation]\n' photos/*
landscape.png: 320x200、向き Undefined
logo.png: 128x128、向き Undefined
portrait.jpg: 200x150、向き RightTop
tall.png: 120x200、向き Undefined
```

`portrait.jpg` は、画素は 200×150 の横長で、EXIF の向きだけが縦を示す。縮める前に、`-auto-orient` で向きを直しておく（[「EXIF と向き」](../meta/exif.md)）。

## 正方形に切り抜く

`-thumbnail 160x160^` は、縦横どちらも 160 ピクセル以上になるように縮める。`^` を付けると、短い辺が 160 になり、長い辺ははみ出す。はみ出した分を、`-gravity center -extent 160x160` で、中央を残して切り落とす（[「`-extent` / `-border` / `-gravity`: キャンバスと余白」](../geometry/canvas.md)）。

```console
$ magick photos/portrait.jpg -auto-orient -thumbnail 160x160^ -gravity center -extent 160x160 -quality 85 one.jpg
$ magick identify -format '%f: %wx%h\n' one.jpg
one.jpg: 160x160
```

縦長でも横長でも、結果は 160×160 になる。

## フォルダの全部に掛ける

JPEG に書くと、ロゴの透明な部分は、何も指定しなければ黒になる。`-background white -alpha remove -alpha off` で、白い背景に重ねてから書く（[「`-alpha` / `-background` / `-flatten`: 透明を扱う」](../color/alpha.md)）。

```console
$ magick mogrify -path thumbs -format jpg -auto-orient -thumbnail 160x160^ -gravity center -extent 160x160 -background white -alpha remove -alpha off -quality 85 photos/*
$ magick identify -format '%f: %wx%h\n' thumbs/*
landscape.jpg: 160x160
logo.jpg: 160x160
portrait.jpg: 160x160
tall.jpg: 160x160
```

`-format jpg` は、書き出す形式を変える。元の拡張子が `.png` のファイルも、`thumbs/` には `.jpg` で書かれる。仕上がりを一覧にして確かめる。

```console
$ magick montage -label '%f' thumbs/*.jpg -tile 4x1 -geometry +6+6 -background '#fffaf0' -depth 8 sheet.png
```

![4 枚のサムネイルが 1 行に並ぶ。風景、ロゴ、縦長の写真、縦長に切った風景の順で、どれも正方形で、下にファイル名がある](../images/thumbs-sheet.png)

## 1 枚から複数の大きさを作る

一覧用の 1 つだけでなく、小さいものと大きいものも同時に作りたいときがある。画像を読むのは 1 回で済ませ、丸括弧の中で複製を縮めて、`-write` で書き出す（[「画像リストと丸括弧」](../cli/image-list.md)）。

```console
$ magick photos/landscape.png \( +clone -thumbnail 200x -write w200.jpg +delete \) \( +clone -thumbnail 100x -write w100.jpg +delete \) -thumbnail 50x w50.jpg
$ magick identify -format '%f: %wx%h\n' w200.jpg w100.jpg w50.jpg
w200.jpg: 200x125
w100.jpg: 100x63
w50.jpg: 50x31
```

どの大きさも元の画像から縮められる。200 ピクセルの画像を、さらに縮めて 100 ピクセルにしているのではない。最後の `-thumbnail 50x` は元の画像そのものに掛かって、`w50.jpg` として書かれる。

## 何枚もの画像を同時に処理する

枚数が多く、CPU に余裕があるときは、1 枚ごとのコマンドを、`xargs -P` で並べて動かせる。1 枚の処理を、引数を 1 つ取るスクリプトにしておく。

```console
$ cat > thumb.sh <<'EOF'
#!/bin/sh
# 使い方: thumb.sh 入力ファイル（par/ に同じ名前の .jpg を書く）
name=$(basename "${1%.*}")
magick "$1" -auto-orient -thumbnail 160x160^ -gravity center -extent 160x160 \
  -background white -alpha remove -alpha off -quality 85 "par/$name.jpg"
EOF
$ mkdir par
$ find photos -type f -print0 | xargs -0 -P 4 -n 1 sh thumb.sh
$ ls par
landscape.jpg
logo.jpg
portrait.jpg
tall.jpg
```

`find -print0` と `xargs -0` の組み合わせは、ファイル名に空白があっても壊れない。`-P 4` は、同時に動かすコマンドの数である。同時に動かす数と、1 つのコマンドが使うスレッドの数の兼ね合いは、[「大きな画像を速く処理する」](../performance/large-images.md)で測っている。
