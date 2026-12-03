# `hstack` / `xstack`: 動画を並べる

エンコードの設定を変える前と後を、左右に並べて見比べたい。四台のカメラの映像を、一つの画面に収めたい。映像を並べるフィルターは三つある。横に並べる `hstack`、縦に並べる `vstack`、自由な配置に並べる `xstack` である。

比べる相手として、カラーバーの動画を用意する。

```console
$ ffmpeg -v error -f lavfi -i smptebars=size=1280x720:rate=30 -f lavfi -i sine=frequency=880:sample_rate=48000 -t 10 -ac 2 other.mp4
```

## `hstack` / `vstack`: 横と縦に並べる

```console
$ ffmpeg -v error -i input.mp4 -i other.mp4 -filter_complex "[0:v][1:v]hstack" -map 0:a -c:a copy side.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x side.mp4
2560x720
```

1280×720 が二つ並んで、2560×720 になった。音声は `-map 0:a` で一本めのものを選んでいる。`vstack` に替えると縦に並び、1280×1440 になる。三本以上を並べるときは、`hstack=inputs=3` のように本数を指定する。

**`hstack` は高さが、`vstack` は幅がそろっていないと失敗する。**

```console
$ ffmpeg -v error -f lavfi -i smptebars=size=640x360:rate=30 -t 10 small.mp4
$ ffmpeg -v error -i input.mp4 -i small.mp4 -filter_complex "[0:v][1:v]hstack" -an bad.mp4 2>&1 | head -1
[Parsed_hstack_0 @ 0x770444002680] Input 1 height 360 does not match input 0 height 720.
```

大きさの違う動画は先に `scale` でそろえてから並べる。並べると画面が大きくなりすぎるときも、先に縮めておく。

```console
$ ffmpeg -v error -i input.mp4 -i small.mp4 -filter_complex "[0:v]scale=640:360[l];[1:v]scale=640:360[r];[l][r]hstack" -an fixed.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x fixed.mp4
1280x360
```

## 同じ動画の前と後を比べる

設定を変えた二つのエンコード結果を並べると、画質の違いを確かめやすい。左半分に片方、右半分にもう片方を置くには、それぞれを `crop` で半分に切ってから並べる。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 18 -an high.mp4
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 40 -an low.mp4
$ ffmpeg -v error -i high.mp4 -i low.mp4 -filter_complex "[0:v]crop=iw/2:ih:0:0[l];[1:v]crop=iw/2:ih:iw/2:0[r];[l][r]hstack" compare.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x compare.mp4
1280x720
```

`crop=iw/2:ih:0:0` が左半分、`crop=iw/2:ih:iw/2:0` が右半分を切り出す。並べた結果は元と同じ 1280×720 で、中央を境に、左が高品質、右が低品質の映像になる。

## `xstack`: 格子に並べる

2×2 に並べるには、`hstack` と `vstack` を組み合わせることもできるが、`xstack` なら一度に書ける。`layout` に、それぞれの映像の左上の位置を `|` で区切って並べる。

```console
$ ffmpeg -v error -i input.mp4 -i other.mp4 -filter_complex "[0:v]scale=640:360[a];[1:v]scale=640:360[b];[0:v]scale=640:360,hflip[c];[1:v]scale=640:360,negate[d];[a][b][c][d]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0" -an grid.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x grid.mp4
1280x720
```

![四つの映像を 2×2 に並べた画面](../images/stack-result.png)

例では二本の動画を左右反転したものと色を反転したものを作って、四本にしている。同じ入力を二回使っているが、`[0:v]` のように入力を直接指すラベルは、何度使ってもよい。

位置は `x_y` の形で書き、`w0` と `h0` は 1 番めの映像の幅と高さを表す。

| 位置 | 意味 |
|---|---|
| `0_0` | 左上 |
| `w0_0` | 1 番めの幅だけ右。右上 |
| `0_h0` | 1 番めの高さだけ下。左下 |
| `w0_h0` | 右下 |

`+` で足し算ができるので、3 列めは `w0+w1_0` と書く。すべての映像の大きさがそろっているなら、`xstack=inputs=4:grid=2x2` と書くだけでもよい。

## 長さと音声

並べる動画の長さが違うと、既定では、いちばん長いものに合わせて続く。先に終わった映像は最後のフレームで止まったままになる。短いほうに合わせて切るには、`hstack=shortest=1` のように指定する。

音声は自動では混ざらない。どれか一本を `-map` で選ぶか、`amix` で混ぜる。

```console
$ ffmpeg -v error -i input.mp4 -i other.mp4 -filter_complex "[0:v][1:v]hstack[v];[0:a][1:a]amix=inputs=2[a]" -map "[v]" -map "[a]" both.mp4
$ ffprobe -v error -show_entries stream=codec_type -of csv=p=0 both.mp4
video
audio
```
