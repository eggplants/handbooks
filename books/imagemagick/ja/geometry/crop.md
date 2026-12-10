# `-crop` / `-trim` / `+repage`: 切り抜く

写真の一部だけを使いたい。`-crop` に、切り出す領域の大きさと、左上の位置を渡す。

```console
$ magick scene.png -crop 100x80+110+60 crop.png
$ magick identify crop.png
crop.png PNG 100x80 320x200+110+60 8-bit sRGB 179c 1410B 0.000u 0:00.000
```

画像は 100×80 になったが、ページジオメトリには `320x200+110+60` が残っている。元の 320×200 のキャンバスの `+110+60` の位置を切り出した、という記録である。

## `+repage`: キャンバスの記録を消す

記録が残っていても、画像をそのまま見るぶんには困らない。次の操作がキャンバスを使うときに、結果が変わる。

```console
$ magick scene.png -crop 100x80+110+60 -flatten flat.png
$ magick identify flat.png
flat.png PNG 320x200 320x200+0+0 8-bit sRGB 180c 1640B 0.000u 0:00.000
```

`-flatten` は、キャンバスの大きさに画像を載せて、一枚にまとめる操作である。切り出した 100×80 を、元の位置のまま 320×200 に載せたので、切り抜いたはずの画像が、広いキャンバスの中に浮かんでいる。

![320×200 のキャンバスに、切り出した 100×80 の領域が元の位置で載っている](../images/flat.png)

**`-crop` のあとには `+repage` でキャンバスの記録を消す。** 記録は 100×80 のキャンバスに更新される。

```console
$ magick scene.png -crop 100x80+110+60 +repage clean.png
$ magick identify clean.png
clean.png PNG 100x80 100x80+0+0 8-bit sRGB 179c 1382B 0.000u 0:00.000
```

`-rotate` や `-trim` もキャンバスの記録を変える。操作のあとで画像の大きさが思ったのと違うときは、`+repage` を試す。

![キャンバスの上の画像を切り抜くと、画像は小さくなるが、元のキャンバスの大きさと位置が記録に残る](../images/canvas.svg)

## 領域を切り出す

`-crop 幅x高さ+X+Y` が基本である。`-gravity` を先に決めると、位置の基準が左上から変わる。真ん中を切り出すには、次のように書く。

```console
$ magick scene.png -gravity center -crop 160x160+0+0 +repage center.png
$ magick identify center.png
center.png PNG 160x160 160x160+0+0 8-bit sRGB 4065B 0.000u 0:00.000
```

オフセットを省いて `-crop 160x160` だけを書くと、領域の位置を決めずに、画像全体をその大きさのタイルに分ける。

## タイルに分割する

`-crop 100x100` は、100×100 のタイルを、左上から順に並べて切り出す。画像の端が余れば、小さなタイルになる。

```console
$ magick scene.png -crop 100x100 +repage tile-%d.png
$ magick identify -format '%f:%wx%h ' tile-*.png
tile-0.png:100x100 tile-1.png:100x100 tile-2.png:100x100 tile-3.png:20x100 tile-4.png:100x100 tile-5.png:100x100 tile-6.png:100x100 tile-7.png:20x100
```

320×200 を 100×100 で分けると、横に 4 列、縦に 2 行の 8 枚ができ、右端の列だけが 20 ピクセル幅になった。連番のファイル名は[「入力と出力のファイル名」](../cli/filenames.md)で説明した形である。

## `-trim`: 余白を取り除く

`-trim` は、画像の四隅と同じ色の領域を、周りから取り除く。ロゴの透明な縁を取るときなどに使う。

```console
$ magick logo.png -trim trim.png
$ magick identify trim.png
trim.png PNG 112x112 128x128+8+8 8-bit sRGB 1795B 0.000u 0:00.000
```

128×128 のロゴは 112×112 になった。`128x128+8+8` が、元のキャンバスの記録である。縁の色に近いが違う色が混ざっているときは、`-fuzz` で許す幅を決める（[「色の書き方」](../cli/colors.md)）。

## `-shave` / `-chop`: 端や帯を削る

`-shave` は、四辺から決まった幅を削る。`-chop` は、画像の途中の行や列を切り取って、残りをつなげる。

```console
$ magick scene.png -shave 10x20 -format '%wx%h\n' info:
300x160
$ magick scene.png -chop 20x0+100+0 -format '%wx%h\n' info:
300x200
```

一つ目は左右から 10、上下から 20 を削って 300×160 になった。二つ目は `+100` の位置から幅 20 の列を取り除いて、300×200 になった。
