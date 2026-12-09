# `-draw`: 図形を描く

白い画像の上に、図形をいくつか描く。`-draw` は、画像の上に、図形の種類と座標を並べた文字列で描く。

```console
$ magick -size 480x240 xc:'#fffaf0' \
  -fill '#3f7bdc' -draw 'rectangle 20,20 140,100' \
  -fill '#ffd23f' -stroke '#d9a43a' -strokewidth 4 -draw 'roundrectangle 170,20 290,100 20,20' \
  -fill '#2f9e6e' -stroke none -draw 'circle 380,60 380,100' \
  -fill none -stroke '#3b3b3b' -strokewidth 3 -draw 'line 20,140 140,220' \
  -fill '#ffe3e3' -stroke '#d9534f' -draw 'polygon 170,220 230,140 290,220' \
  -fill none -stroke '#3f7bdc' -strokewidth 4 -draw 'path "M 330,220 C 330,120 450,120 450,220"' \
  shapes.png
```

![左上から、青い長方形、黄色い角丸の長方形、緑の円。下の段は、斜めの線、赤い三角形、青い曲線](../images/shapes.png)

`-draw` の中の座標は、画像の左上が原点 `0,0` で、右が x、下が y である。`-fill` が塗りつぶす色、`-stroke` が輪郭線の色、`-strokewidth` が輪郭線の太さで、どれも設定である。`-draw` の前に書く。

**色を決めずに描くと、黒で塗りつぶされる。** `-fill` の既定が黒で、`-stroke` の既定が `none`（線なし）だからである。

```console
$ magick -size 60x40 xc:white -draw 'rectangle 10,10 50,30' -format '%[pixel:p{30,20}]\n' info:
srgba(0,0,0,1)
```

## 図形の種類

`-draw` が描ける図形は `magick -list Primitive` で確かめられる。

```console
$ magick -list Primitive | tr '\n' ' '
Alpha Arc Bezier Circle Color Ellipse Image Line Matte Path Point Polygon Polyline Rectangle RoundRectangle Text
```

よく使うものは次のとおりである。

| 図形 | 書き方 | 意味 |
|---|---|---|
| `rectangle` | `rectangle x0,y0 x1,y1` | 向かい合う 2 つの角 |
| `roundrectangle` | `roundrectangle x0,y0 x1,y1 rx,ry` | 角丸。`rx,ry` が角の丸みの大きさ |
| `circle` | `circle cx,cy x,y` | 中心と、円周上の 1 点 |
| `ellipse` | `ellipse cx,cy rx,ry 始点角,終点角` | 中心、半径二つ、描く角度（0 から 360 で全周） |
| `line` | `line x0,y0 x1,y1` | 2 点を結ぶ線 |
| `polygon` | `polygon x0,y0 x1,y1 x2,y2 …` | 点を順に結んで閉じた図形 |
| `path` | `path "M 10,10 L 50,50 …"` | SVG のパスと同じ書き方 |
| `text` | `text x,y "文字"` | 文字（次のページの `-annotate` が使いやすい） |

**円は半径ではなく、円周上の点を指定する。** 上の例の `circle 380,60 380,100` は中心 (380,60) と、円周上の (380,100) を渡したので、半径は 40 になる。

```console
$ magick -size 100x100 xc:white -draw 'circle 50,50 50,10' -format '上端=%[pixel:p{50,11}] 外=%[pixel:p{50,8}]\n' info:
上端=srgba(0,0,0,1) 外=srgba(255,255,255,1)
```

(50,10) が円周なので、その内側の (50,11) は黒く、外側の (50,8) は白い。

## 縁をなめらかにするか

図形の縁はふつう、ぼかして（アンチエイリアスして）描かれる。`+antialias` を付けると、ぼかさずに、ぎざぎざのまま描く。

```console
$ magick -size 100x100 xc:white -draw 'circle 50,50 50,10' -format '%k 色\n' info:
233 色
$ magick -size 100x100 xc:white +antialias -draw 'circle 50,50 50,10' -format '%k 色\n' info:
2 色
```

ぼかして描いた円は 233 色、ぼかさない円は白と黒の 2 色になった。ドット絵や、色数を増やしたくない画像で `+antialias` を使う。

描いた図形は、あとから描いたものが前の図形の上に重なる。`-draw` を何度も重ねて、順番に描くとよい。
