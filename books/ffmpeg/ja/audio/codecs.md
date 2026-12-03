# `aac` / `libopus` / `libmp3lame`: コーデックとビットレートを選ぶ

音声のコーデックは入れるコンテナと、再生する相手で決まる。MP4 に入れるなら AAC、WebM に入れるなら Opus、音声だけを誰にでも渡すなら MP3、という組み合わせが多い。

| コーデック | エンコーダー | 主なコンテナ | ステレオのビットレートの目安 |
|---|---|---|---|
| AAC | `aac` | MP4、M4A、Matroska | 128k〜192k |
| Opus | `libopus` | WebM、Ogg、Matroska、MP4 | 96k〜128k |
| MP3 | `libmp3lame` | MP3 | 192k 前後、または `-q:a 2` |
| FLAC | `flac` | FLAC、Matroska | 指定しない |

ビットレートは `-b:a` で指定する。

```console
$ ffmpeg -v error -i audio.wav -c:a aac -b:a 192k music.m4a
$ ffmpeg -v error -i audio.wav -c:a libopus -b:a 96k music.opus
$ ffmpeg -v error -i audio.wav -c:a libmp3lame -b:a 192k music.mp3
$ ffmpeg -v error -i audio.wav -c:a flac music.flac
$ ls -sh audio.wav music.*
1.9M audio.wav
140K music.flac
236K music.m4a
236K music.mp3
132K music.opus
```

出力の拡張子からコーデックが一つに決まる形式では、`-c:a` を省ける。`music.mp3` なら libmp3lame、`music.flac` なら FLAC、`music.opus` なら libopus が選ばれる。

## `aac`: FFmpeg に組み込まれた AAC エンコーダー

`aac` は FFmpeg 自身が持つエンコーダーで、外部ライブラリなしで使える。`-b:a` を指定しなければ、ステレオでは毎秒 128 キロビットになる。このエンコーダーは 9.1 で大きく改良された。古い解説には「組み込みの AAC エンコーダーは音質が低いので、別のライブラリを使う」という助言があるが、それは古いバージョンについてのものである。

MP4 に入れる音声は迷ったら AAC にする。ほぼすべての機器が再生できる。

## `libopus`: 低いビットレートに強い

Opus は、同じビットレートなら AAC や MP3 より音質がよいとされ、低いビットレートでの音声通話や配信に広く使われている。

Opus が受け付けるサンプリング周波数は限られている。44100 Hz は使えない。44100 Hz の入力をそのまま渡すと、`ffmpeg` が自動で 48000 Hz に変換するので、普段は気にしなくてよい。`-ar 44100` と明示すると、エンコーダーに拒否される。

```console
$ ffmpeg -v error -i audio.wav -c:a libopus -ar 44100 bad.opus 2>&1 | head -7
[libopus @ 0x575c4bd58a80] Specified sample rate 44100 is not supported by the libopus encoder
[libopus @ 0x575c4bd58a80] Supported sample rates:
[libopus @ 0x575c4bd58a80]   48000
[libopus @ 0x575c4bd58a80]   24000
[libopus @ 0x575c4bd58a80]   16000
[libopus @ 0x575c4bd58a80]   12000
[libopus @ 0x575c4bd58a80]   8000
```

## `libmp3lame`: `-q:a` で品質を指定する

MP3 はビットレートを固定する方法と、品質を指定してビットレートを変動させる方法がある。`-b:a` が前者、`-q:a` が後者である。`-q:a` は 0 から 9 の値で、小さいほど高品質になる。2 がよく使われる。

```console
$ ffmpeg -v error -i audio.wav -c:a libmp3lame -q:a 2 vbr.mp3
$ ffprobe -v error -show_entries stream=codec_name,bit_rate -of default=nw=1 vbr.mp3
codec_name=mp3
bit_rate=48727
```

例の音声は単純な正弦波なので、ごく低いビットレートで済んでいる。品質を指定する方式は、音の複雑さに応じてビットレートが決まる。

`-q:a` の意味はエンコーダーごとに違う。libmp3lame では小さいほど高品質だが、libvorbis では大きいほど高品質である。別のコーデックに値を持ち越さない。

## 音声を変えない

音声に手を加える必要がなければ、`-c:a copy` でコピーする。映像だけをエンコードし直すときに、音声まで圧縮し直して劣化させる理由はない。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 28 -c:a copy smaller.mp4
```

コピーできないのは、出力のコンテナがそのコーデックを入れられないときと、音量の変更などのフィルターをかけるときである。
