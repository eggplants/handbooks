# `-compose` の演算子

`-compose` に渡せる演算子は 7.1.2-36 では 79 個ある。名前だけでは、何が起きるのか分かりにくい。ここでは、同じ 2 枚の画像に、全部の演算子を掛けて、結果を並べる。そのあとで、公式の文書が分けている 6 つの仲間ごとに、働きを短く書く。`-composite` の使い方は[「`-composite` / `-compose`: 画像を重ねる」](../compose/composite.md)にある。

## 全部を試す

下の画像（destination）には青い正方形、重ねる画像（source）にはオレンジ色の円を使う。円は正方形の右下の角に重なる。

```console
$ magick -list compose | wc -l
79
$ magick -size 90x90 xc:none -fill '#3b7ddd' -draw 'rectangle 6,6 62,62' dst.png
$ magick -size 90x90 xc:none -fill '#e8a02f' -draw 'circle 56,56 56,24' src.png
$ mkdir ops
$ for op in $(magick -list compose); do magick dst.png src.png -compose $op -composite ops/$op.png; done
magick: invalid setting 'compose:args' '(null)' @ warning/composite.c/CompositeImage/1746.
$ magick montage -label '%t' $(ls ops/*.png | head -40) -tile 8x -geometry 90x90+4+4 -background '#fffaf0' -depth 8 compose1.png
$ magick montage -label '%t' $(ls ops/*.png | tail -n +41) -tile 8x -geometry 90x90+4+4 -background '#fffaf0' -depth 8 compose2.png
```

`magick dst.png src.png -compose 演算子 -composite` の順で、最初の画像が下に、2 枚目が重ねる側になる。ループの中で、`Blur` だけが警告を出した。`Blur` は、引数が要る演算子だからである（あとの節で扱う）。

![Atop から Lighten までの 40 個の演算子の結果が、8 列で並ぶ。名前が下に付いている](../images/compose-ops-1.png)

![LightenIntensity から Xor までの 39 個の演算子の結果が、8 列で並ぶ。名前が下に付いている](../images/compose-ops-2.png)

## 名前の決まり

演算子の名前は大文字と小文字を区別せず、`-` と `_` も無視される。別名もある。

```console
$ magick dst.png src.png -compose dst-over -composite a.png
$ magick dst.png src.png -compose DstOver -composite b.png
$ magick compare -metric AE a.png b.png null:
0 (0)
$ magick dst.png src.png -compose Add -composite add.png
$ magick dst.png src.png -compose ModulusAdd -composite modadd.png
$ magick compare -metric AE add.png modadd.png null:
0 (0)
```

`dst-over` と `DstOver` は同じ結果になり、`Add` は `ModulusAdd` の別名である。公式の文書にはほかに `Minus`（`MinusDst`）、`Subtract`（`ModulusSubtract`）、`SrcOver`（`Over`）などの別名もある。

## アルファで決まる 12 個: Porter–Duff

色は混ぜず、2 枚の形（アルファ）だけで結果を決める、12 個の基本の演算子である。

| 演算子 | 働き |
|---|---|
| `Clear` | 色もアルファも消す。結果は完全に透明になる |
| `Src` | 重ねる画像で置き換える。下の画像は、結果に残らない |
| `Dst` | 下の画像をそのまま残す。重ねる画像は無視する |
| `Over`（`SrcOver`） | 重ねる画像を、下の画像の上に重ねる。何も指定しないときの既定 |
| `DstOver` | 下の画像を、重ねる画像の上に重ねる。背景や影を足すのに向く |
| `In`（`SrcIn`） | 重ねる画像のうち、下の画像の形に重なる部分だけを残す |
| `DstIn` | 下の画像のうち、重ねる画像の形に重なる部分だけを残す。アルファのマスクに向く |
| `Out`（`SrcOut`） | 重ねる画像のうち、下の画像の形から外れた部分だけを残す |
| `DstOut` | 下の画像のうち、重ねる画像の形から外れた部分だけを残す。重なる部分が抜ける |
| `Atop`（`SrcAtop`） | 下の画像の形を保って、重なる部分にだけ、重ねる画像を重ねる |
| `DstAtop` | `Atop` の、役割を入れ替えたもの。重ねる画像の形を保って、重なる部分で下の画像が上に来る |
| `Xor` | 重ならない部分だけを残す。重なる部分は消える |

