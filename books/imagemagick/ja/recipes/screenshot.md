# スクリーンショットに影と余白を付ける

画面を切り取ったままの画像は記事の背景に溶け込んで、どこからが画像なのか分かりにくい。角を丸め、影を落とし、周りに余白を取ると、画像の輪郭がはっきりする。ここでは、3 つの手順を 1 つずつ確かめてから、1 本のスクリプトにまとめる。画像にはスクリーンショットの代わりに、見本の `scene.png`（320×200）を使う。

## 角を丸める

丸めた角を持つ白い四角形を、マスクとして描き、元の画像の不透明度に使う。マスクは元の画像を複製して黒で塗りつぶし、その上に白い角丸の四角形を描いて作る。四角形の大きさは `%[fx:w-1]` と `%[fx:h-1]` で、画像の幅と高さから決める。

```console
$ magick scene.png \( +clone -fill black -colorize 100 -fill white -draw 'roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 14,14' \) -alpha off -compose CopyAlpha -composite rounded.png
$ magick rounded.png -format '角 %[pixel:p{0,0}]、中央 %[pixel:p{160,100}]\n' info:
角 srgba(0,0,0,0)、中央 srgba(165,199,217,1)
```

`-compose CopyAlpha` の `-composite` は 2 枚目の画像（マスク）の明るさを、1 枚目の不透明度に写す。白い部分は不透明に、黒い部分は透明になる。左上の角は透明（アルファが 0）で、中央は不透明（アルファが 1）になった。古い資料にある `copy_opacity` は、同じ演算子の別名である。`roundrectangle 0,0 319,199 14,14` の最後の 2 つの数が角の丸みの半径である。

## 影を落とす

`-shadow` は、画像の不透明度から、ぼかした影を作る。値は `不透明度の割合xぼかしの大きさ+横のずれ+縦のずれ` である。

**影の色は `-background` で決まる。** 画像の複製に影を作らせ、`+swap` で影を下に回して、`-layers merge` で重ねる（[「画像リストと丸括弧」](../cli/image-list.md)）。

```console
$ magick rounded.png \( +clone -background '#2b3a67' -shadow 50x8+0+8 \) +swap -background none -layers merge +repage shadowed.png
$ magick identify -format '%f: %wx%h\n' rounded.png shadowed.png
rounded.png: 320x200
shadowed.png: 352x232
```

影のぼかしの分だけ、画像が大きくなった（320×200 が 352×232）。影の色には真っ黒でなく、背景に合わせた暗い青を使っている。

## 余白と背景を付ける

`-border` で周りに透明な余白を足し、最後に背景色の上に重ねて、透明な部分を埋める。

```console
$ magick shadowed.png -bordercolor none -border 40 -background '#eef2f8' -alpha remove -alpha off framed.png
$ magick identify -format '%f: %wx%h\n' framed.png
framed.png: 432x312
```

## つなぐと画像が壊れる場合

ここまでの 3 つを、1 本のコマンドにつなぐ。

**`-compose` は設定なので、一度書くと、あとの操作にも効き続ける。** `-compose over` で戻さずにつなぐと、影を重ねる `-layers merge` まで `CopyAlpha` に従い、画像が壊れる。

```console
$ magick scene.png \( +clone -fill black -colorize 100 -fill white -draw 'roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 14,14' \) -alpha off -compose CopyAlpha -composite \( +clone -background '#2b3a67' -shadow 50x8+0+8 \) +swap -background none -layers merge +repage broken.png
$ magick broken.png -format '中央 %[pixel:p{160,100}]\n' info:
中央 graya(0,1)
```

画像の中央が元の水色ではなく、黒（`graya(0,1)`）になった。マスクを使う操作の直後に、`-compose over` を書く。

```console
$ magick scene.png \( +clone -fill black -colorize 100 -fill white -draw 'roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 14,14' \) -alpha off -compose CopyAlpha -composite -compose over \( +clone -background '#2b3a67' -shadow 50x8+0+8 \) +swap -background none -layers merge +repage fixed.png
$ magick fixed.png -format '中央 %[pixel:p{160,100}]\n' info:
中央 srgba(159,196,218,1)
```

設定と操作の順序は、[「オプションの順番: 設定と操作」](../cli/order.md)で扱った。

## スクリプトにする

`%[fx:w-1]` を使うと、画像の大きさを、シェルで調べずに済む。入力と出力のファイル名を受け取るスクリプトにする。縦長の写真にも使えるように、`-auto-orient` を先頭に置く。

```console
$ cat > frame.sh <<'EOF'
#!/bin/sh
# 使い方: frame.sh 入力 出力
magick "$1" -auto-orient \
  \( +clone -fill black -colorize 100 -fill white -draw 'roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 14,14' \) \
  -alpha off -compose CopyAlpha -composite -compose over \
  \( +clone -background '#2b3a67' -shadow 50x8+0+8 \) +swap -background none -layers merge +repage \
  -bordercolor none -border 40 -background '#eef2f8' -alpha remove -alpha off \
  "$2"
EOF
$ sh frame.sh scene.png frame-landscape.png
$ sh frame.sh phone.jpg frame-portrait.png
$ magick identify -format '%f: %wx%h\n' frame-landscape.png frame-portrait.png
frame-landscape.png: 432x312
frame-portrait.png: 262x312
$ magick frame-landscape.png frame-portrait.png -background '#eef2f8' +append frames.png
```

![ごく薄い青みがかった背景の上に、角の丸い風景の画像と、縦長の画像が並ぶ。どちらも下側に、やわらかい影が落ちている](../images/frames.png)

マスクの大きさを、`-auto-orient` のあとの画像から決めるので、向きを直した縦長の写真でも、四隅がそろって丸くなる。

## 背景を透明のままにする

記事の背景が決まっていないときは、最後の `-background … -alpha remove -alpha off` を外す。影は半透明のまま残り、どんな背景の上でも使える。

```console
$ magick shadowed.png -bordercolor none -border 40 transparent-frame.png
$ magick transparent-frame.png -format '角 %[pixel:p{2,2}]\n' info:
角 srgba(0,0,0,0)
```

角の画素がアルファ 0 の透明のままである。
