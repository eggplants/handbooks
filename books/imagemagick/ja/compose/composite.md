# `-composite` / `-compose`: 画像を重ねる

写真の右下に、ロゴを載せたい。下になる写真と、重ねるロゴを、この順に読み込んで、`-composite` を付ける。

```console
$ magick scene.png logo.png -gravity southeast -geometry +10+10 -composite watermark.png
$ magick identify watermark.png
watermark.png PNG 320x200 320x200+0+0 8-bit sRGB 7423B 0.000u 0:00.000
```

![風景の画像の右下に、青い角丸の正方形のロゴが重なっている](../images/watermark.png)

最初に読んだ画像が下になり、次の画像が上に重なる。結果の大きさは下の画像と同じ 320×200 のままである。

![1 枚目の風景を下にして、2 枚目のロゴを右下に重ねる。結果の大きさは 1 枚目と同じになる](../images/compose-over.svg)

位置は `-gravity` と `-geometry` で決める。`-gravity southeast` が右下を基準にし、`-geometry +10+10` が、その基準から内側へ 10 ピクセルの余白を取る。**どちらも設定なので、`-composite` より前に書く**（[「オプションの順番: 設定と操作」](../cli/order.md)）。`-gravity` を付けないと、左上が基準になる。

## `-compose`: 重ね方を選ぶ

重ね方の既定は `Over` で、上の画像を、不透明なところだけ載せる。`-compose` で、別の重ね方を選べる。`-compose` も設定なので、`-composite` より前に書く。

```console
$ magick -list compose | wc -l
79
$ magick scene.png logo.png -gravity center -composite over.png
$ magick scene.png logo.png -compose dissolve -define compose:args=50 -gravity center -composite dissolve.png
$ magick scene.png logo.png -compose multiply -gravity center -composite multiply.png
$ magick over.png dissolve.png multiply.png +append -resize 50% compose.png
```

![左から、Over でそのまま重ねた結果、Dissolve で半透明に重ねた結果、Multiply で掛け合わせた結果。左は青が濃く、中は薄く、右は暗い色になる](../images/compose.png)

使いどころの多いものを選ぶ。全部の一覧は[「`-compose` の演算子」](../appendix/compose.md)にある。

| 演算子 | 結果 |
|---|---|
| `Over` | 上の画像を、そのまま載せる。既定 |
| `Dissolve` | 上の画像を半透明にして載せる。割合は `-define compose:args=50` のように決める |
| `Multiply` | 色を掛け合わせて、暗くする。影や、背景への馴染ませに使う |
| `Screen` | 色を反転して掛け合わせて、明るくする |
| `Difference` | 色の差の絶対値を取る。同じ画像なら、ほぼ真っ黒になる |
| `Plus` | 色を足す。白に飽和しやすい |
| `CopyAlpha` | 上の画像にアルファがなければその明るさを、あればそのアルファを、下の画像のアルファにする |

## マスクで混ぜ具合を決める

`-composite` の前に 3 枚の画像を並べると、3 枚目が、混ぜ具合を決めるマスクになる。マスクの白い部分は 2 枚目が見え、黒い部分は 1 枚目が見える。灰色の部分はその濃さの割合で混ざる。

```console
$ magick -size 320x200 gradient:white-black mask.png
$ magick scene.png -size 320x200 xc:'#ffd23f' mask.png -composite masked.png
```

![風景の画像の上のほうが黄色く、下に向かって元の風景に戻っていく](../images/masked.png)

マスクの上が白いので、上の端が黄色になり、下の端はもとの風景のままになる。

## 画像の透明度を別の画像から作る

形を抜き出したマスクで、別の色の画像の形を整えることもできる。`-alpha extract` で、ロゴの透明度を灰色の画像にして、`CopyAlpha` で、黄色い画像の透明度に写す。

```console
$ magick logo.png -alpha extract logo-mask.png
$ magick -size 128x128 xc:'#ffd23f' logo-mask.png -compose CopyAlpha -composite yellow-logo.png
$ magick yellow-logo.png -format '角=%[pixel:p{0,0}] 中央=%[pixel:p{64,64}]\n' info:
角=srgba(0,0,0,0) 中央=srgba(255,210,63,1)
```

角は透明で、中央は黄色になった。ロゴと同じ形の、黄色い画像ができる。

ImageMagick 6 の `composite` コマンドは、7 でも使える。ただし、引数の順番が `composite 重ねる画像 下の画像 出力` と逆である（[「ImageMagick 6 からの移行」](../appendix/migration.md)）。
