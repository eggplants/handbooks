# ImageMagick 6 からの移行

ImageMagick 6 で書いたスクリプトを、7 で動かす。たいていは先頭の `convert` を `magick` に替えるだけで動く。ただし、7 で結果や動作が変わる指定が、いくつかある。この付録では、公式の文書が挙げる変更のうち、動かして確かめたものを、順に示す。

比べたのは、Ubuntu 24.04 の `imagemagick` パッケージ（6.9.12-98 Q16）と、この本の 7.1.2-36（Q16-HDRI）である。6 の結果は別のコンテナーで動かして得たもので、`text` の枠に載せた。7 の結果はこれまでの例と同じ環境の出力である。

## コマンドの名前

6 には `magick` がなく、用途ごとにコマンドが分かれている。7 では、全部が `magick` に一本化されている。

| 6 | 7 |
|---|---|
| `convert 入力 出力` | `magick 入力 出力` |
| `identify 画像` | `magick identify 画像` |
| `mogrify オプション 画像` | `magick mogrify オプション 画像` |
| `composite 重ねる画像 下の画像 出力` | `magick composite 重ねる画像 下の画像 出力` |
| `montage 画像… 出力` | `magick montage 画像… 出力` |
| `compare 画像 画像 差の画像` | `magick compare 画像 画像 差の画像` |

6 のコンテナーで、コマンドの有無を調べた結果は、次のとおりである。`magick` だけがない。

```text
$ which convert identify mogrify composite montage compare magick
/usr/bin/convert
/usr/bin/identify
/usr/bin/mogrify
/usr/bin/composite
/usr/bin/montage
/usr/bin/compare
```

7 でも旧名のコマンドは残っているが、`convert` は警告を出す。新しいスクリプトでは `magick` を使う（[「ImageMagick とはなにか」](../intro/what-is-imagemagick.md)）。

## オプションを画像の前に書けない

6 の `convert` はオプションを入力ファイルの前に書いても、縮小できた。

```text
$ convert -resize 50% scene.png out.png
$ identify out.png
out.png PNG 160x100 160x100+0+0 8-bit sRGB 7453B 0.000u 0:00.000
```

7 では、書いた位置の状態に対して、オプションが実行される。読み込む前にはまだ画像がないので、エラーになる。

