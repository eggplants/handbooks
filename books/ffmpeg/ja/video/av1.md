# `libsvtav1` / `libvpx-vp9`: AV1 と VP9 にする

ウェブに載せる動画は一バイトでも小さくしたい。H.264 より新しい AV1 と VP9 は、同じ見た目をより少ないビットで表せる。どちらも利用料のかからないコーデックとして作られ、主要なブラウザーが再生に対応している。

比べやすいよう、640×360 に縮めた映像を、H.264、AV1、VP9 でエンコードする。`-vf scale=640:-2` は幅を 640 ピクセルに縮めるフィルターである。

```console
$ ffmpeg -v error -i input.mp4 -vf scale=640:-2 -c:v libx264 -an h264.mp4
$ ffmpeg -v error -i input.mp4 -vf scale=640:-2 -c:v libsvtav1 -crf 35 -preset 8 -an av1.mp4 2>/dev/null
$ ffmpeg -v error -i input.mp4 -vf scale=640:-2 -c:v libvpx-vp9 -crf 32 -an vp9.webm
$ ls -sh h264.mp4 av1.mp4 vp9.webm
308K av1.mp4
488K h264.mp4
608K vp9.webm
```

CRF の値はコーデックごとに尺度が違うので、この大きさの差がそのまま圧縮の効率の差というわけではない。同じ `-crf` という名前でも、数値を別のエンコーダーに持ち越すことはできない、という点だけ押さえておく。

## `libsvtav1`: AV1 にする

AV1 のエンコーダーは複数ある。libsvtav1（SVT-AV1）は速度と圧縮の釣り合いがよく、普段使いに向いている。

| オプション | 範囲 | 内容 |
|---|---|---|
| `-crf` | 0〜63 | 品質。小さいほど高品質。30 前後から試す |
| `-preset` | 0〜13 | 速さ。大きいほど速く、圧縮は甘くなる |

`-preset` は libx264 と違って数値で指定する。向きも逆に見えるので注意する。libx264 では `veryslow` が高圧縮だったが、libsvtav1 では数値の小さいほうが高圧縮で遅い。

**`-v error` を付けても、libsvtav1 は自分のログを表示する。** SVT-AV1 は設定の一覧を標準エラー出力に直接書くので、`ffmpeg` の `-v` では消せない。上の例では `2>/dev/null` で標準エラー出力ごと捨てた。この方法は `ffmpeg` のエラーも捨てるので、うまくいかないときは外して実行し直す。

AV1 は MP4、Matroska、WebM のどれにも入れられる。

## `libvpx-vp9`: VP9 にする

VP9 は WebM と組み合わせて使うことが多い。`ffmpeg` で出力を `.webm` にしたときの既定の映像コーデックでもある。

libvpx-vp9 も `-crf` で品質を指定する。範囲は 0 から 63 で、31 前後から試すとよい。

**`-crf` と `-b:v` を両方書くと、`-crf` の意味が変わる。** `-crf` だけなら品質を一定に保つ。`-b:v` に 0 以外の値を一緒に書くと、ビットレートをその値に抑えたうえで、`-crf` は品質の上限として働く。動きの激しい映像では指定した品質に届かなくなる。古い解説には `-crf 32 -b:v 0` と書いてあるものが多い。`-b:v 0` は既定の値と同じなので、書いても書かなくても結果は変わらない。

libvpx-vp9 は遅い。本書の実行環境では 1280×720 の 10 秒の動画を既定の設定でエンコードするのに 1 分以上かかった。`-cpu-used` は速さと圧縮の釣り合いを 0 から 8 の値で決めるオプションで、大きいほど速くなる。既定は 1 である。`-row-mt 1` を付けると、複数のスレッドを使いやすくなる。

```console
$ ffmpeg -v error -stats -i input.mp4 -vf scale=640:-2 -c:v libvpx-vp9 -crf 32 -cpu-used 4 -row-mt 1 -an vp9-fast.webm
frame=  300 fps= 75 q=32.0 Lsize=     657KiB time=00:00:10.00 bitrate= 538.2kbits/s speed=2.49x elapsed=0:00:04.02
```

## 音声の組み合わせ

WebM に入れられる音声は Vorbis と Opus だけである。`.webm` に出力すれば既定で Opus になるので、指定しなくてよい。AV1 を MP4 に入れるときの音声は、AAC か Opus にする。
