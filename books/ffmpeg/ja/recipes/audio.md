# 音声を取り出す・差し替える

講演の動画から、通勤中に聞くための音声だけを取り出したい。あとから録り直したナレーションに、音声を差し替えたい。どちらも映像には手を加えないので、映像の再エンコードは要らない。

## 音声を取り出す

まず、入っている音声のコーデックを調べる。

```console
$ ffprobe -v error -select_streams a -show_entries stream=index,codec_name:stream_tags=language -of csv=p=0 movie.mkv
1,aac,jpn
2,aac,eng
```

AAC なので、`.m4a` にそのままコピーできる。`-vn` で映像を除き、`-c:a copy` で圧縮し直さずに書き写す。

```console
$ ffmpeg -v error -i movie.mkv -vn -sn -map 0:a:0 -c:a copy japanese.m4a
$ ffprobe -v error -show_entries stream=codec_name:format=duration -of default=nw=1 japanese.m4a
codec_name=aac
duration=10.001000
```

音声が複数あるので、`-map 0:a:0` で一本めを選んだ。コピーなので一瞬で終わり、音質も落ちない。

コーデックごとに、コピーして入れられる拡張子は決まっている。

| 音声のコーデック | 拡張子 |
|---|---|
| `aac` | `.m4a` |
| `mp3` | `.mp3` |
| `opus` | `.opus`、`.ogg` |
| `vorbis` | `.ogg` |
| `flac` | `.flac` |
| どれでも | `.mka`（Matroska） |

相手が MP3 を求めているなら、コピーはできないのでエンコードし直す。

```console
$ ffmpeg -v error -i movie.mkv -vn -map 0:a:0 -c:a libmp3lame -q:a 2 japanese.mp3
```

## 音声を消す

音声を消すだけなら、`-an` を付けて映像をコピーする。

```console
$ ffmpeg -v error -i input.mp4 -an -c:v copy mute.mp4
$ ffprobe -v error -show_entries stream=codec_type -of csv=p=0 mute.mp4
video
```

## 音声を差し替える

映像は動画から、音声は別のファイルから取る。`-map` で、どの入力の何を使うかを指定する。

```console
$ ffmpeg -v error -f lavfi -i sine=frequency=220:sample_rate=48000:duration=8 narration.wav
$ ffmpeg -v error -i input.mp4 -i narration.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k replaced.mp4
$ ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 replaced.mp4
video,10.000000
audio,8.000000
```

映像は 10 秒、音声は 8 秒である。長さが違っても、それぞれの長さのまま入る。最後の 2 秒は無音になる。

短いほうに合わせて切りたいときは、`-shortest` を付ける。

```console
$ ffmpeg -v error -i input.mp4 -i narration.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -shortest trimmed.mp4
$ ffprobe -v error -show_entries format=duration -of default=nw=1 trimmed.mp4
duration=8.000000
```

## 元の音声に BGM を重ねる

差し替えるのではなく、元の音声に別の音を混ぜるには、`amix` フィルターを使う。BGM は小さくしてから混ぜる。

```console
$ ffmpeg -v error -i input.mp4 -i narration.wav -filter_complex "[1:a]volume=0.3[bgm];[0:a][bgm]amix=inputs=2:duration=first[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 128k mixed.mp4
$ ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 mixed.mp4
video,10.000000
audio,10.000000
```

`volume=0.3` で BGM を元の三割の大きさにしている。`amix` の `duration=first` は、一本めの入力（元の音声）が終わったところで、出力を終える指定である。既定ではいちばん長い入力に合わせて続く。

## 音声を言語ごとに足す

元の音声を残したまま、別の言語の音声を二本めとして足すこともできる。

```console
$ ffmpeg -v error -i input.mp4 -i narration.wav -map 0 -map 1:a -c:v copy -c:a:0 copy -c:a:1 aac -metadata:s:a:0 language=jpn -metadata:s:a:1 language=eng dual.mp4
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language -of csv=p=0 dual.mp4
0,video,und
1,audio,jpn
2,audio,eng
```

`-map 0` で元のストリームをすべて選び、`-map 1:a` で足す音声を選んだ。元の音声は `-c:a:0 copy` でコピーし、足した音声だけを `-c:a:1 aac` でエンコードしている。
