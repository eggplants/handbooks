# `-extent` / `-border` / `-gravity`: キャンバスと余白

ウェブサイトのサムネイルを、全部 160×160 の正方形にそろえたい。元の画像の縦横比はまちまちで、`-resize 160x160` は、枠に収めるだけで、正方形にはならない。方法は二つある。余白を足して正方形にするか、はみ出す部分を切り落として正方形にするかである。

```console
$ magick scene.png -resize 160x160 -background '#ffd23f' -gravity center -extent 160x160 pad.png
$ magick scene.png -resize '160x160^' -gravity center -extent 160x160 fill.png
$ magick pad.png fill.png +append square.png
```

![左は余白を黄色で足して正方形にしたもの、右ははみ出した左右を切り落として正方形にしたもの](../images/square.png)

左の `pad.png` は画像全体を 160×100 に縮めて、上下に黄色の余白を足した。右の `fill.png` は、短い辺が 160 になるように縮めて（`^`）、はみ出した左右を切り落とした。どちらも `-extent` で、キャンバスを 160×160 に広げ、または狭めている。

## `-extent`: キャンバスの大きさを変える

`-extent` は、画像を拡大や縮小せずに、キャンバスだけを指定した大きさにする。画像より大きければ余白ができ、小さければ切り落とされる。余白の色は `-background` で決める。

```console
$ magick logo.png -background '#ffd23f' -gravity center -extent 200x200 -format '%wx%h 左上=%[pixel:p{0,0}]\n' info:
200x200 左上=srgba(255,210,63,1)
$ magick scene.png -gravity center -extent 200x100 -format '%wx%h\n' info:
200x100
```

一つ目は、ロゴの周りに黄色の余白が付いた。二つ目は画像より小さい大きさを指定したので、真ん中の 200×100 が残った。

`-background` は設定で、`-extent` より前に書く（[「オプションの順番: 設定と操作」](../cli/order.md)）。

## `-gravity`: 位置の基準を決める

`-gravity` は、あとに続く操作が使う、位置の基準を決める。`-extent`、`-crop`、`-composite`、`-annotate` で使う。`-extent` では、画像をキャンバスのどこに置くか、`-crop` では、領域をどこから測るかが決まる。

![-gravity の九つの値。North、South、East、West と、その組み合わせ、Center がそれぞれ画像の九つの位置を指す](../images/gravity.svg)

```console
$ magick logo.png -background '#ffd23f' -gravity SouthEast -extent 200x200 -format '%[pixel:p{0,0}] %[pixel:p{199,199}]\n' info:
srgba(255,210,63,1) srgba(255,210,63,1)
```

`-gravity SouthEast` で、ロゴはキャンバスの右下に置かれ、キャンバスの左上は余白の黄色になった。右下の角（199,199）も黄色なのは、ロゴの透明な角が背景の黄色で埋まったからである。

**`-extent` は、画像の透明な部分も `-background` の色で埋める。** 透明を残したいときは、`-background none` を先に書く。

```console
$ magick logo.png -background none -gravity SouthEast -extent 200x200 -format '%[pixel:p{0,0}] %[pixel:p{199,199}]\n' info:
srgba(0,0,0,0) srgba(0,0,0,0)
```

`-gravity` を指定しないと、既定は `NorthWest`（左上）である。

## `-border` / `-bordercolor`: 縁を付ける

`-border` は、四辺に縁を足す。足す幅は、`幅x高さ` で決め、色は `-bordercolor` で決める。

```console
$ magick logo.png -bordercolor '#3f7bdc' -border 10x20 -format '%wx%h\n' info:
148x168
$ magick scene.png -border 5 -format '%wx%h\n' info:
330x210
```

左右に 10、上下に 20 を足すと、128×128 が 148×168 になる。幅だけを一つ書くと、`-border 5` のように、四辺とも同じ幅になる。

`-extent` は一方向だけ、あるいは非対称に余白を付けるのに向き、`-border` は四辺に均等に足すのに向く。