## 色の計算で決まる

次の演算子は 2 枚の画素の値を、数式で混ぜる。

| 演算子 | 働き |
|---|---|
| `Multiply` | 掛け合わせる。どちらの入力よりも暗くなる。黒は黒のまま、白は色を変えない |
| `Screen` | 反転して掛け合わせ、もう一度反転する。どちらの入力よりも明るくなる。`Multiply` と逆の効果 |
| `Plus` | 足す。範囲を超えた分は白に切り詰める |
| `ModulusAdd`（`Add`） | `Plus` と同じく足すが、範囲を超えた分は、剰余で巻き戻す |
| `MinusDst`（`Minus`） | 下の画像の色から、重ねる画像の色を引く。負の値は黒に切り詰める |
| `MinusSrc` | 重ねる画像の色から、下の画像の色を引く |
| `ModulusSubtract`（`Subtract`） | 引いて、負の値は剰余で巻き戻す |
| `Difference` | 色の差の絶対値を取る。同じ色は黒になる。白は下の画像を反転する |
| `Exclusion` | `Difference` に似ているが、コントラストが低い |
| `Darken` / `Lighten` | チャンネルごとに、暗いほう、または明るいほうを選ぶ |
| `DarkenIntensity` / `LightenIntensity` | 画素全体の明るさを比べて、暗いほう、または明るいほうの画素を、そのまま選ぶ。色相が保たれる |
| `DivideDst` | 下の画像を、重ねる画像で割る。同じ色は白になる。背景のむらを消すのに使える |
| `DivideSrc` | 重ねる画像を、下の画像で割る |
| `Negate` | `Difference` の逆。中間の色が、暗くならずに明るくなる |
| `Bumpmap` | 重ねる画像の明るさを、下の画像の色に掛けて、陰影を付ける。凹凸のある質感に向く |
| `Interpolate` | `Multiply` と `Screen` を、余弦の補間でなめらかに組み合わせる |
| `Reflect` | `ColorDodge` に近い。光る物や、明るい領域を足すのに向く |
| `Freeze` | 下の画像と重ねる画像を反転して、`Reflect` を掛け、結果を反転する。影が深くなる |
| `Stamp` | 平均に近い混ぜ方で、中間の色を保ちながら、浮き彫りのような質感を付ける |

## 光の表現

画像編集ソフトの合成モードと同じ名前の演算子である。

| 演算子 | 働き |
|---|---|
| `LinearDodge` | `Plus` と同じように足すが、アルファは普通の `Over` で混ぜる |
| `LinearBurn` | 足して、全体から 1（白）を引く。暗くなる |
| `ColorDodge` | 下の画像を、重ねる画像の反転で割る。重ねる画像の色に向けて、明るくなる |
| `ColorBurn` | `ColorDodge` の逆。重ねる画像の色に向けて、暗くなる |
| `Overlay` | 下の画像の色に応じて、`Multiply` か `Screen` にする。明るい所と暗い所が残る |
| `HardLight` | 重ねる画像の色に応じて、`Multiply` か `Screen` にする。0.5 未満なら暗くなり、0.5 より大きいと明るくなる |
| `HardMix` | 足して、チャンネルごとに純粋な黒か白にする |
| `LinearLight` | `HardLight` に似ているが、`LinearDodge` と `LinearBurn` を使う。コントラストが強い |
| `SoftBurn` | `ColorBurn` と、反転した `ColorDodge` の組み合わせ。暗い色に向けて焼きながら、下の画像を少し明るくする |
| `SoftDodge` | `ColorDodge` と、反転した `ColorBurn` の組み合わせ。明るい色に向けて覆い焼きしながら、下の画像を少し暗くする |
| `SoftLight` | 重ねる画像の色に応じて、暗くも明るくもなる。純粋な黒や白にはならない |
| `PegtopLight` | `SoftLight` の、0.5 での不連続をなくした計算式 |
| `VividLight` | `LinearLight` を変えて、原色や中間色を保つ |
| `PinLight` | 針のような光源を模した、鋭い陰影を付ける |

