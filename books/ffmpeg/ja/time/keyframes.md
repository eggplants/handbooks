# キーフレームと `-c copy`: 切り口がずれる理由

[「`-ss` / `-t` / `-to`: 範囲を切り出す」](trim.md)の最後で、4 秒めから 3 秒間をストリームコピーで切り出したら、7 秒の動画ができた。`ffmpeg` の不具合ではない。映像の圧縮のしくみから来る制約である。

## キーフレーム

H.264 のような映像のコーデックは、ほとんどのフレームを「前後のフレームとの差分」として記録する。差分だけでは絵にならないので、ところどころに、それだけで一枚の絵を復元できるフレームを置く。これをキーフレームと呼ぶ。再生はキーフレームからしか始められない。

`input.mp4` のどこにキーフレームがあるかは、`ffprobe` でパケットを表示すると分かる。`K` の印が付いているのがキーフレームである。

```console
$ ffprobe -v error -select_streams v -show_entries packet=pts_time,flags -of csv=p=0 input.mp4 | grep K
0.000000,K__
8.333333,K__
```

10 秒の動画に、キーフレームは 0 秒と 8.33 秒の二つしかない。libx264 は既定では最大 250 フレームに一つの間隔でキーフレームを置く。毎秒 30 フレームなら、8.33 秒に一つである。

## ストリームコピーで起きること

4 秒めから切り出したいが、4 秒めのフレームは差分である。再エンコードするなら、`ffmpeg` は 0 秒のキーフレームからデコードして 4 秒めの絵を作り、そこから新しくエンコードし直せる。ストリームコピーではパケットを作り直せないので、4 秒より前にあるキーフレーム、つまり 0 秒のパケットから書き写すことになる。

![再エンコードは指定した位置から、-c copy は手前のキーフレームから始まる](../images/seek-keyframes.svg)

その結果が 7 秒の動画である。映像は 0 秒から 7 秒までの 212 フレームが入っている。

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 -c copy fast.mkv
$ ffprobe -v error -show_entries format=duration -of csv=p=0 fast.mkv
7.066000
$ ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 fast.mkv
212
```

出力を MP4 にすると、様子が少し変わる。

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 -c copy fast.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 fast.mp4
3.066667
$ ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 fast.mp4
212
```

長さは 3 秒あまりと表示されるが、映像のパケットは同じ 212 個が入っている。MP4 には「ここから再生を始める」という指示を書き込めるので、`ffmpeg` は余分な 4 秒ぶんを再生しないように印を付けている。この指示に従うプレーヤーでは 4 秒めから再生されるが、従わないプレーヤーでは 0 秒めから再生される。ファイルの大きさも 7 秒ぶんである。

## `-ss` を出力の側に書くと、映像が消えることがある

出力のオプションとして `-ss` を書いたストリームコピーは、逆の向きにずれる。指定した位置より後ろにある最初のキーフレームまで、映像のパケットを捨てる。

```console
$ ffmpeg -v error -i input.mp4 -ss 4 -t 3 -c copy late.mp4
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 late.mp4
aac,audio
```

**映像のストリームがなくなった。** 4 秒より後ろのキーフレームは 8.33 秒にあり、切り出す範囲の 4 秒から 7 秒には一つもない。映像のパケットはすべて捨てられ、音声だけが残った。エラーも警告も出ないので、ストリームコピーで切り出したあとは、`ffprobe` で中身を確かめておく。

## 対処

指定した位置で正確に切るには、再エンコードするしかない。画質を保ちたいなら、[「`libx264` / `libx265`: `-crf` と `-preset` で品質を決める」](../video/x264.md)の `-crf` を小さめにする。音声はキーフレームの制約を受けないので、`-c:a copy` でコピーしてよい。

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 -c:v libx264 -crf 18 -c:a copy exact.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 exact.mp4
3.018667
```

多少のずれを許せるなら、ストリームコピーのまま、キーフレームのある位置で切る。あとで切り貼りすることが分かっている素材は、エンコードするときに `-g` でキーフレームの間隔を短くしておくとよい。`-g 30` は、30 フレームごとにキーフレームを置く。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -g 30 -c:a copy dense.mp4
$ ffprobe -v error -select_streams v -show_entries packet=pts_time,flags -of csv=p=0 dense.mp4 | grep K | head -5
0.000000,K__
1.000000,K__
2.000000,K__
3.000000,K__
4.000000,K__
$ ffmpeg -v error -ss 4 -i dense.mp4 -t 3 -c copy fast2.mkv
$ ffprobe -v error -show_entries format=duration -of csv=p=0 fast2.mkv
3.187000
```

1 秒ごとにキーフレームがあるので、4 秒めからの切り出しがほぼ 3 秒になった。キーフレームは差分のフレームより大きいので、間隔を短くするとファイルは大きくなる。
