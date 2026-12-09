# `-depth` / `-colors` / `-dither`: ビット深度と減色

画像の色を粗くすると、ファイルが小さくなることがある。粗くする方法は二つある。1 色の段階を減らす `-depth` と、画像全体で使う色の数を決める `-colors` である。

## `-depth`: 1 チャンネルの段階を決める

ビット深度は赤・緑・青のそれぞれを何段階で表すかを決める。8 ビットなら 256 段階、4 ビットなら 16 段階、1 ビットなら 2 段階になる。

```console
$ magick -size 64x256 gradient:black-white grad.png
$ for d in 8 4 2 1; do magick grad.png -depth $d d$d.png; done
$ magick identify -format '%f: %k 色\n' d8.png d4.png d2.png d1.png
d8.png: 256 色
d4.png: 16 色
d2.png: 4 色
d1.png: 2 色
$ magick d8.png d4.png d2.png d1.png +append depth.png
```

![黒から白へのグラデーション。左から 8 ビット、4 ビット、2 ビット、1 ビットで、段階が粗くなるほど縞が目立つ](../images/depth.png)

段階が粗くなると、なめらかなグラデーションが縞になる。写真のような階調の多い画像は、4 ビットでも輪郭の周りがざらつく。

## 16 ビットを 8 ビットにする

PNG や TIFF は 1 チャンネル 16 ビット（65536 段階）でも保存できる。現像した写真や、計算の途中の画像で使われる。ウェブに出すときは 8 ビットで足りるので、`-depth 8` で落とす。

```console
$ magick -size 40x1024 gradient:black-white -depth 16 g16.png
$ magick g16.png -depth 8 g8.png
$ magick identify -format '%f: %z ビット、%k 色、%b\n' g16.png g8.png
g16.png: 16 ビット、1024 色、1508B
g8.png: 8 ビット、256 色、495B
```

16 ビットの 1024 段階が 8 ビットでは 256 段階になり、ファイルも小さくなる。`-depth` が決めるのは、書き出す画像の段階の数である。ImageMagick が内部で使う Q8 や Q16 とは別の話で、Q8 のビルドでは 16 ビットのまま計算できない（[「動作環境」](../intro/requirements.md)）。

## `-colors`: 色数を決める

`-colors` は、画像の色を、指定した数の代表色に置き換える。これを減色と呼ぶ。

```console
$ magick identify -format '%f: %k 色、%b\n' scene.png
scene.png: 700 色、6394B
$ magick scene.png -colors 64 c64.png
$ magick scene.png -colors 16 c16.png
$ magick identify -format '%f: %k 色、%b\n' c64.png c16.png
c64.png: 50 色、3195B
c16.png: 16 色、2801B
```

指定した数は上限で、実際の色数はそれより少ないことがある。色が少ない画像は、PNG のパレット形式で小さく保存できる。GIF は 256 色までしか持てないので、写真を GIF にするときは、減色が必ず入る。

## `-dither`: 少ない色で滑らかに見せる

色を減らすと、グラデーションに縞（バンディング）が出る。ディザは近い二色を隣り合わせの画素に混ぜて置き、目に中間の色を見せる手法である。

```console
$ magick -size 320x60 gradient:'#3f7bdc-#ffd23f' sky.png
$ magick sky.png -dither None -colors 6 sky-none.png
$ magick sky.png -dither Riemersma -colors 6 sky-r.png
$ magick sky.png -dither FloydSteinberg -colors 6 sky-fs.png
$ magick sky-none.png sky-r.png sky-fs.png -append dither.png
$ magick identify -format '%f: %b\n' sky-none.png sky-r.png sky-fs.png
sky-none.png: 614B
sky-r.png: 1250B
sky-fs.png: 1701B
```

![青から黄色へのグラデーションを 6 色に減らした画像。上はディザなしで 6 本の帯になり、中は Riemersma、下は FloydSteinberg で、帯の境目が細かい点でぼかされる](../images/dither.png)

上から、ディザなし、`Riemersma`、`FloydSteinberg` の順である。ディザを掛けると点が増えるので、PNG の圧縮が効きにくくなり、ファイルは大きくなる。

`-dither` を指定しなければ `Riemersma` が使われ、`+dither` は `-dither None` と同じである。

```console
$ magick sky.png -colors 6 sky-default.png
$ magick compare -metric AE sky-default.png sky-r.png null:
0 (0)
$ magick sky.png +dither -colors 6 sky-plus.png
$ magick compare -metric AE sky-plus.png sky-none.png null:
0 (0)
```

`compare` が 0 を出したので、二組とも画素が一致した。

## `png8:`: パレット形式で書く

`png8:` を出力のファイル名に付けると、8 ビットのパレット形式の PNG で書く。画像の色が 256 色を超えていれば、減色してから書く。

```console
$ magick scene.png png8:scene8.png
$ magick identify scene.png scene8.png
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
scene8.png PNG 320x200 320x200+0+0 8-bit sRGB 163c 4039B 0.000u 0:00.000
```

`scene8.png` の行の `163c` はパレットの色数である（[「`magick identify`: 画像の情報を見る」](../basics/identify.md)）。元の 700 色が 163 色になり、ファイルが小さくなった代わりに、色が少し変わる。
