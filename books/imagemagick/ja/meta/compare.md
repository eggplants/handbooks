# `magick compare`: 画像の差を測る

画像を加工するスクリプトを書き換えたあとで、出力が前と同じかどうかを確かめたい。見た目では分からない差を、数値と画像で出すのが `magick compare` である。

風景の画像に、赤い四角を描いた画像を作り、元の画像と比べる。

```console
$ magick scene.png -fill red -draw 'rectangle 100,60 140,90' edited.png
$ magick compare -metric PDC scene.png edited.png diff.png
1271 (0.0198594)
```

`-metric` に、差を測る方法の名前を渡す。`PDC` は、値が違う画素の数で、赤い四角の 41×31 = 1271 画素と一致した。括弧の中は画像の全画素（320×200 = 64000）に対する割合である。

**`compare` は、差があると、終了コード 1 で終わる。** 差がなければ 0、読み込みに失敗するなどのエラーなら 2 である。スクリプトの中では終了コードで「同じか違うか」を判定できる。ただし、判定に使うのは、括弧の中の 0 から 1 にそろえた値で、その値が 100 万分の 1 以下の差は、同じとみなされる（`PSNR` などは、1 に近いと同じとみなされる）。320×200 の灰色の画像で、1 つの画素だけを 1/255 ずらして試すと、`PDC` と `RMSE` は終了コード 1 になり、`AE` と `MAE` は 0 のままだった。

```console
$ magick compare -metric PDC scene.png scene.png null:
0 (0)
$ magick compare -metric PDC scene.png edited.png null:
1271 (0.0198594)
$ magick compare -metric PDC scene.png missing.png null:
compare: unable to open image 'missing.png': No such file or directory @ error/blob.c/OpenBlob/3727.
compare: missing an image filename `missing.png' @ error/compare.c/CompareImagesCommand/1169.
```

最後の引数の `null:` は差分の画像を捨てる指定である。ファイル名を渡すと、差のある場所を示す画像が書かれる。

![風景の画像で、赤く塗った四角の部分が、差として示されている](../images/diff.png)

差のある画素が赤、同じ画素が薄い色になる。色は `-highlight-color` と `-lowlight-color` で変えられる。元の画像を重ねず、差のある場所だけを見たいときは、`-compose src` を付ける。

```console
$ magick compare -metric PDC scene.png edited.png -compose src -highlight-color blue diff-only.png
1271 (0.0198594)
```

![差のある四角だけが青く塗られ、ほかは白い画像](../images/diff-only.png)

## 測る方法を選ぶ

`-metric` に渡せる方法は `magick -list metric` で一覧にできる。

```console
$ magick -list metric | tr '\n' ' '
AE DPC DSSIM Fuzz MAE MEPP MSE NCC PAE PDC PHASE PHASH PSNR RMSE SSIM
```

よく使うものを、`edited.png` で測った値で並べる。

```console
$ for m in PDC AE MAE RMSE PSNR; do printf '%-5s ' $m; magick compare -metric $m scene.png edited.png null: 2>&1; echo; done
PDC   1271 (0.0198594)
AE    861.804 (0.0134657)
MAE   882.474 (0.0134657)
RMSE  6476.23 (0.0988209)
PSNR  20.103 (0.167525)
```

| `-metric` | 測るもの | 見方 |
|---|---|---|
| `PDC` | 値が違う画素の数 | 0 なら、すべての画素が同じ |
| `AE` | 差の大きさの合計 | 画素の数ではない（下を参照）。0 なら同じ |
| `MAE` | 平均絶対誤差 | 小さいほど似ている |
| `RMSE` | 二乗平均平方根誤差 | 小さいほど似ている。大きな差を重く見る |
| `PSNR` | ピーク信号対雑音比（dB） | 大きいほど似ている。圧縮の劣化の目安に使う |

**`AE` は、差のあった画素の数ではない。** 7.1.2-36 の `AE` は各画素の差の大きさ（チャンネルの平均）を、画像全体で足した値である。上の例の 861.804 は赤い四角の 1271 画素より小さい。差のあった画素の数がほしいときは、`PDC` を使う。

数値は括弧の外と中の 2 つが出る。`PDC` では、括弧の外が画素の数で、中が全画素に対する割合になる。`AE` では、括弧の外が差の大きさの合計で、中がそれを全画素の数で割った値になる。`MAE` と `RMSE` では、括弧の外が 0 から 65535 の目盛りの値（Q16 のビルドの場合）で、中が 0 から 1 にそろえた値を示す。`PSNR` では、括弧の外が dB の値で、中がそれを 120 で割った値になる。同じ画像どうしの `PSNR` は無限大の代わりに 120 と出る。

```console
$ magick compare -metric PSNR scene.png scene.png null:
120 (1)
```

## `-fuzz`: 小さな差を無視する

JPEG にした画像は、見た目が同じでも、画素の値が少しずつ違う。`photo.jpg` は、`scene.png` を JPEG にしたものである。そのまま比べると、半分以上の画素が違うと判定される。

```console
$ for f in 0% 5% 15%; do printf 'fuzz %-3s ' $f; magick compare -metric PDC -fuzz $f scene.png photo.jpg null: 2>&1; echo; done
fuzz 0%  40262 (0.629094)
fuzz 5%  76 (0.0011875)
fuzz 15% 0 (0)
```

`-fuzz` に割合を渡すと、その範囲の差を、同じ色として扱う。0% では、全画素の 63% が違うと出るが、5% で 76 画素、15% で 0 画素になった。圧縮のあとの画像の比較には `-fuzz` を使うか、`PSNR` のような程度を表す方法を使う。

## 画素が完全に同じかを確かめる

形式を変えただけで、画素が変わっていないことを確かめるには、`%#` で、画素から計算したシグネチャを出して、比べる方法もある。

```console
$ magick scene.png scene.tif
$ magick identify -format '%# %f\n' scene.png scene.tif edited.png | cut -c1-16,65-
90f04a10c11497c3 scene.png
90f04a10c11497c3 scene.tif
b9562307eeeecedb edited.png
```

`scene.png` と `scene.tif` は、形式が違っても、シグネチャの先頭が同じである。画素が違う `edited.png` は、別の値になる。`%#` は 64 文字なので、ここでは先頭の 16 文字だけを出した。

大きさの違う画像は先に `-resize` や `-extent` で大きさをそろえてから比べる。
