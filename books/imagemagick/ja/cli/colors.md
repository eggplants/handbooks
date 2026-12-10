# 色の書き方

`-fill red` の `red` は、ImageMagick が色として読む書式の一つである。塗りつぶす色、背景の色、枠の色など、色を取るオプションはすべて同じ書式を受け取る。

```console
$ magick -size 60x40 xc:red xc:'#00ff00' xc:'rgb(0,0,255)' xc:'hsl(60,100%,50%)' xc:gray50 xc:'rgba(255,0,0,0.5)' +append swatches.png
```

![左から red、#00ff00、rgb(0,0,255)、hsl(60,100%,50%)、gray50、rgba(255,0,0,0.5) を塗った六つの四角形](../images/swatches.png)

## 書式の一覧

| 書式 | 例 | 意味 |
|---|---|---|
| 色名 | `red`、`skyblue` | 名前で指定する。`magick -list color` で一覧できる |
| `#RGB`、`#RRGGBB` | `#0f0`、`#00ff00` | 16 進数。1 桁か 2 桁 |
| `#RRGGBBAA` | `#ff000080` | 末尾の 2 桁が不透明度 |
| `rgb(r,g,b)` | `rgb(0,0,255)` | 0〜255 の整数。`rgb(0%,0%,100%)` のように割合も書ける |
| `rgba(r,g,b,a)` | `rgba(255,0,0,0.5)` | `a` は 0〜1 の不透明度 |
| `hsl(h,s,l)` | `hsl(60,100%,50%)` | 色相（度）、彩度、輝度 |
| `gray(n)`、`grayN` | `gray(50%)`、`gray50` | 灰色。`gray50` は約 50% |
| `transparent`、`none` | `none` | 完全な透明 |

`#` と `(` `)` はシェルが特別に扱うので、引用符で囲む。

読み込まれた色が何になるかは、`%[pixel:...]` で確かめられる。

```console
$ magick xc:'hsl(60,100%,50%)' -format '%[pixel:p{0,0}]\n' info:
srgb(255,255,0)
$ magick xc:gray50 -format '%[pixel:p{0,0}]\n' info:
gray(127)
$ magick xc:'#ff000080' -format '%[pixel:p{0,0}]\n' info:
srgba(255,0,0,0.501961)
$ magick xc:none -format '%[pixel:p{0,0}]\n' info:
srgba(0,0,0,0)
```

`gray50` の 127 は、色名の表に書かれた値である（255 の 50% は 127.5 で、端数を切り捨てた値に見える）。名前が `gray` や `grey` で始まる色から作った画像は Gray の色空間になるので、`srgb(…)` ではなく `gray(…)` の形で表示される。同じ灰色でも、`#808080`（128）は `srgb(128,128,128)` と表示される。

## 色名の一覧

色名は、ImageMagick に組み込まれた一覧に定義されている（ソースの `MagickCore/color.c`）。`colors.xml` は名前を足すための任意のファイルで、同梱のものは例がコメントアウトされた雛形である。`magick -list color` で名前と値を一覧できる。

```console
$ magick -list color | grep -E '^(SkyBlue|Tomato) '
SkyBlue               srgb(135,206,235)                             SVG X11 XPM
```

名前は大文字小文字を区別しない。`skyblue` と `SkyBlue` は同じ色になる。

## `-fuzz`: 色の近さを許す

色を指定して画素を探す操作（`-opaque`、`-transparent`、`-trim` など）は、既定では完全に一致する色だけを対象にする。`-fuzz` を付けると、近い色まで同じ色として扱う。値は色空間の中の距離の割合で指定する。

```console
$ magick scene.png -fill red -opaque '#4f9fe0' exact.png
$ magick scene.png -fill red -fuzz 15% -opaque '#4f9fe0' fuzzy.png
$ magick exact.png fuzzy.png +append -resize 50% fuzz.png
```

![左は -fuzz なし、右は -fuzz 15% で、空の上の部分の青を赤に塗り替えた風景の画像](../images/fuzz.png)

空は、上から下へゆるやかに色が変わるグラデーションである。`#4f9fe0` に完全に一致する画素はごくわずかなので、一つ目（左）はほとんど変わらない。`-fuzz 15%` を付けた二つ目（右）は、近い色の範囲が赤になった。

`-fuzz` は設定なので、書いた位置より後の操作すべてに効き、`-fuzz 0%` を書くまで続く。
