# `setpts` / `atempo`: 速度を変える

長い作業の録画を、倍速にして短くしたい。一瞬の動きを、スローにして見せたい。速度を変えるには、映像と音声に別々のフィルターをかける。映像は `setpts`、音声は `atempo` である。

## `setpts`: 映像の速度を変える

`setpts` は、フレームの時刻を式で書き換える。`PTS` が元の時刻で、`0.5*PTS` と書けば、すべてのフレームの時刻が半分になる。フレームが半分の時間に詰まるので、倍速になる。

```console
$ ffmpeg -v error -i input.mp4 -vf "setpts=0.5*PTS" -an fast.mp4
$ ffprobe -v error -show_entries format=duration:stream=r_frame_rate,nb_frames -of default=nw=1 fast.mp4
r_frame_rate=30/1
nb_frames=152
duration=5.066016
```

10 秒の動画が 5 秒になった。掛ける値は速度の逆数である。2 倍速なら 0.5、4 倍速なら 0.25、半分の速さなら 2 を掛ける。

フレームの数は 300 からおよそ半分に減っている。時刻を詰めたままだと毎秒 60 フレームになるので、`ffmpeg` が出力のフレームレートを元の毎秒 30 フレームに保つよう、フレームを間引いた。

スローにするときは、フレームの間隔が広がる。

```console
$ ffmpeg -v error -i input.mp4 -vf "setpts=2*PTS" -an slow.mp4
$ ffprobe -v error -show_entries format=duration:stream=r_frame_rate,nb_frames -of default=nw=1 slow.mp4
r_frame_rate=15/1
nb_frames=300
duration=19.966667
```

長さは 20 秒になったが、フレームは 300 枚のままで、フレームレートが毎秒 15 フレームに下がった。絵は増えていないので、動きはかくかくして見える。なめらかなスローが欲しいなら、最初から高いフレームレートで撮っておく。毎秒 60 フレームで撮った動画なら、半分の速さにしても毎秒 30 フレームが残る。

## `atempo`: 音声の速度を変える

`atempo` は、音の高さを変えずに速さだけを変える。値は速度の倍率で、`setpts` とは向きが逆である。2 倍速なら 2 を渡す。

```console
$ ffmpeg -v error -i input.mp4 -vn -af "atempo=2" fast.m4a
$ ffprobe -v error -show_entries format=duration -of default=nw=1 fast.m4a
duration=5.006104
```

## 映像と音声を一緒に変える

映像と音声の両方が入った動画では、二つのフィルターを同時にかける。倍率を取り違えると、映像と音声の長さが合わなくなる。

```console
$ ffmpeg -v error -i input.mp4 -vf "setpts=0.5*PTS" -af "atempo=2" double.mp4
$ ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 double.mp4
video,5.066667
audio,5.006104
```

| 速度 | 映像 | 音声 |
|---|---|---|
| 2 倍 | `setpts=0.5*PTS` | `atempo=2` |
| 1.5 倍 | `setpts=PTS/1.5` | `atempo=1.5` |
| 半分 | `setpts=2*PTS` | `atempo=0.5` |

映像の式を `PTS/倍率` の形で書くと、音声と同じ数字を使えるので取り違えにくい。

`atempo` に渡せる値は 0.5 から 100 までである。0.5 より遅くしたいときは、`atempo=0.5,atempo=0.5` のように重ねる。

倍速にするだけなら、音声を捨ててしまう手もある。早送りの録画に音は要らないことが多い。その場合は `-an` を付けて、`setpts` だけをかける。

## 逆再生

`reverse` は映像を、`areverse` は音声を逆向きにする。

```console
$ ffmpeg -v error -i input.mp4 -vf reverse -af areverse -t 3 reversed.mp4
```

**`reverse` は、すべてのフレームをメモリーに読み込む。** 最後のフレームを最初に出すには、全部を読み終えるまで待つしかないためである。長い動画にかけると、メモリーを使い果たす。先に `-ss` と `-t` で必要な部分だけを切り出してから、逆再生にする。
