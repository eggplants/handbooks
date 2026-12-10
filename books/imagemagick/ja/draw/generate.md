# `gradient:` / `xc:` / `pattern:`: 画像を生成する

入力のファイルがなくても、色や模様の画像は、ファイル名の代わりに `形式:引数` の形で生成できる。

| 指定 | 作るもの |
|---|---|
| `xc:色`（`canvas:色`） | 単色の画像 |
| `gradient:色1-色2` | 線形のグラデーション |
| `radial-gradient:内側-外側` | 円形のグラデーション |
| `pattern:名前` | 組み込みの模様 |
| `plasma:fractal` | 乱数で作る雲のような模様 |
| `label:` / `caption:` | 文字の画像（[「`-annotate` / `label:` / `caption:`: 文字を描く」](text.md)） |

どれも、画像の大きさを決める `-size` を、生成の指定より前に書く。

```console
$ magick -size 120x80 xc:'#3f7bdc' g1.png
$ magick -size 120x80 gradient:'#3f7bdc-#ffd23f' g2.png
$ magick -size 120x80 radial-gradient:white-'#3f7bdc' g3.png
$ magick -size 120x80 pattern:checkerboard g4.png
$ magick -seed 7 -size 120x80 plasma:fractal g5.png
$ magick g1.png g2.png g3.png g4.png g5.png +append generators.png
```

![左から、青の単色、青から黄色への線形グラデーション、白から青への円形グラデーション、市松模様、雲のような模様](../images/generators.png)

`gradient:` は、上から下へ向かう。向きを変えるには、`-define gradient:direction=` に、`East` や `NorthEast` のような方向を渡す。

```console
$ magick -size 160x60 -define gradient:direction=east gradient:'#3f7bdc-#ffd23f' east.png
$ magick east.png -format '左=%[pixel:p{0,30}] 右=%[pixel:p{159,30}]\n' info:
左=srgb(63,123,220) 右=srgb(255,210,63)
```

左が最初の色、右が 2 番目の色に近くなった。

`plasma:` は乱数で作るので、実行のたびに違う画像になる。同じ画像が欲しいときは、`-seed` で乱数の種を決める。

```console
$ magick -seed 7 -size 100x60 plasma:fractal p1.png
$ magick -seed 7 -size 100x60 plasma:fractal p2.png
$ magick compare -metric AE p1.png p2.png null:
0 (0)
```

## 組み込みの模様

`pattern:` に渡せる名前は `BRICKS`、`CHECKERBOARD`、`CIRCLES`、`CROSSHATCH`、`HEXAGONS`、`OCTAGONS`、`FISHSCALES` などと、灰色の濃さを 5% 刻みで表す `GRAY0` から `GRAY100` である。名前は大文字と小文字を区別しない。全部の一覧はソースの `coders/pattern.c` にある表で確かめられる。

## 組み込みの見本の画像

試すための画像が手元にないときは、`rose:`、`logo:`、`wizard:`、`granite:`、`netscape:` が、ファイルなしで使える。

```console
$ magick rose: rose.png
$ magick identify rose.png
rose.png PNG 70x46 70x46+0+0 8-bit sRGB 7011B 0.000u 0:00.000
```

大きさは、`rose:` が 70×46、`logo:` が 640×480、`wizard:` が 480×640、`granite:` が 128×128、`netscape:` が 216×144 である。
