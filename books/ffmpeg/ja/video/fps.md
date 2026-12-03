# `-r` / `-fps_mode`: フレームレートを変える

毎秒 60 フレームで録画した画面を、毎秒 30 フレームに落として小さくしたい。フレームレートは 1 秒あたりのフレームの数である。半分にすれば、エンコードするフレームも半分になる。

出力のオプションとして `-r` を書くと、`ffmpeg` はフレームを間引くか複製して、指定したフレームレートにそろえる。

```console
$ ffmpeg -v error -i input.mp4 -r 15 -an r15.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 r15.mp4
r_frame_rate=15/1
nb_frames=152
duration=10.133008
```

毎秒 30 フレームだった映像が、毎秒 15 フレームになった。長さはほぼ 10 秒のままで、フレームが一つおきに捨てられている。逆に大きい値を指定すると、同じフレームが複製される。

```console
$ ffmpeg -v error -i input.mp4 -r 60 -an r60.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 r60.mp4
r_frame_rate=60/1
nb_frames=600
duration=10.000000
```

フレームは 600 枚に増えたが、同じ絵が二枚ずつ並んでいるだけで、動きがなめらかになるわけではない。

## `fps` フィルター

同じことは `fps` フィルターでもできる。

```console
$ ffmpeg -v error -i input.mp4 -vf fps=15 -an f15.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames -of default=nw=1 f15.mp4
r_frame_rate=15/1
nb_frames=150
```

`-r` はフィルターをすべて通したあと、エンコードの直前でフレームをそろえる。`fps` フィルターはフィルターを並べた中の好きな位置に置ける。重い処理の前でフレームを減らしておけば、そのぶん速くなる。ほかのフィルターと組み合わせるときは、`fps` フィルターのほうが扱いやすい。

## 入力の `-r` は別の意味になる

**`-r` を `-i` の前に書くと、フレームの間引きではなく、再生の速さが変わる。** 入力のオプションとしての `-r` はファイルに記録されている時刻を無視して、「このフレームレートで撮られたもの」として読み直す指定である。

```console
$ ffmpeg -v error -r 60 -i input.mp4 -an in60.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 in60.mp4
r_frame_rate=60/1
nb_frames=300
duration=5.000000
```

フレームは 300 枚のままで、長さが 5 秒になった。毎秒 30 フレームで撮った 300 枚を毎秒 60 フレームとして読んだので、倍速になっている。フレームレートを落としたいだけなら、`-r` は出力の側に書く。

連番の画像を読むときのフレームレートは、`-r` ではなく `-framerate` で指定する。これは[「`-framerate` / `-pattern_type`: 連番の画像から動画を作る」](../stills/sequence.md)で説明する。

## `-fps_mode`: フレームレートが一定でない入力

スマートフォンや画面の録画は、フレームの間隔が一定でないことがある。これを可変フレームレートと呼ぶ。`-fps_mode` は、こうした入力の時刻をどう扱うかを決める。

| 値 | 動作 |
|---|---|
| `cfr` | フレームを複製、破棄して、一定のフレームレートにそろえる |
| `vfr` | 時刻をそのまま通す。同じ時刻のフレームが重なるときだけ破棄する |
| `passthrough` | 時刻に手を加えず、すべて通す |
| `auto` | 既定。出力のコンテナに合わせて `cfr` か `vfr` を選ぶ |

編集ソフトの中には、可変フレームレートの動画を読むと映像と音声がずれるものがある。そのときは、`-r` でフレームレートを決め、`-fps_mode cfr` で一定にそろえてから渡す。

```console
$ ffmpeg -v error -i input.mp4 -r 30 -fps_mode cfr -c:a copy cfr.mp4
$ ffprobe -v error -select_streams v -show_entries stream=r_frame_rate,avg_frame_rate -of default=nw=1 cfr.mp4
r_frame_rate=30/1
avg_frame_rate=30/1
```

`r_frame_rate` と `avg_frame_rate` が同じ値なら、フレームレートは一定である。二つが食い違っている動画は、可変フレームレートの可能性が高い。

以前は同じ指定を `-vsync` で書いた。`-vsync` は廃止されていて、9.1 では認識されない。

```console
$ ffmpeg -v error -i input.mp4 -vsync cfr -an old.mp4
Unrecognized option 'vsync'.
Error splitting the argument list: Option not found
```

古い解説のコマンドがこのエラーで止まったら、`-vsync` を `-fps_mode` に書き換える。値の `0`、`1`、`2` は、それぞれ `passthrough`、`cfr`、`vfr` にあたる。
