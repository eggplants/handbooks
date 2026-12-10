# `-level` / `-gamma` / `-brightness-contrast`: 明るさとコントラスト

全体に白っぽくて眠い写真は、暗い部分が十分に暗くなく、明るい部分も十分に明るくない。実験のために、`photo.jpg` のコントラストを意図的に落とした画像を用意する。

```console
$ magick photo.jpg +level 20%,80% flat.png
$ magick flat.png -auto-level fixed.png
$ magick flat.png fixed.png +append levels.png
$ magick identify -format '%f: 最小=%[fx:minima] 最大=%[fx:maxima]\n' photo.jpg flat.png fixed.png
photo.jpg: 最小=0.0588235 最大=1
flat.png: 最小=0.235294 最大=0.8
fixed.png: 最小=0 最大=1
```

![コントラストを落とした写真（左）を、-auto-level で直した写真（右）。右のほうが暗い部分は暗く、明るい部分は明るい](../images/levels.png)

`%[fx:minima]` と `%[fx:maxima]` は画像で最も暗い値と最も明るい値を、0 から 1 の範囲で返す。`+level 20%,80%` で、値の範囲が 0.24 から 0.8 に縮んだ。`-auto-level` は、その範囲を 0 から 1 まで引き伸ばす。

## `-level`: 範囲を指定して引き伸ばす

`-level 黒点,白点` は、黒点以下を黒に、白点以上を白にして、その間を引き伸ばす。`+level` は、これと逆に、範囲を縮める。

```console
$ magick flat.png -level 20%,80% level.png
$ magick identify -format '%f: 最小=%[fx:minima] 最大=%[fx:maxima]\n' level.png
level.png: 最小=0.0588235 最大=1
```

`+level 20%,80%` で縮めた範囲が `-level 20%,80%` で元の範囲に戻った。`-auto-level` は、画像の最小値と最大値を、黒点と白点に自動で選ぶ。写真に、完全な黒と白がないときに手早く直せる。

黒点と白点の後ろに、三つ目の値として、ガンマを書ける（`-level 10%,90%,1.2`）。

## `-gamma`: 中間の明るさだけを動かす

`-gamma` は、黒と白を動かさずに、中間の明るさだけを変える。1 より大きいと明るくなり、1 より小さいと暗くなる。

```console
$ magick photo.jpg -gamma 1.5 up.png
$ magick photo.jpg -gamma 0.7 down.png
$ magick photo.jpg up.png down.png +append gamma.png
$ magick identify -format '%f: 平均=%[fx:mean]\n' photo.jpg up.png down.png
photo.jpg: 平均=0.617125
up.png: 平均=0.714298
down.png: 平均=0.520972
```

![左から、元の写真、-gamma 1.5 で明るくした写真、-gamma 0.7 で暗くした写真](../images/gamma.png)

`%[fx:mean]` は、全画素の平均の明るさである。値が増えた `up.png` は明るく、減った `down.png` は暗い。

**`+gamma` は、画素を変えずに、画像にガンマの値を書き込むだけの操作である。** 明るさを変えたいときに間違えて使うと、何も起きない。

## `-brightness-contrast`: 明るさとコントラストを直接決める

明るさとコントラストを、`-100` から `100` の範囲の値で決める。0 は変化なしである。`明るさxコントラスト` の形で渡す。

```console
$ magick photo.jpg -brightness-contrast 20x0 bright.png
$ magick photo.jpg -brightness-contrast 0x30 contrast.png
$ magick photo.jpg bright.png contrast.png +append bc.png
$ magick identify -format '%f: 最小=%[fx:minima] 最大=%[fx:maxima] 平均=%[fx:mean]\n' bright.png contrast.png
bright.png: 最小=0.258824 最大=1 平均=0.797484
contrast.png: 最小=0 最大=1 平均=0.655495
```

![左から、元の写真、明るさを 20 上げた写真、コントラストを 30 上げた写真](../images/bc.png)

操作の中身は、明るさが加算、コントラストが傾きである。値の範囲が 0 から 1 を超える結果は、ファイルに書くときに範囲の端へ切り詰められる。

## ほかの調整

| 操作 | 働き |
|---|---|
| `-auto-level` | 画像の最小値を 0 に、最大値を 1 に引き伸ばす |
| `-normalize` | 暗い側 2%、明るい側 1% を飽和させて引き伸ばす。`-contrast-stretch 2%x1%` と同じ |
| `-sigmoidal-contrast 5x50%` | ハイライトとシャドーを飽和させずに、コントラストを上げる。`+sigmoidal-contrast` で下げる |
| `-modulate 明るさ,彩度,色相` | 100 が変化なし。`-modulate 100,0` で彩度が 0 になり、灰色になる |
| `-negate` | 色を反転する |

数字の意味は公式の説明に基づく。`-negate` は `#3f7bdc` を `#c08423`（255 から各値を引いた色）に変える。
