# オプションの分類

ImageMagick のオプションは、数が多い。`magick -help` は、全部を 6 つの見出しに分けて並べる。見出しごとの個数は次のコマンドで数えられる。

```console
$ magick -help | awk '/^[A-Z][A-Za-z ]+:$/ {if (name) print n, name; name=$0; n=0; next} /^  [-+]/ {n++} END {print n, name}'
89 Image Settings:
136 Image Operators:
2 Image Channel Operators:
23 Image Sequence Operators:
6 Image Stack Operators:
7 Miscellaneous Options:
$ magick -help | grep -c '^  [-+]'
263
```

この本の ImageMagick（7.1.2-36）では、263 行が並ぶ。ただし、ソースの `-write-mask` の行は改行が抜けていて、`-word-break` と 1 行につながって出るので、項目は 264 個で、Image Settings も実際は 90 個である。`-alpha` と `-bordercolor` が設定と操作の両方に載っているので、名前では 262 個である。この本はそのうちおよそ 110 個を取り上げた。残りは `magick -help` で名前と書式を確かめ、公式サイトの「[Command-line Options](https://imagemagick.org/command-line-options/)」で意味を調べる。

## 6 つの分類

| 見出し | 働き | 例 |
|---|---|---|
| Image Settings | あとの読み込みや操作で使う値を決める。多くは、画像の画素そのものを変えない | `-quality` `-background` `-density` `-font` `-fill` `-define` |
| Image Operators | その時点でメモリにある画像を、1 枚ずつ変える | `-resize` `-blur` `-rotate` `-border` `-strip` `-alpha` |
| Image Channel Operators | チャンネルを扱う操作 | `-separate` `-channel-fx` |
| Image Sequence Operators | 画像リストの複数の画像を組み合わせる、枚数を変える、書き出す | `-append` `-composite` `-flatten` `-crop` `-layers` `-write` |
| Image Stack Operators | 画像リストの中身を、複製する、消す、並べ替える | `-clone` `-delete` `-duplicate` `-insert` `-reverse` `-swap` |
| Miscellaneous Options | 上のどれでもないもの。ヘルプ、一覧、版、デバッグ | `-help` `-list` `-version` `-debug` `-log` |

見出しは働き方の目安である。`-quality` や `-background` は見出しのとおりの設定で、画素を変えない。一方で、`-colorspace` と `-depth` は、見出しが設定でも、その場で画像を変える。

```console
$ magick scene.png -quality 50 -background red -format '色数 %k\n' info:
色数 700
$ magick scene.png -depth 4 -format '色数 %k\n' info:
色数 92
$ magick scene.png -colorspace Gray -format '色空間 %[colorspace]\n' info:
色空間 Gray
```

元の `scene.png` は 700 色である。`-quality` と `-background` を付けても 700 色のままで、`-depth 4` を付けると色数が減った。`-colorspace Gray` を付けると、その場で色空間が変わった。設定と操作の順番が結果に効く理由は、[「オプションの順番: 設定と操作」](../cli/order.md)にある。

## 目的別の索引

この本で説明したオプションを、やりたいことで引けるようにした。

### 大きさと形

| やりたいこと | オプション | 詳しい説明 |
|---|---|---|
| 画像の大きさを変える | `-resize` `-thumbnail` `-sample` `-scale` `-adaptive-resize` `-liquid-rescale` `-filter` | [「`-resize`: 大きさを変える」](../basics/resize.md)、[「`-filter` / `-thumbnail` / `-sample`: 縮小の質と速さを選ぶ」](../geometry/resize.md) |
| 切り取る、切り詰める | `-crop` `-chop` `-shave` `-trim` `-repage` | [「`-crop` / `-trim` / `+repage`: 切り抜く」](../geometry/crop.md) |
| 余白や枠を足す | `-extent` `-border` `-bordercolor` `-gravity` | [「`-extent` / `-border` / `-gravity`: キャンバスと余白」](../geometry/canvas.md) |
| 回す、裏返す | `-rotate` `-flip` `-flop` `-auto-orient` | [「`-rotate` / `-flip` / `-flop`: 回す、裏返す」](../geometry/rotate.md) |

### 色と透明

| やりたいこと | オプション | 詳しい説明 |
|---|---|---|
| 色空間とプロファイル | `-colorspace` `-profile` `-grayscale` `-strip` | [「`-colorspace` / `-profile`: 色空間とプロファイル」](../color/colorspace.md) |
| 色の数とビット深度 | `-depth` `-colors` `-dither` | [「`-depth` / `-colors` / `-dither`: ビット深度と減色」](../color/depth.md) |
| 透明を扱う | `-alpha` `-background` `-flatten` `-transparent` `-floodfill` `-fuzz` | [「`-alpha` / `-background` / `-flatten`: 透明を扱う」](../color/alpha.md) |

### 画質

| やりたいこと | オプション | 詳しい説明 |
|---|---|---|
| 明るさとコントラスト | `-level` `-auto-level` `-gamma` `-brightness-contrast` `-contrast-stretch` `-sigmoidal-contrast` `-modulate` `-normalize` `-negate` | [「`-level` / `-gamma` / `-brightness-contrast`: 明るさとコントラスト」](../adjust/levels.md) |
| ぼかしとシャープ | `-blur` `-gaussian-blur` `-sharpen` `-unsharp` | [「`-blur` / `-sharpen` / `-unsharp`: ぼかしとシャープ」](../adjust/blur-sharpen.md) |
| チャンネルと式 | `-channel` `-separate` `-combine` `-evaluate` `-fx` `-channel-fx` | [「`-channel` / `-evaluate` / `-fx`: チャンネルと式」](../adjust/channels.md)、[「オプションの順番: 設定と操作」](../cli/order.md) |

### 描画と合成

| やりたいこと | オプション | 詳しい説明 |
|---|---|---|
| 図形を描く | `-draw` `-fill` `-stroke` `-strokewidth` `-antialias` | [「`-draw`: 図形を描く」](../draw/shapes.md) |
| 文字を描く | `-font` `-pointsize` `-annotate` `-kerning` `-interline-spacing` `-interword-spacing` `-undercolor` | [「`-font` / `-pointsize`: フォントを選ぶ」](../draw/fonts.md)、[「`-annotate` / `label:` / `caption:`: 文字を描く」](../draw/text.md) |
| 画像を作る | `-size` `-seed` | [「`gradient:` / `xc:` / `pattern:`: 画像を生成する」](../draw/generate.md) |
| 重ねる | `-composite` `-compose` `-geometry` `-gravity` | [「`-composite` / `-compose`: 画像を重ねる」](../compose/composite.md) |
| 並べる | `-append` | [「`-append` / `+append`: 画像を並べる」](../compose/append.md) |

### 複数の画像

| やりたいこと | オプション | 詳しい説明 |
|---|---|---|
| アニメーション | `-delay` `-loop` `-layers` `-coalesce` | [「`-delay` / `-loop` / `-layers`: アニメーション GIF を作る」](../frames/animated-gif.md) |
| PDF と SVG | `-density` `-background` | [「PDF と SVG を読む」](../frames/pdf-svg.md) |
| 画像リストを操る | `-clone` `-delete` `-duplicate` `-insert` `-reverse` `-swap` `-respect-parentheses` | [「画像リストと丸括弧」](../cli/image-list.md) |
| 途中の結果を書き出す | `-write` | [「オプションの順番: 設定と操作」](../cli/order.md) |

### 書き出しと情報

| やりたいこと | オプション | 詳しい説明 |
|---|---|---|
| 形式ごとの書き出しの設定 | `-quality` `-sampling-factor` `-interlace` `-depth` `-define` | [「JPEG」](../formats/jpeg.md)、[「PNG」](../formats/png.md)、[「WebP と AVIF」](../formats/webp-avif.md) |
| 情報を取り出す | `-format` `-verbose` `-ping` `-print` `-set` | [「`-format`: パーセントエスケープで情報を取り出す」](../cli/escapes.md)、[「`magick identify`: 画像の情報を見る」](../basics/identify.md) |
| 向きと EXIF | `-orient` `-auto-orient` `-strip` `-profile` | [「EXIF と向き」](../meta/exif.md) |
| 画像を比べる | `-fuzz` `-compose` | [「`magick compare`: 画像の差を測る」](../meta/compare.md) |

### 運用

| やりたいこと | オプション | 詳しい説明 |
|---|---|---|
| 資源の上限とデバッグ | `-limit` `-debug` `-list` | [「`-limit`: メモリとディスクの上限を決める」](../performance/limits.md)、[「環境変数」](../config/environment.md) |
| 数値の表示 | `-precision` | [「環境変数」](../config/environment.md) |

## この本で扱わないオプション

次のオプションはこの本では説明しなかった。説明は `magick -help` の 1 行の説明から取っている。

| 分野 | オプション | 内容 |
|---|---|---|
| 歪みと変形 | `-distort` `-wave` `-swirl` `-implode` `-roll` `-shear` | 画像を歪める、波打たせる、渦を巻かせる、ずらす、斜めにずらす |
| 畳み込みと形態学 | `-convolve` `-morphology` `-edge` `-emboss` | カーネルを掛ける、形態学の処理、輪郭を検出する、浮き彫りにする |
| ノイズの除去 | `-despeckle` `-median` `-kuwahara` `-bilateral-blur` `-wavelet-denoise` | 斑点を減らす、中央値フィルター、輪郭を保ちながらノイズを減らす |
| 検出と解析 | `-canny` `-hough-lines` `-connected-components` `-kmeans` `-statistic` | 輪郭や直線を検出する、連結成分にラベルを付ける、K 平均法で色を減らす、近傍の統計を取る |
| 色の対応づけ | `-posterize` `-threshold` `-quantize` `-remap` `-clut` `-hald-clut` | 階調を減らす、しきい値で白黒にする、色を減らす、指定した色に合わせる、色の対応表を当てる |
| 周波数領域 | `-fft` `-ift` | 離散フーリエ変換と、その逆変換 |
| 見た目の加工 | `-charcoal` `-paint` `-sketch` `-polaroid` `-vignette` `-sepia-tone` `-solarize` | 木炭画、油絵、スケッチ、ポラロイド写真、周辺をぼかす、セピア色、ソラリゼーションの効果を付ける |
| 画像リストの変換 | `-morph` `-mosaic` `-smush` | 画像の間をなめらかにつなぐ、モザイクにまとめる、すき間なくつなぐ |
