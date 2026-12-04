# `-c copy`: 再エンコードせずに詰め替える

MP4 を MKV にしたいだけなのに、変換が終わるまで何分も待たされる。待っているあいだ `ffmpeg` がしているのは、映像を一枚ずつ展開して、同じコーデックで圧縮し直す作業である。コンテナを替えたいだけなら、この作業はいらない。

`-c copy` を付けると、`ffmpeg` はストリームを展開せず、圧縮されたままのパケットを新しいコンテナに書き写す。これをストリームコピーと呼ぶ。

![再エンコードではパケットを decoder と encoder に通し、-c copy ではパケットを demuxer から muxer へそのまま渡す](../images/copy-vs-transcode.svg)

二つを比べてみる。`-stats` は、`-v error` で消した進捗の行だけを表示するオプションである。

```console
$ ffmpeg -v error -stats -i input.mp4 reencoded.mkv
frame=  300 fps=124 q=-1.0 Lsize=    3682KiB time=00:00:10.00 bitrate=3016.7kbits/s speed=4.13x elapsed=0:00:02.42
$ ffmpeg -v error -stats -i input.mp4 -c copy copied.mkv
frame=  300 fps=0.0 q=-1.0 Lsize=    3968KiB time=00:00:10.00 bitrate=3249.0kbits/s speed=1.56e+03x elapsed=0:00:00.00
```

行の終わり近くにある `speed` が再生する速さの何倍で処理できたかを示す。`e+03` は 1000 倍を掛けるという表記で、ストリームコピーは 1500 倍あまりの速さになっている。再エンコードは 10 秒の動画に 2 秒ほどかかったが、ストリームコピーは一瞬で終わっている。数値は実行するたびに変わるが、桁の違いは変わらない。

速さのほかに、ストリームコピーには劣化しないという利点がある。H.264 や AAC は圧縮するたびに元の情報を少し捨てる。パケットを書き写すだけなら何も捨てないので、中身は入力と同じである。

## ストリームコピーでできないこと

パケットを展開しないので、フレームに手を加える処理はできない。大きさを変える、文字を重ねる、音量を変えるといったフィルターは、どれも再エンコードが必要になる。コーデックを変えることも、ビットレートを下げることもできない。

もう一つの制約は、出力のコンテナがそのコーデックを入れられなければならないことである。WebM に H.264 は入れられないので、次のコマンドは失敗する。

```console
$ ffmpeg -v error -i input.mp4 -c copy output.webm
[webm @ 0x6525b3e82dc0] Only VP8 or VP9 or AV1 video and Vorbis or Opus audio and WebVTT subtitles are supported for WebM.
[out#0/webm @ 0x6525b3e83240] Could not write header (incorrect codec parameters ?): Invalid argument
```

**失敗しても、出力のファイルは作られたまま残る。** 中身のない `output.webm` ができているので、消しておく。

```console
$ ls -sh output.webm
4.0K output.webm
$ rm output.webm
```

## 映像だけ、音声だけをコピーする

`-c copy` はすべてのストリームにかかる。`-c:v copy` と `-c:a copy` のように分けて書くと、片方だけをコピーできる。次の例は、映像はそのままにして、音声だけを Opus にエンコードし直す。

```console
$ ffmpeg -v error -i input.mp4 -c:v copy -c:a libopus output.mkv
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 output.mkv
h264,video
opus,audio
```

動画の変換で時間がかかるのは、ほとんどが映像のエンコードである。映像をコピーできるなら、音声をエンコードし直しても待ち時間はわずかで済む。

ストリームコピーで時間の範囲を切り出すときには、切り口が指定した位置からずれることがある。理由と対処は[「キーフレームと `-c copy`: 切り口がずれる理由」](../time/keyframes.md)で説明する。
