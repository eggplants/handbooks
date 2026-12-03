# ハードウェアエンコーダー

長い動画を何本もエンコードすると、CPU が何時間も回り続ける。GPU や専用の回路を持つマシンなら、エンコードをそちらに任せて、数倍の速さで終わらせられる。その代わり、同じビットレートでの画質は libx264 や libx265 に及ばないことが多い。速さが欲しい録画や配信に向いていて、大きさを切り詰めたい保存用には向かない。

ハードウェアエンコーダーは、機器とドライバーがそろっていないと動かない。本書の実行環境には対応する機器がないので、このページのコマンドは実行していない。書き方だけを示す。

## 使えるものを調べる

エンコーダーの名前はコーデックの名前にハードウェアの方式を付けた形をしている。

| 方式 | 対象 | エンコーダーの例 |
|---|---|---|
| NVENC | NVIDIA の GPU | `h264_nvenc`、`hevc_nvenc`、`av1_nvenc` |
| QSV | Intel の GPU | `h264_qsv`、`hevc_qsv`、`av1_qsv` |
| AMF | AMD の GPU（Windows） | `h264_amf`、`hevc_amf` |
| VAAPI | Linux の Intel、AMD の GPU | `h264_vaapi`、`hevc_vaapi` |
| VideoToolbox | macOS | `h264_videotoolbox`、`hevc_videotoolbox` |

手元の `ffmpeg` に含まれているかどうかは、`-encoders` で調べる。

```console
$ ffmpeg -hide_banner -encoders | grep -E "nvenc|qsv|amf|vaapi|videotoolbox"
```

一覧に出てきても、そのマシンで動くとは限らない。一覧はビルドのときに有効にしたものを示すだけである。実際に短い動画をエンコードして確かめる。

`-hwaccels` は、ハードウェアでのデコードに使える方式を表示する。本書の実行環境では次のようになる。

```console
$ ffmpeg -hide_banner -hwaccels
Hardware acceleration methods:
drm
```

## エンコードする

エンコーダーの名前を `-c:v` に渡す。

```console
$ ffmpeg -i input.mp4 -c:v h264_nvenc -preset p5 -cq 23 -c:a copy output.mp4
$ ffmpeg -i input.mp4 -c:v h264_videotoolbox -b:v 4M -c:a copy output.mp4
```

品質の指定はエンコーダーごとに違い、libx264 の `-crf` は使えない。`h264_nvenc` なら `-cq`、`h264_qsv` なら `-global_quality`、`h264_vaapi` なら `-qp` が近い役割を持つ。`h264_videotoolbox` は `-b:v` でビットレートを指定するか、`-q:v` で品質を指定する。使えるオプションは `ffmpeg -h encoder=h264_nvenc` のようにして調べる。

## デコードもハードウェアに任せる

`-hwaccel` を入力のオプションとして書くと、デコードもハードウェアで行う。

```console
$ ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i input.mp4 -c:v h264_nvenc -c:a copy output.mp4
```

`-hwaccel_output_format cuda` は、デコードしたフレームを GPU のメモリーに置いたままにする指定である。フレームをメインメモリーへ写す手間が省けるが、`scale` のような通常のフィルターは使えなくなる。GPU の上で動く専用のフィルター（NVIDIA なら `scale_cuda`）を使う。

VAAPI では使うデバイスを指定し、フレームを GPU に送るフィルターを挟む。

```console
$ ffmpeg -vaapi_device /dev/dri/renderD128 -i input.mp4 -vf 'format=nv12,hwupload' -c:v h264_vaapi -qp 23 -c:a copy output.mp4
```

うまく動かないときは、まず `-hwaccel` を外して、エンコードだけをハードウェアに任せる形で試す。原因がデコードの側にあるのか、エンコードの側にあるのかを切り分けられる。
