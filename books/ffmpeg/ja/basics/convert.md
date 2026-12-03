# `ffmpeg -i`: 形式を変換する

受け取った動画が手元のプレーヤーで開けない。あるいは、編集ソフトが読める形式に直したい。形式の変換は `ffmpeg` のいちばん基本の使い方で、入力と出力のファイル名を並べるだけでできる。

```console
$ ffmpeg -v error -i input.mp4 output.mkv
$ ls -sh
total 7.5M
3.9M input.mp4
3.6M output.mkv
```

`-i` に続けて入力を書き、最後に出力を書く。出力の形式を指定するオプションはない。`ffmpeg` は出力の拡張子 `.mkv` を見て、コンテナを Matroska に決めている。

## 何に変換されたか

コンテナは拡張子で決まった。では、中の映像と音声はどうなったのか。`ffprobe` で入力と出力を見比べると分かる。次の書き方はストリームごとにコーデックの名前と種類を一行ずつ表示する。

```console
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 input.mp4
h264,video
aac,audio
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 output.mkv
h264,video
vorbis,audio
```

映像は H.264 のままだが、音声は AAC から Vorbis に変わっている。コーデックを指定しなかったので、`ffmpeg` は出力のコンテナごとに決まっている既定のエンコーダーを使った。Matroska の既定は、映像が H.264、音声が Vorbis である。

**映像のコーデックが同じ H.264 でも、映像はエンコードし直されている。** `ffmpeg` は、指定がなければすべてのストリームを展開して圧縮し直す。圧縮し直すと時間がかかり、画質もわずかに落ちる。コーデックを変えなくてよいときに圧縮し直さない方法は、[「`-c copy`: 再エンコードせずに詰め替える」](copy.md)で説明する。

## `-c:v` / `-c:a`: コーデックを選ぶ

既定に任せず、コーデックを自分で選ぶには `-c` を使う。`-c:v` が映像、`-c:a` が音声のエンコーダーである。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx265 -c:a libopus output2.mkv
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 output2.mkv
hevc,video
opus,audio
$ ls -sh
total 9.9M
3.9M input.mp4
3.6M output.mkv
2.4M output2.mkv
```

`libx265` は H.265（HEVC）の、`libopus` は Opus のエンコーダーである。`ffprobe` はコーデックの名前を表示するので、`hevc` と `opus` になる。エンコーダーの名前とコーデックの名前が違うのは、一つのコーデックに複数のエンコーダーがありうるためである。

`-c:v` と `-c:a` は出力のオプションなので、出力のファイル名より前に書く。出力のあとに書いたオプションは、どのファイルにもかからない。

## 音声だけのファイルにする

出力を音声の形式にすると、映像は自動的に落とされる。

```console
$ ffmpeg -v error -i input.mp4 output.mp3
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 output.mp3
mp3,audio
```

MP3 は映像を入れられないコンテナなので、`ffmpeg` は音声のストリームだけを選んだ。どのストリームが選ばれるかの規則と、自分で選ぶ方法は、[「`-map`: 出力に入れるストリームを選ぶ」](../cli/map.md)にまとめた。

## `-y` / `-n`: 出力がすでにあるとき

出力と同じ名前のファイルがあると、`ffmpeg` は上書きしてよいかを尋ねる。

```console
$ ffmpeg -v error -i input.mp4 output.mkv
File 'output.mkv' already exists. Overwrite? [y/N]
```

`y` と答えると上書きし、それ以外では何もせずに終わる。スクリプトの中では尋ねられても答えられないので、先に決めておく。`-y` は尋ねずに上書きし、`-n` は尋ねずに終了する。

```console
$ ffmpeg -v error -n -i input.mp4 output.mkv
File 'output.mkv' already exists. Exiting.
Error opening output file output.mkv.
Error opening output files: File exists
$ ffmpeg -v error -y -i input.mp4 output.mkv
```

**入力と同じファイル名を出力に指定することはできない。** `ffmpeg` は入力を読みながら出力を書くので、同じファイルを指定するとエラーで止まる。

```console
$ ffmpeg -v error -y -i input.mp4 input.mp4
Output input.mp4 same as Input #0 - exiting
Error opening output file input.mp4.
Error opening output files: Invalid argument
```

変換した結果で元のファイルを置き換えたいときは、別の名前で書き出してから `mv` する。

## 拡張子から形式が決まらないとき

知らない拡張子を出力に指定すると、`ffmpeg` はコンテナを決められずに止まる。

```console
$ ffmpeg -v error -i input.mp4 output.xyz
[AVFormatContext @ 0x5fff321ebac0] Unable to choose an output format for 'output.xyz'; use a standard extension for the filename or specify the format manually.
[out#0 @ 0x5fff321c0d80] Error initializing the muxer for output.xyz: Invalid argument
Error opening output file output.xyz.
Error opening output files: Invalid argument
```

このときは `-f` でコンテナを指定する。`-f matroska output.xyz` と書けば、拡張子に関係なく Matroska で書き出す。`-f` は、出力を標準出力やパイプに流すときにも必要になる。指定できる名前は `ffmpeg -formats` で一覧できる。
