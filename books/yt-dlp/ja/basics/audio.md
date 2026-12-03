# `-x` / `-t`: 音声だけを取り出す

講演や音楽のように、映像が要らない動画がある。音声だけの形式を `-f` で選んでもよいが、拡張子が `webm` の音声ファイルは、音楽プレーヤーで扱いにくいことがある。`-x` は、音声を取得したうえで、音声ファイルとして一般的な形に直すところまでを行う。

## `-x`: 音声ファイルにする

`-x`（`--extract-audio`）を付けると、yt-dlp はいちばんよい音声の形式を選び、ダウンロードしたあと ffmpeg で音声ファイルに変換する。

```console
$ yt-dlp -x 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 251
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
[download] 100% of    2.36MiB in 00:00:00 at 9.54MiB/s
[ExtractAudio] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].opus
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].webm (pass -k to keep)
$ ls
Caminandes 3： Llamigos [SkVqJ1SGeL0].opus
```

選ばれたのは音声だけの形式 `251` で、映像は取得していない。`251` は Opus という音声コーデックのデータを `webm` に入れたものなので、`[ExtractAudio]` の段階で中身を `.opus` のファイルに入れ直している。このとき音声のデータは作り直されないので、音質は変わらない。

音声だけの形式がないサイトでは、映像と音声が一つになった形式を取得し、そこから音声を取り出す。`-x` には ffmpeg と ffprobe が必要になる。

## `--audio-format`: 形式を指定する

`--audio-format` で、できあがるファイルの形式を指定できる。

```console
$ yt-dlp -x --audio-format mp3 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 251
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
[download] 100% of    2.36MiB in 00:00:00 at 12.27MiB/s
[ExtractAudio] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp3
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].webm (pass -k to keep)
```

指定できるのは `best`（既定）、`aac`、`alac`、`flac`、`m4a`、`mp3`、`opus`、`vorbis`、`wav` である。`best` は、もとのコーデックをそのまま使う。

**もとと違うコーデックを指定すると、音声は圧縮し直される。** 上の例では Opus を MP3 に変換している。圧縮し直すたびに音質は少し落ちるので、`flac` や `wav` を指定しても、もとの音より良くはならない。MP3 にしたい理由が再生する機器の都合でなければ、`--audio-format` を付けないほうがよい。

変換するときの品質は `--audio-quality` で決める。`0`（最良）から `10`（最低）までの数か、`128K` のようなビットレートを渡す。既定は `5` である。

## `-t`: プリセットを使う

よく使う指定の組には、あらかじめ名前が付いている。`-t`（`--preset-alias`）にその名前を渡す。

```console
$ yt-dlp -t mp3 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[ExtractAudio] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp3
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].webm (pass -k to keep)
```

`-t mp3` は、MP3 の音声の形式があればそれを選び、なければいちばんよい音声を選んで MP3 に変換する。プリセットは五つある。

| プリセット | 内容 |
|---|---|
| `-t mp3` | 音声を MP3 にする |
| `-t aac` | 音声を AAC にする |
| `-t mp4` | H.264 と AAC を優先して、`mp4` のファイルにする |
| `-t mkv` | `mkv` のファイルにする |
| `-t sleep` | リクエストとダウンロードのあいだに待ち時間を入れる |

それぞれがどのオプションに展開されるかは[「`--alias` / `-t`: オプションの組に名前を付ける」](../config/alias.md)に載せた。再生する機器を選ばない動画ファイルが欲しいときは、`-t mp4` が手軽である。
