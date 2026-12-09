# `-channel` / `-evaluate` / `-fx`: チャンネルと式

カラー画像は、赤、緑、青の三つのチャンネルが重なってできている。`-separate` は、これを一枚ずつの灰色の画像に分ける。

```console
$ magick scene.png -separate +repage sep-%d.png
$ magick identify sep-0.png sep-1.png sep-2.png
sep-0.png PNG 320x200 320x200+0+0 8-bit Grayscale Gray 256c 3521B 0.000u 0:00.000
sep-1.png PNG 320x200 320x200+0+0 8-bit Grayscale Gray 256c 3191B 0.000u 0:00.000
sep-2.png PNG 320x200 320x200+0+0 8-bit Grayscale Gray 256c 3399B 0.000u 0:00.000
$ magick sep-0.png sep-1.png sep-2.png +append -resize 50% separate.png
```

![風景の赤、緑、青のチャンネルを灰色にして並べた画像。空の青は、青のチャンネルでいちばん明るい](../images/separate.png)

左から赤、緑、青である。空は青のチャンネルでいちばん明るい。

`-combine` は、分けた画像を一枚に戻す。

```console
$ magick sep-0.png sep-1.png sep-2.png -combine comb.png
$ magick compare -metric AE scene.png comb.png null:
0 (0)
```

`compare` が 0 を出したので、元の画像と画素が一致した。

## `-channel`: 操作の対象を限る

`-channel` は設定で、あとに続く操作が働くチャンネルを決める。`+channel` で元に戻す。

```console
$ magick scene.png -channel R -evaluate set 0 +channel nored.png
$ magick nored.png -format '%[pixel:p{5,5}]\n' info:
srgb(0,161,224)
$ magick scene.png -format '%[pixel:p{5,5}]\n' info:
srgb(83,161,224)
```

赤のチャンネルだけを 0 にしたので、(5,5) の画素の赤が 83 から 0 に変わり、緑と青は変わらなかった。

![sRGB の画像の赤のチャンネルだけに操作を掛けても、緑と青は変わらない](../images/channels.svg)

`-channel` に指定できるのは、`R`、`G`、`B`、`A`、`C`、`M`、`Y`、`K` の頭文字を並べた形と、`Red`、`RGB` などの名前である。

## `-evaluate`: 画素の値を計算する

`-evaluate 演算 値` は、画素の値に、四則演算などの計算を掛ける。

```console
$ magick -list evaluate | tr '\n' ' '
Abs Add AddModulus And Cos Cosine Divide Exp Exponential GaussianNoise ImpulseNoise InverseLog LaplacianNoise LeftShift Log Max Mean Median Min MultiplicativeNoise Multiply Or PoissonNoise Pow RightShift RMS RootMeanSquare Set Sin Sine Subtract Sum Threshold ThresholdBlack ThresholdWhite UniformNoise Xor
$ magick photo.jpg -evaluate multiply 0.5 half.png
$ magick photo.jpg -evaluate add 10% add.png
$ magick identify -format '%f: 平均=%[fx:mean]\n' photo.jpg half.png add.png
photo.jpg: 平均=0.617125
half.png: 平均=0.309693
add.png: 平均=0.715538
```

`Multiply` で画像を暗く、`Add` で明るくできる。`Set`、`Threshold`、`GaussianNoise` なども並ぶ。値に `%` を付けると、最大値に対する割合になる。

## `-fx`: 式で計算する

`-fx` は、式の文字列を画素ごとに計算する。`u` が最初の画像で、`u.r` のように赤のチャンネルを取り出す。

```console
$ magick photo.jpg -fx 'u*0.5' fx.png
$ magick photo.jpg -evaluate multiply 0.5 ev.png
$ magick compare -metric AE fx.png ev.png null:
0 (0)
$ magick photo.jpg -fx '(u.r+u.g+u.b)/3' average.png
$ magick identify -format '%f: 平均=%[fx:mean]\n' photo.jpg average.png
photo.jpg: 平均=0.617125
average.png: 平均=0.617146
```

`-fx 'u*0.5'` は `-evaluate multiply 0.5` と同じ結果になった。赤、緑、青の平均を取る式は、画素ごとの平均の明るさで、灰色の画像を作る。

ここまでに使ってきた `%[fx:mean]` などの書き方も、同じ式の言語である。ほかの操作で書けるときはそれを使い、足りないときに `-fx` を使う。

式に誤りがあると、`magick` はエラーを出して終了コード 1 で終わる。

```console
$ magick photo.jpg -fx 'u*' bad.png
magick: Expected operand after operator at '' @ error/fx.c/TranslateExpression/2868.
```

式の仕様は公式サイトの「FX」のページにまとまっている。
