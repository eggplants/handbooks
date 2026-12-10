# `-annotate` / `label:` / `caption:`: 文字を描く

画像に文字を置く方法は三つある。

| 方法 | 使いどころ |
|---|---|
| `-annotate +x+y 文字` | 今ある画像の上に、文字を置く |
| `label:文字` | 一行の文字だけの画像を作る。大きさは文字に合わせる |
| `caption:文字` | 幅を決めて、折り返しながら、文字だけの画像を作る |

## `-annotate`: 画像の上に置く

風景の下に、白い文字を置く。

```console
$ magick scene.png -font DejaVu-Sans-Bold -pointsize 24 -fill white -stroke '#3b3b3b' -strokewidth 1 \
  -gravity south -annotate +0+10 'Hello, ImageMagick' annotate.png
```

![風景の画像の下の中央に、白い文字で Hello, ImageMagick と書かれている](../images/annotate.png)

`-gravity south` は、位置の基準を画像の下の中央にする。`+0+10` は、そこから上へ 10 ピクセルの位置になる。文字の色は `-fill`、縁取りの色は `-stroke` である。

**`-gravity` を付けるかどうかで、`+x+y` の意味が変わる。** 付けないと、`+x+y` は文字の左下（ベースライン）の位置で、付けると、画像の端からの余白になる。

```console
$ magick -size 240x80 xc:white -font DejaVu-Sans -pointsize 24 -annotate +10+30 'Baseline' a1.png
$ magick -size 240x80 xc:white -font DejaVu-Sans -pointsize 24 -gravity northwest -annotate +10+30 'Margin' a2.png
$ magick a1.png a2.png +append gravity-annotate.png
```

![左は Baseline の文字の底が y=30 に揃っている。右は Margin の文字の上端が上から 30 の位置に来て、左より下に描かれている](../images/gravity-annotate.png)

文字の背景に色を付けたいときは、`-undercolor` を使う。

```console
$ magick scene.png -font DejaVu-Sans-Bold -pointsize 24 -fill '#3b3b3b' -undercolor '#ffd23f' \
  -gravity north -annotate +0+8 ' Sample ' undercolor.png
```

![風景の画像の上の中央に、黄色い背景付きの濃い灰色の文字で Sample と書かれている](../images/undercolor.png)

## `%` を含む文字

`-annotate` や `label:` の文字では、`%w` のようなパーセントエスケープが展開される（[「`-format`: パーセントエスケープで情報を取り出す」](../cli/escapes.md)）。`%` そのものを描くには、`%%` と書く。

```console
$ magick -size 360x40 xc:white -font DejaVu-Sans -pointsize 22 -annotate +10+28 'w=%w, 100%%' escape.png
```

![360 ピクセル幅の白い画像に、w=360, 100% と書かれている](../images/escape.png)

## `label:`: 文字だけの画像を作る

`label:` は、文字の大きさに合わせた画像を作る。背景は `-background`、文字は `-fill` で決める。

```console
$ magick -background '#ffd23f' -fill '#3b3b3b' -font DejaVu-Sans-Bold -pointsize 36 label:'Hello' label.png
$ magick identify -format '%wx%h\n' label.png
105x44
```

`-size` で大きさを決めて、`-pointsize` を指定しないと、文字は、その大きさに収まる最大の大きさで描かれる。

```console
$ magick -size 300x60 -background '#ffd23f' -fill '#3b3b3b' -font DejaVu-Sans-Bold label:'Fit' fit.png
```

![300×60 の黄色い画像に、Fit の文字が高さいっぱいに描かれている](../images/fit.png)

## `caption:`: 折り返して文字の画像を作る

`caption:` は、`-size` で決めた幅で折り返す。高さを省いた `-size 200x` なら、高さは文字に合わせて決まる。

```console
$ magick -size 200x -background '#fffaf0' -fill '#3b3b3b' -font DejaVu-Sans -pointsize 16 \
  caption:'The quick brown fox jumps over the lazy dog.' caption.png
$ magick identify -format '%f: %wx%h、%z ビット、%b\n' caption.png
caption.png: 200x40、16 ビット、10197B
$ magick -size 200x -background '#fffaf0' -fill '#3b3b3b' -font IPAGothic -pointsize 16 -gravity center \
  caption:'日本語の文章も、スペースがなくても幅に合わせて折り返される。' caption-ja.png
$ magick caption.png caption-ja.png -background '#fffaf0' +append captions.png
```

![左は英語の文が 200 ピクセル幅で折り返されている。右は日本語の文が中央に揃えて折り返されている](../images/captions.png)

`-gravity center` で、行を中央に揃えている。長い単語が幅に収まらないときは、`-word-break BreakWord` で、単語の途中で折り返せる。

`caption.png` の行にある `16 ビット` に注意する。`label:` と `caption:` は Q16 のビルドでは 16 ビットの PNG を書く。ウェブ用には `-depth 8` で 8 ビットに落とすと、ファイルが小さくなる。

```console
$ magick caption.png -depth 8 caption8.png
$ magick identify -format '%f: %z ビット、%b\n' caption8.png
caption8.png: 8 ビット、3207B
```

## 文字の間隔

`-kerning`（文字の間隔）、`-interword-spacing`（単語の間隔）、`-interline-spacing`（行の間隔）で、間隔を調整できる。値はピクセルで、負の値で詰める。

```console
$ magick -size 360x40 xc:white -font DejaVu-Sans -pointsize 22 -kerning 6 -annotate +10+28 'Spaced letters' kerning.png
```

![360 ピクセル幅の白い画像に、文字の間隔を広げた Spaced letters が描かれている](../images/kerning.png)
