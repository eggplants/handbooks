# `-map`: 出力に入れるストリームを選ぶ

音声が二本入った動画を MP4 に変換したら、片方の音声が消えていた。字幕も入っていない。`ffmpeg` が壊したわけではなく、指定がなかったので、出力に入れるストリームを `ffmpeg` が自分で選んだ結果である。

```console
$ ffmpeg -v error -i movie.mkv auto.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 auto.mp4
0,h264,video,und
1,aac,audio,jpn
```

四本あったストリームが二本になった。

## 指定しないときの選び方

`-map` を書かないと、`ffmpeg` は種類ごとに一本ずつ、次の規則で選ぶ。

- 映像: 解像度がいちばん高いもの
- 音声: チャンネル数がいちばん多いもの
- 字幕: 最初に見つかったもの。ただし、出力のコンテナに字幕の既定のエンコーダーがあり、字幕の種類（文字か画像か）がそれと合うときに限る

同点なら、番号の小さいほうが選ばれる。`movie.mkv` の二本の音声はどちらもステレオなので、先にある日本語が選ばれた。MP4 には字幕の既定のエンコーダーがないので、字幕は選ばれなかった。

この規則は、映像と音声が一本ずつの動画ではちょうどよく働く。それ以外のときは、`-map` で自分で選ぶ。

## `-map` の書き方

`-map` には「入力の番号」か「入力の番号:ストリーム指定子」を渡す。`-map` を一つでも書くと自動の選択は行われなくなり、書いたものだけが出力に入る。

![入力の四つのストリームのうち、-map で指定した映像と二つ目の音声だけが出力に入る](../images/map.svg)

映像と英語の音声だけを取り出すには、次のように書く。

```console
$ ffmpeg -v error -i movie.mkv -map 0:v -map 0:a:1 -c copy eng.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 eng.mp4
0,h264,video,und
1,aac,audio,eng
```

出力のストリームは `-map` を書いた順に並ぶ。`-map 0:a:1 -map 0:v` と書けば、音声が 0 番、映像が 1 番になる。

すべてのストリームを入れるには、指定子を付けずに `-map 0` と書く。

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy all.mkv
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 all.mkv
0,h264,video
1,aac,audio,jpn
2,aac,audio,eng
3,ass,subtitle,jpn
```

ストリームコピーでコンテナを替えるときは、`-map 0 -c copy` を組にして覚えておくとよい。`-c copy` だけでは、音声や字幕が減ることがある。

## 入れられないストリームがあるとき

`-map 0` は、出力のコンテナに入れられないストリームがあると失敗する。`movie.mkv` の字幕は ASS で、MP4 には入れられない。

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy all.mp4
[mp4 @ 0x585d5fd06600] Could not find tag for codec ass in stream #3, codec not currently supported in container
[out#0/mp4 @ 0x585d5fd26b40] Could not write header (incorrect codec parameters ?): Invalid argument
```

対処は二つある。一つは、入れられないストリームを除くことである。`-map` に `-` を付けると、それまでに選んだものから取り除く指定になる。

```console
$ ffmpeg -v error -i movie.mkv -map 0 -map -0:s -c copy nosub.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 nosub.mp4
0,h264,video,und
1,aac,audio,jpn
2,aac,audio,eng
```

もう一つは、そのストリームだけをコンテナに合うコーデックに変換することである。MP4 に入れられる文字の字幕は `mov_text` なので、字幕だけエンコードし直す。

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy -c:s mov_text all.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 all.mp4
0,h264,video,und
1,aac,audio,jpn
2,aac,audio,eng
3,mov_text,subtitle,jpn
```

## `?`: なくてもエラーにしない

`-map` で指定したストリームが入力にないと、`ffmpeg` はエラーで止まる。

```console
$ ffmpeg -v error -i input.mp4 -map 0:v -map 0:s -c copy out.mkv
Stream map '' matches no streams.
To ignore this, add a trailing '?' to the map.
Failed to set value '0:s' for option 'map': Invalid argument
Error parsing options for output file out.mkv.
Error opening output files: Invalid argument
```

複数のファイルを同じコマンドで処理するときは、字幕があるファイルとないファイルが混ざる。指定の末尾に `?` を付けると、当てはまるストリームがなくてもエラーにならない。

```console
$ ffmpeg -v error -i input.mp4 -map 0:v -map 0:a? -map 0:s? -c copy out.mkv
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name -of csv=p=0 out.mkv
0,h264,video
1,aac,audio
```

## 別々の入力から集める

入力が複数あるときは、入力の番号を変えて `-map` を書く。次の例は `input.mp4` の映像に、別に用意した音声を組み合わせる。

```console
$ ffmpeg -v error -f lavfi -i sine=frequency=220:duration=10 narration.wav
$ ffmpeg -v error -i input.mp4 -i narration.wav -map 0:v -map 1:a -c:v copy -c:a aac replaced.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name -of csv=p=0 replaced.mp4
0,h264,video
1,aac,audio
```

`-map 0:v` が最初の入力の映像を、`-map 1:a` が二番めの入力の音声を選ぶ。`input.mp4` に元からあった音声は選ばなかったので出力に入らない。

## `-vn` / `-an` / `-sn`: 種類ごとに除く

ある種類のストリームをすべて除くだけなら、`-map` より短い書き方がある。`-vn` は映像を、`-an` は音声を、`-sn` は字幕を出力に入れない。

```console
$ ffmpeg -v error -i movie.mkv -an -sn -c copy video-only.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name -of csv=p=0 video-only.mp4
0,h264,video
```

これらは自動の選択にも `-map` にも重ねて働く。`-map 0 -an` と書けば、すべてのストリームから音声を除いたものが出力に入る。
