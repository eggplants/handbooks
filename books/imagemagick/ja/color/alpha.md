# `-alpha` / `-background` / `-flatten`: 透明を扱う

ロゴの PNG は、角の外側が透明である。この透明を、ほかの形式に渡すとき、白い背景に載せたいとき、色を指定して透明にしたいときの扱いを見る。

画素の透明さは赤・緑・青に加わる 4 つ目のチャンネル、アルファチャンネルが持つ。値が最大なら不透明で、0 なら完全に透明である。透明な部分があるかどうかは、`%[opaque]` で確かめる。

```console
$ magick identify -format '%f: opaque=%[opaque]\n' logo.png scene.png
logo.png: opaque=False
scene.png: opaque=True
```

`logo.png` は透明な画素を持つので `False`、`scene.png` はすべて不透明なので `True` である。

## `-background` と `-flatten`: 背景色で埋める

透明な画像を、白い背景に載せた不透明な画像にするには、`-background` で色を決めて、`-flatten` を使う。

```console
$ magick logo.png -background white -flatten flat.png
$ magick flat.png -format '%[opaque] %[pixel:p{0,0}]\n' info:
True srgb(255,255,255)
```

`-flatten` は、リストにある画像を、`-background` の色の上へ順に重ねて、一枚にまとめる操作である。透明だった角の外側が白で埋まった。

![透明なロゴを、白い背景を指定して平らにすると、角の外側が白になる。そのまま透明を外すと、透明の下にあった黒が現れる](../images/alpha-flatten.svg)

同じことは `-alpha remove` でもできる。

```console
$ magick logo.png -background white -alpha remove remove.png
$ magick compare -metric AE flat.png remove.png null:
0 (0)
```

`compare` が 0 を出したので、二つの結果は同じである。違いは複数の画像を持つリストに掛けたときに出る。`-flatten` はリストの画像を一枚にまとめるが、`-alpha remove` は、画像ごとに背景色で埋めて、枚数を変えない。

**複数のフレームを持つ画像に `-flatten` を掛けると、フレームが 1 枚に重なる。** アニメーション GIF のようにフレームを残したいときは、`-alpha remove` を使う。

```console
$ magick -size 40x30 xc:red xc:green xc:blue three.gif
$ magick three.gif -flatten flatten.gif
$ magick three.gif -background white -alpha remove remove.gif
$ magick identify flatten.gif remove.gif
flatten.gif GIF 40x30 40x30+0+0 8-bit sRGB 2c 74B 0.000u 0:00.000
remove.gif[0] GIF 40x30 40x30+0+0 8-bit sRGB 2c 0.000u 0:00.000
remove.gif[1] GIF 40x30 40x30+0+0 8-bit sRGB 2c 0.000u 0:00.000
remove.gif[2] GIF 40x30 40x30+0+0 8-bit sRGB 2c 213B 0.000u 0:00.000
```

`-flatten` では赤、緑、青の 3 フレームが重なって 1 フレームになり、`-alpha remove` では 3 フレームのまま残った。

## `-alpha off`: 透明を外す

`-alpha off` は、アルファチャンネルを使わないことにする。画素の色は書き換えないので、透明だった部分には、その下にあった色が現れる。

```console
$ magick logo.png -alpha off off.png
$ magick off.png -format '%[pixel:p{0,0}]\n' info:
srgb(0,0,0)
```

透明な角の下には黒が隠れていた。透明を持てない JPEG に書くと黒くなるのは、この色が出るからである（[「`magick`: 形式を変換する」](../basics/convert.md)）。白い背景に載せたいときは、`-alpha off` ではなく、`-background white -alpha remove` か `-background white -flatten` を使う。

## `-alpha` の値

`-alpha` の値の使い方を、ロゴで試した結果を表に並べる。左上の角（透明）と、中央付近の青い画素（不透明）での値である。

| 値と働き | 左上の角 | 青い画素 |
|---|---|---|
| `set`: アルファチャンネルがなければ、不透明で作る。あれば何もしない | `srgba(0,0,0,0)` | `srgba(63,123,220,1)` |
| `off`: アルファチャンネルを使わない | `srgb(0,0,0)` | `srgb(63,123,220)` |
| `opaque`: 全画素を不透明にする（色はそのまま） | `srgba(0,0,0,1)` | `srgba(63,123,220,1)` |
| `transparent`: 全画素を透明にする | `srgba(0,0,0,0)` | `srgba(0,0,0,0)` |
| `extract`: アルファの値を灰色の画像として取り出す | `srgb(0,0,0)` | `srgb(255,255,255)` |

`extract` で取り出した灰色の画像は、白が不透明、黒が透明を表すマスクである。マスクを使って切り抜く方法は、[「`-composite` / `-compose`: 画像を重ねる」](../compose/composite.md)で説明する。

## `-transparent`: 色を透明にする

白い背景の画像から、背景だけを透明にしたい。`-transparent` に色を渡すと、その色の画素が透明になる。近い色も含めるには、`-fuzz` で許す幅を決める。

```console
$ magick flat.png -fuzz 5% -transparent white all.png
$ magick all.png -format '角=%[pixel:p{0,0}] A=%[pixel:p{64,40}]\n' info:
角=srgba(0,0,0,0) A=srgba(0,0,0,0)
```

角が透明になったが、ロゴの白い文字 `A` まで透明になってしまった。画像の中の白をすべて同じに扱うからである。外側の背景だけを透明にするには、端から塗りつぶす `-floodfill` を使う。

```console
$ magick flat.png -alpha set -fill none -fuzz 5% -floodfill +0+0 white outer.png
$ magick outer.png -format '角=%[pixel:p{0,0}] A=%[pixel:p{64,40}]\n' info:
角=srgba(0,0,0,0) A=srgba(255,255,255,1)
```

`-floodfill +0+0 white` は、左上の位置から、白に近い色がつながっている範囲だけを `-fill` の色（`none` は透明）で塗る。`A` の文字は、背景とつながっていないので残る。二つの結果を黄色の背景に載せて見比べる。

```console
$ magick all.png outer.png -background '#ffd23f' -alpha remove +append transparent.png
```

![黄色の背景に載せた二つのロゴ。左は文字 A まで透明になって穴があき、右は A が白いまま残っている](../images/transparent.png)

`-fill none` の `none` は透明を表す色の名前である（[「色の書き方」](../cli/colors.md)）。`-alpha set` を先に置くのは、アルファチャンネルのない画像でも透明を書けるようにするためである。