## チャンネルと色相のコピー

算術で混ぜずに、チャンネルや、色相、彩度、明るさの 1 つ分を、移す。

| 演算子 | 働き |
|---|---|
| `Copy` | `Src` と同じだが、重ならない部分の下の画像を消さない |
| `CopyRed` / `CopyGreen` / `CopyBlue` | 重ねる画像の、そのチャンネルを、下の画像にコピーする |
| `CopyCyan` / `CopyMagenta` / `CopyYellow` / `CopyBlack` | 同じく、CMYK のチャンネルをコピーする |
| `CopyAlpha` | 重ねる画像にアルファがなければその明るさを、あればそのアルファを、下の画像のアルファにする |
| `Hue` | 下の画像の色相を、重ねる画像の色相に替える |
| `Saturate` | 下の画像の彩度を、重ねる画像の彩度に替える |
| `Luminize` | 下の画像の明るさを、重ねる画像の明るさに替える |
| `Colorize` | 下の画像の色相と彩度を、重ねる画像のものに替える。灰色の画像に色を付けるのに向く |

## そのほか

| 演算子 | 働き |
|---|---|
| `None` | 何も合成しない |
| `ChangeMask` | 下の画像のうち、重ねる画像の画素に近い色（`-fuzz` の範囲）の画素を、透明にする |
| `Stereo` | 重ねる画像から赤を、下の画像から緑と青を取って、赤青の立体視の画像にする |

公式の文書には、`Replace`、`Intensity`、`RMSE` の説明がない。

## 引数が要る演算子

次の演算子は数値の引数を取る。`-define compose:args=…` で渡す（`-set option:compose:args …` でも同じ）。

| 演算子 | 引数 | 働き |
|---|---|---|
| `Dissolve` | 重ねる側の割合 `[x下の割合]` | 重ねる画像の不透明度を、割合の分だけ下げて、重ねる |
| `Blend` | 重ねる側の割合 `[x下の割合]` | 割合と透明度に従って、2 枚を平均する |
| `Mathematics` | `A,B,C,D` | `A*Sc*Dc + B*Sc + C*Dc + D` の式で混ぜる（`Sc` が重ねる画像、`Dc` が下の画像） |
| `Modulate` | `明るさ[x彩度]` | 灰色の画像を使って、下の画像の明るさと彩度を変える |
| `Displace` | `Xの倍率[xYの倍率][!][%]` | 重ねる画像を、下の画像をずらす地図として使う |
| `Distort` | `Xの倍率[xYの倍率[+X中心+Y中心]][!][%]` | 重ねる画像を、絶対座標の地図として使う。座標は、重ねる画像の中心が基準になる |
| `Blur` | `幅[x高さ[+角度][+角度2]]` | 重ねる画像を地図にして、場所ごとにぼかしの大きさを変える |
| `SeamlessBlend` | `最大の反復回数x歪み` | 重ねる画像を、マスクを使って、継ぎ目なくはめ込む。HDRI のビルドが向く |
| `SaliencyBlend` | `最大の反復回数x歪み` | 画素ごとに、細部の多いほうの画像を選んで混ぜる。マスクが要る |

`Dissolve` に 50 を渡して、重ねる画像の不透明度が半分になることを確かめる。

```console
$ magick dst.png src.png -compose Dissolve -define compose:args=50 -composite dissolve.png
$ magick dissolve.png -format '重なる部分: %[pixel:p{70,70}]\n' info:
重なる部分: srgba(232,160,47,0.501961)
$ magick src.png -format '元の画像: %[pixel:p{70,70}]\n' info:
元の画像: srgba(232,160,47,1)
```

元の円の画素は、アルファが 1 だった。`Dissolve` のあとは約 0.5 になっている。引数を渡さずに `Blur` を使うと、`invalid setting 'compose:args'` という警告が出て、下の画像が変わらないまま残る。