```console
$ magick -resize 50% scene.png out.png
magick: no images found for operation `-resize' at CLI arg 1 @ error/operation.c/CLIOption/5488.
$ magick scene.png -resize 50% out.png
```

操作のオプションは画像を読み込んだあとに移す。理由は[「オプションの順番: 設定と操作」](../cli/order.md)にある。

## `compare -metric AE` は、画素の数ではない

6 の `AE` は違う画素の数を返した。風景の画像に、41×31 = 1271 画素の赤い四角を描いて比べた結果は、次のとおりである。

```text
$ compare -metric AE scene.png edited.png null:
1271
$ compare -metric RMSE scene.png edited.png null:
6476.23 (0.0988209)
```

7.1.2-36 で同じ比較をすると、`AE` は、画素の数ではなく、違いの大きさを集計した値を返す。画素の数は `PDC` で数える。

```console
$ magick scene.png -fill red -draw 'rectangle 100,60 140,90' edited.png
$ magick compare -metric AE scene.png edited.png null:
861.804 (0.0134657)
$ magick compare -metric PDC scene.png edited.png null:
1271 (0.0198594)
$ magick compare -metric RMSE scene.png edited.png null:
6476.23 (0.0988209)
```

`PDC` は 1271 で、6 の `AE` と一致する。`RMSE` は、この例では 6 も 7 も 6476.23 (0.0988209) で、同じ値になった。`compare` の詳しい使い方は[「`magick compare`: 画像の差を測る」](../meta/compare.md)にある。

## `-evaluate` は、アルファにも掛かる

公式の文書によると、7 では、操作の既定の対象に、アルファが加わった（6 は、赤、緑、青だけだった）。6 で `-evaluate multiply 0.5` を、透明度のある `logo.png` に掛けると、色だけが半分になり、アルファは 1 のままだった。

```text
$ convert logo.png -evaluate multiply 0.5 half.png
$ convert half.png -format '%[pixel:p{64,64}]\n' info:
srgba(31,61,110,1)
```

7.1.2-36 ではアルファも半分になる。

```console
$ magick logo.png -format '元: %[pixel:p{64,64}]\n' info:
元: srgba(63,123,220,1)
$ magick logo.png -evaluate multiply 0.5 half.png
$ magick half.png -format '何も決めない: %[pixel:p{64,64}]\n' info:
何も決めない: srgba(32,62,110,0.501961)
$ magick logo.png -channel RGB -evaluate multiply 0.5 +channel rgb-only.png
$ magick rgb-only.png -format '-channel RGB: %[pixel:p{64,64}]\n' info:
-channel RGB: srgba(32,62,110,1)
```

色だけに掛けたいときは、`-channel RGB` で対象を絞り、あとで `+channel` で戻す（[「`-channel` / `-evaluate` / `-fx`: チャンネルと式」](../adjust/channels.md)）。`-negate` と `-gamma` は同じ画像で、6 でも 7 でもアルファが変わらなかった。

## 名前が変わったオプション

6 の `-matte` と `+matte` は 7 でも動くが、警告が出る。

```console
$ magick scene.png -matte matte.png
magick: option has been replaced '-matte', use "-alpha Set" at CLI arg 2 @ warning/operation.c/CLISimpleOperatorImage/2826.
$ magick identify -format '%[type]\n' matte.png
TrueColorAlpha
```

警告のとおり、`-matte` は `-alpha Set`、`+matte` は `-alpha Off` に書き換える。

## 値の範囲が広がった

7 の既定のビルドは、HDRI が有効である。画素の値が 0 から 1 の範囲を超えても、途中の計算で保たれる。6 の Q16 では、範囲を超えた値は、その場で 1 に収まる。

```text
$ convert xc:gray50 -evaluate multiply 3 -format '%[fx:r]\n' info:
1
```

```console
$ magick xc:gray50 -evaluate multiply 3 -format '%[fx:r]\n' info:
1.49412
```

7 では、1 を超えた 1.49412 が残った。PNG に書くときに、1 に収まる。ビルドが HDRI かどうかは、`magick -version` の `Q16-HDRI` で分かる。パッケージによっては、HDRI が無効の 7 もある。

## 公式の文書が挙げる、ほかの変更

次の変更は公式の文書（Porting to ImageMagick Version 7）にあり、この本では動かして確かめていない。

- 画像に、読み取りマスクと書き込みマスクを付けられる（`-read-mask`、`-write-mask`）。互換のために、`-mask` も使える。
- 波括弧 `{` `}` で、画像の設定を保存して戻せる。画像のリストに対しては、括弧 `\(` `\)` が同じ働きをする。
- コマンドラインの文字数の上限が 4096 から 131072 に増えた。
- `Magick-config` と `Wand-config` はなくなった。代わりに、`MagickCore-config` と `MagickWand-config` を使う。
- C の API のヘッダーは `magick/` と `wand/` から、`MagickCore/` と `MagickWand/` に変わった。Magick++ の API は 6 から変わっていない（[「Magick++: C++ から使う」](../api/magickpp.md)）。
- 灰色の画像は、チャンネルが 1 つで済み、処理が速くなった。

## 移行の手順

1. スクリプトの `convert`、`identify`、`mogrify`、`composite`、`montage`、`compare` を、`magick`、`magick identify`、… に替える。
2. 入力より前にある操作のオプションを、入力のあとに移す。
3. `compare -metric AE` で画素の数を数えていたら、`PDC` に替える。
4. アルファのある画像に `-evaluate` などを掛けているなら、`-channel RGB` で対象を絞る。
5. 6 と 7 で同じ入力を処理して、出力を `compare -metric RMSE` で比べる。見た目で分からない差を、数で確かめられる。
