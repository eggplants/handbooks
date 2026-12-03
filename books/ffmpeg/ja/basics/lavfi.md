# `-f lavfi`: テスト用の映像と音声を作る

オプションを試したいが、手元に適当な動画がない。あっても、長すぎたり、人に見せられない内容だったりする。`ffmpeg` には映像や音声を生成するフィルターがあり、それを入力として使える。[「基本的な使い方」](README.md)で `input.mp4` を作ったのも、この方法である。

```console
$ ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=30 -t 5 test.mp4
$ ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration -of default=nw=1 test.mp4
codec_name=h264
width=640
height=360
r_frame_rate=30/1
duration=5.000000
```

`-f lavfi` は、次の `-i` をファイル名ではなくフィルターの記述として読むように指定する。lavfi はフィルターのライブラリである libavfilter の略である。`testsrc2` がフィルターの名前で、`=` のあとにそのフィルターのオプションを `名前=値` の形で `:` で区切って並べる。

![testsrc2 が生成する映像。色の帯とグラデーションの上に、時刻とフレーム番号が表示される](../images/testsrc2.png)

`testsrc2` の映像には時刻とフレームの番号が描かれているので、切り出しや速度の変更がどう働いたかを目で確かめられる。

**`-t` で長さを決めないと、生成は終わらない。** 生成するフィルターは止められるまで映像を出し続ける。`-t 5` は、出力が 5 秒になったところで打ち切る指定である。フィルターの側で `testsrc2=duration=5` と書いてもよい。

## よく使う生成元

| フィルター | 生成するもの | 例 |
|---|---|---|
| `testsrc2` | 時刻の入ったテスト映像 | `testsrc2=size=1280x720:rate=30` |
| `smptebars` | カラーバー | `smptebars=size=1280x720` |
| `color` | 単色の映像 | `color=c=black:size=1280x720` |
| `sine` | 正弦波の音 | `sine=frequency=440` |
| `anullsrc` | 無音 | `anullsrc=r=48000:cl=stereo` |

映像と音声を両方入れるには、`-f lavfi -i` を二回書く。`-f lavfi` は直後の `-i` にだけかかるので、入力ごとに付ける。

```console
$ ffmpeg -v error -f lavfi -i smptebars=size=640x360 -f lavfi -i sine=frequency=1000 -t 5 bars.mp4
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 bars.mp4
h264,video
aac,audio
```

## 音のない動画に無音を付ける

生成するフィルターは、テストのほかにも使いみちがある。音声のない動画を受け付けないサービスに上げるときは、`anullsrc` で無音のストリームを足せばよい。

```console
$ ffmpeg -v error -i test.mp4 -f lavfi -i anullsrc=r=48000:cl=stereo -c:v copy -shortest silent.mp4
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 silent.mp4
h264,video
aac,audio
```

`anullsrc` は終わりなく無音を出すので、`-shortest` で、短いほうのストリーム（ここでは映像）が終わったところで出力を打ち切っている。映像は `-c:v copy` でそのまま書き写した。
