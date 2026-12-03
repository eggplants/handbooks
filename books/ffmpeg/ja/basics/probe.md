# `ffprobe`: ファイルの中身を調べる

変換がうまくいかないとき、原因はたいてい入力の側にある。思っていたコーデックではなかった、音声が二本入っていた、フレームレートが一定ではなかった。`ffmpeg` のオプションを考える前に、まず入力に何が入っているかを見る。そのためのコマンドが `ffprobe` である。

```console
$ ffprobe -hide_banner input.mp4
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'input.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    encoder         : Lavf63.16.100
  Duration: 00:00:10.00, start: 0.000000, bitrate: 3255 kb/s
  Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(progressive), 1280x720 [SAR 1:1 DAR 16:9], 3119 kb/s, 30 fps, 30 tbr, 15360 tbn (default)
    Metadata:
      handler_name    : VideoHandler
      encoder         : Lavc63.24.100 libx264
  Stream #0:1[0x2](und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 125 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
```

`-hide_banner` は、バージョンとビルドの設定の表示を省く。残った表示は上から順にコンテナ、ファイル全体の情報、ストリームの三つに分かれている。

## コンテナとファイル全体の情報

一行目の `Input #0, mov,mp4,m4a,3gp,3g2,mj2` はこのファイルを読んだ demuxer の名前である。MP4 と QuickTime（MOV）は構造がほぼ同じなので、一つの demuxer が両方を読む。名前がコンマで並んでいるのは、そのためである。

`Duration` の行には、長さ、開始時刻、全体のビットレートが並ぶ。ビットレートは 1 秒ぶんのデータに使われているビット数で、`3255 kb/s` なら 1 秒あたりおよそ 400 キロバイトになる。長さとビットレートを掛けると、ファイルの大きさになる。

## ストリームの行

`Stream #0:0` と `Stream #0:1` が中に入っているストリームである。`#0:0` は「0 番めの入力の、0 番めのストリーム」を表し、どちらも 0 から数える。この番号は `ffmpeg` でストリームを選ぶときにも使う。

映像の行は左から次のように読む。

| 表示 | 意味 |
|---|---|
| `h264 (High)` | コーデックとプロファイル |
| `yuv420p(progressive)` | ピクセルフォーマット。色の持ち方と、1 ピクセルあたりのビット数を表す |
| `1280x720` | 解像度 |
| `[SAR 1:1 DAR 16:9]` | ピクセルの縦横比と、表示するときの縦横比 |
| `3119 kb/s` | このストリームのビットレート |
| `30 fps` | フレームレート |
| `(default)` | プレーヤーが既定で選ぶストリームであるという印 |

音声の行はコーデック `aac (LC)`、サンプリング周波数 `48000 Hz`、チャンネルの配置 `stereo`、サンプルの形式 `fltp`、ビットレートの順に並ぶ。

`30 tbr` と `15360 tbn` は時刻の刻みに関する値で、普段は読み飛ばしてよい。

## 値を一つだけ取り出す

人が読むにはこの表示で足りるが、スクリプトで使うには向かない。`ffprobe` は、項目を選んで機械が読みやすい形で出力することもできる。例えば、長さだけを秒で取り出すには次のように書く。

```console
$ ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4
10.000000
```

`-show_entries` が表示する項目を、`-of` が出力の形式を決めている。書き方の詳細と、JSON で出力する方法は、[「`-show_entries` / `-of`: 必要な項目だけを取り出す」](../probe/entries.md)で説明する。
