# `volume` / `loudnorm`: 音量をそろえる

録画した会議の声が小さくて、再生する側の音量を最大にしても聞き取りにくい。複数の動画をつないだら、切り替わるたびに音量が変わる。音量を変えるフィルターは二つある。全体を一定の倍率で変える `volume` と、聞こえる大きさを測って目標に合わせる `loudnorm` である。

## 今の音量を測る

変える前に、今の音量を測る。`volumedetect` フィルターは音声を最後まで読んで、平均と最大の音量を表示する。測るだけなので、出力は `-f null -` で捨てる。

```console
$ ffmpeg -hide_banner -i audio.wav -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
[Parsed_volumedetect_0 @ 0x72db40002400] mean_volume: -24.1 dB
[Parsed_volumedetect_0 @ 0x72db40002400] max_volume: -20.7 dB
```

単位の dB は記録できる最大の大きさを 0 とした値で、負の数が大きいほど小さな音である。`max_volume` が `-20.7 dB` なら、いちばん大きい瞬間でも、最大まで 20.7 dB の余裕がある。

## `volume`: 一定の倍率で変える

`volume` には倍率か dB の値を渡す。

```console
$ ffmpeg -v error -i audio.wav -af volume=6dB louder.wav
$ ffmpeg -hide_banner -i louder.wav -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
[Parsed_volumedetect_0 @ 0x7c704c002400] mean_volume: -18.1 dB
[Parsed_volumedetect_0 @ 0x7c704c002400] max_volume: -14.7 dB
```

平均も最大も、ちょうど 6 dB ずつ上がった。`volume=2` と倍率で書いても、ほぼ同じ結果になる。6 dB がおおよそ 2 倍にあたる。

**上げすぎると音が割れる。** 最大の音量が 0 dB を超えるぶんは、記録できずに切り捨てられる。`max_volume` が `-20.7 dB` なら、上げてよいのは 20.7 dB までである。先に `volumedetect` で測り、`max_volume` の絶対値より少し小さい値を指定する。

## `loudnorm`: 聞こえる大きさを目標に合わせる

最大の音量が同じでも、聞こえる大きさは同じにならない。一瞬だけ大きな音がある録音と、ずっと同じ大きさの録音では、後者のほうが大きく聞こえる。放送や配信では、聞こえる大きさを LUFS という単位で測って、番組ごとにそろえている。`loudnorm` は、この測り方で音量を目標に合わせる。

```console
$ ffmpeg -v error -i audio.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 normalized.wav
```

| オプション | 既定 | 内容 |
|---|---|---|
| `I` | -24 | 目標の大きさ（LUFS）。配信では -16 から -14 がよく使われる |
| `TP` | -2 | 最大の音量の上限（dBTP） |
| `LRA` | 7 | 大きい部分と小さい部分の差の目標（LU） |

結果を `ebur128` フィルターで測ると、目標の -16 LUFS になっている。

```console
$ ffmpeg -hide_banner -i normalized.wav -af ebur128 -f null - 2>&1 | grep -A2 "Integrated loudness"
  Integrated loudness:
    I:         -16.0 LUFS
    Threshold: -26.0 LUFS
```

**`loudnorm` を通すと、サンプリング周波数が 192000 Hz になる。** `loudnorm` は最大の音量を正確に測るために、内部でサンプリング周波数を上げる。そのまま出力すると、ファイルが四倍の大きさになる。上の例のように `-ar 48000` で元の値に戻しておく。

```console
$ ffmpeg -v error -i audio.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 forgot.wav
$ ffprobe -v error -show_entries stream=sample_rate -of default=nw=1 forgot.wav
sample_rate=192000
$ ls -sh normalized.wav forgot.wav
7.4M forgot.wav
1.9M normalized.wav
```

## 動画の音量を変える

動画の音声にかけるときは、映像を `-c:v copy` でコピーし、音声だけをエンコードし直す。フィルターをかけるストリームはコピーできないので、`-c:a copy` は書けない。

```console
$ ffmpeg -v error -i input.mp4 -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:a aac normalized.mp4
```

## 2 回に分けて正確に合わせる

`loudnorm` を一回だけかけると、先の音を知らないまま、流れてくる音に合わせて音量を少しずつ動かす。静かな場面が持ち上がるなど、元の抑揚が変わることがある。あらかじめ全体を測っておき、その値を渡して二回めをかけると、全体を一定の倍率で動かすだけで済ませられる。

一回めは測るだけで、`print_format=json` で結果を表示させる。

```console
$ ffmpeg -hide_banner -i audio.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'
{
	"input_i" : "-21.75",
	"input_tp" : "-20.72",
	"input_lra" : "0.00",
	"input_thresh" : "-31.75",
	"output_i" : "-16.04",
	"output_tp" : "-14.93",
	"output_lra" : "0.00",
	"output_thresh" : "-26.04",
	"normalization_type" : "dynamic",
	"target_offset" : "0.04"
}
```

`input_i`、`input_tp`、`input_lra`、`input_thresh`、`target_offset` の値を、二回めに `measured_I`、`measured_TP`、`measured_LRA`、`measured_thresh`、`offset` として渡す。`linear=true` は、一定の倍率で動かす方式を使う指定である。

```console
$ ffmpeg -v error -i audio.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-21.75:measured_TP=-20.72:measured_LRA=0.00:measured_thresh=-31.75:offset=0.04:linear=true -ar 48000 normalized2.wav
$ ffmpeg -hide_banner -i normalized2.wav -af ebur128 -f null - 2>&1 | grep -A2 "Integrated loudness"
  Integrated loudness:
    I:         -16.0 LUFS
    Threshold: -26.0 LUFS
```
