# `-hide_banner` / `-loglevel` / `-stats`: ログと進捗を読む

`ffmpeg` を実行すると、画面が数十行の文字で埋まる。慣れないうちは、変換が成功したのか失敗したのかも、この中から読み取りにくい。ただし、表示される順番は毎回同じである。順番を知っていれば、見るべき行はすぐに見つかる。

エンコーダーの統計が出ないよう、ストリームコピーで実行した例を見る。

```console
$ ffmpeg -hide_banner -i input.mp4 -c copy output.mkv
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'input.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    encoder         : Lavf63.16.100
  Duration: 00:00:10.00, start: 0.000000, bitrate: 3255 kb/s
  Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(progressive), 1280x720 [SAR 1:1 DAR 16:9], 3119 kb/s, 30 fps, 30 tbr, 15360 tbn (default)
    Metadata:
      handler_name    : VideoHandler
      encoder         : Lavc63.24.100 libx264
  Stream #0:1[0x2](und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 125 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
Stream mapping:
  Stream #0:0 -> #0:0 (copy)
  Stream #0:1 -> #0:1 (copy)
Output #0, matroska, to 'output.mkv':
  Metadata:
    encoder         : Lavf63.16.100
  Stream #0:0(und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(progressive), 1280x720 [SAR 1:1 DAR 16:9], q=2-31, 3119 kb/s, 30 fps, 30 tbr, 1k tbn (default)
    Metadata:
      handler_name    : VideoHandler
      encoder         : Lavc63.24.100 libx264
  Stream #0:1(und): Audio: aac (LC) ([255][0][0][0] / 0x00FF), 48000 Hz, stereo, fltp, 125 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
Press [q] to stop, [?] for help
[out#0/matroska @ 0x62d06ec40240] video:3808KiB audio:154KiB subtitle:0KiB other streams:0KiB global headers:0KiB muxing overhead: 0.156025%
frame=  300 fps=0.0 q=-1.0 Lsize=    3968KiB time=00:00:10.00 bitrate=3249.0kbits/s speed=2.01e+03x elapsed=0:00:00.00
```

`-hide_banner` を付けなければ、この前にバージョンとビルドの設定が表示される。この表示をバナーと呼ぶ。バナーのあとは、次の四つの部分が順に並ぶ。

1. `Input #0`: 入力の内容。`ffprobe` の表示と同じものである。
2. `Stream mapping`: どの入力ストリームがどの出力ストリームになるか。
3. `Output #0`: 出力の内容。
4. `frame=` で始まる進捗の行。

## `Stream mapping`: 何が何になるか

うまくいかないときに最初に見るのが、この部分である。

```text
Stream mapping:
  Stream #0:0 -> #0:0 (copy)
  Stream #0:1 -> #0:1 (copy)
```

矢印の左が入力、右が出力で、括弧の中に処理が書かれる。ストリームコピーなら `(copy)`、再エンコードなら `(h264 (native) -> h264 (libx264))` のように、デコーダーとエンコーダーの名前が並ぶ。意図しないストリームが選ばれていないか、コピーのつもりが再エンコードになっていないかを、ここで確かめられる。

## 進捗の行

`frame=` の行は、処理が進むあいだ同じ行に上書きされ続ける。

| 項目 | 意味 |
|---|---|
| `frame` | 書き出した映像のフレーム数 |
| `fps` | 1 秒あたりに処理したフレーム数 |
| `q` | エンコーダーが使っている量子化の値。ストリームコピーでは `-1.0` |
| `size` | ここまでに書き出した大きさ。最後の行は `Lsize` になる |
| `time` | 書き出した長さ |
| `bitrate` | ここまでの平均のビットレート |
| `speed` | 再生する速さの何倍で処理しているか |
| `elapsed` | 経過した時間 |

長い変換では `time` と `speed` から残りの時間を見積もれる。2 時間の動画で `time=00:30:00`、`speed=2x` なら、残りの 1 時間半ぶんを倍速で処理するので、あと 45 分ほどである。

進捗の行のあとにエラーが出ずにプロンプトへ戻れば、変換は成功している。終了コードも 0 になる。

## `-loglevel`: 表示する量を変える

`-loglevel` は、どの重要度までのメッセージを表示するかを決める。`-v` と短く書ける。

| 値 | 表示されるもの |
|---|---|
| `quiet` | 何も表示しない |
| `fatal` | 続けられないエラーだけ |
| `error` | エラー |
| `warning` | エラーと警告 |
| `info` | 既定。ここまでに見た表示 |
| `verbose` | `info` より詳しい表示 |
| `debug` | デバッグ用の表示 |

本書の実行例が付けている `-v error` は、エラーだけを表示する指定である。バナーも `info` の表示なので、`-v error` を付ければ `-hide_banner` はいらない。

```console
$ ffmpeg -v error -i input.mp4 -c copy -y output.mkv
```

何も表示されない。**`-v error` は警告も消す。** 警告には、タイムスタンプの異常や、指定が無視されたことの知らせが含まれる。結果が思ったとおりにならないときは、`-v error` を外すか `-v warning` にして、もう一度実行する。

## `-stats` / `-progress`: 進捗だけを表示する

`-v error` は進捗の行も消す。長い変換で進み具合を見たいときは、`-stats` を足す。

```console
$ ffmpeg -v error -stats -i input.mp4 -y output.mkv
frame=  300 fps=126 q=-1.0 Lsize=    3682KiB time=00:00:10.00 bitrate=3016.7kbits/s speed= 4.2x elapsed=0:00:02.37
```

進捗をほかのプログラムで読みたいときは、`-progress` を使う。指定した出力先に、`名前=値` の形の行をまとまりで書き出す。`-` は標準出力である。

```console
$ ffmpeg -v error -nostats -progress - -i input.mp4 -c copy -y output.mkv
frame=300
fps=0.00
stream_0_0_q=-1.0
bitrate=3249.0kbits/s
total_size=4063384
out_time_us=10005333
out_time_ms=10005333
out_time=00:00:10.005333
dup_frames=0
drop_frames=0
speed=1.27e+03x
progress=end
```

変換の途中では、このまとまりが繰り返し書き出される。まとまりの最後の行は途中なら `progress=continue`、終わりなら `progress=end` になる。

## `-report`: ログをファイルに残す

不具合を報告するときや、あとで原因を調べたいときは、`-report` でログをファイルに残す。

```console
$ ffmpeg -v error -report -i input.mp4 -c copy -y output.mkv
$ ls
ffmpeg-20261203-143324.log
input.mp4
output.mkv
```

カレントディレクトリに `ffmpeg-日付-時刻.log` ができる。画面の表示を `-v error` で絞っていても、ファイルには `debug` の水準で書かれるので、短い変換でも数百行になる。

## `-nostdin`: キー入力を読ませない

ログに出てくる `Press [q] to stop, [?] for help` は実行中にキーを受け付けていることを示す。`q` を押すと、そこまでの出力を正しく閉じて終了する。

この仕組みはシェルスクリプトのループの中で問題を起こす。`while read` でファイル名を一行ずつ読みながら `ffmpeg` を呼ぶと、`ffmpeg` が標準入力から続きの文字を読み取ってしまい、次に読むファイル名の先頭が欠ける。スクリプトから呼ぶときは、`-nostdin` を付けて標準入力を読ませないようにする。実例は[「ディレクトリの動画をまとめて変換する」](../recipes/batch.md)にある。
