# `-b:v` / `-pass`: ビットレートを指定する

アップロード先に 25 メガバイトの上限がある。回線の太さから、1 秒あたりに送れるデータの量が決まっている。こういうときは、品質ではなく大きさの側を先に決めたい。`-crf` は品質を保つ方式なので、できあがるまで大きさが分からない。大きさを決めるには、ビットレートを指定する。

`-b:v` は映像の目標のビットレートを指定する。`1M` は毎秒 1 メガビット、`500k` は毎秒 500 キロビットである。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -b:v 1M -an b1m.mp4
$ ffprobe -v error -show_entries format=bit_rate,size -of default=nw=1 b1m.mp4
size=1261109
bit_rate=1008887
```

10 秒で毎秒 1 メガビットなら、全体で 10 メガビット、つまり 1.25 メガバイトになる。結果は 1.26 メガバイトで、ほぼ目標どおりになった。

## 目標の大きさから逆算する

大きさはビットレートと長さの掛け算で決まる。

```text
大きさ（ビット） = （映像のビットレート + 音声のビットレート） × 長さ（秒）
```

25 メガバイトに 60 秒の動画を収めるなら、25 × 8 = 200 メガビットを 60 秒で割って、全体で毎秒 3.3 メガビットまで使える。音声に 128 キロビットを割り当てれば、映像は毎秒 3.2 メガビットである。余裕を見て `-b:v 3M` あたりを指定する。

## `-pass`: 2 パスで目標に近づける

一回のエンコードでは、エンコーダーは先の場面を知らないままビットを配分する。前半で使いすぎれば後半を削るしかなく、長い動画では目標からずれたり、場面によって画質がばらついたりする。これを避けるには、2 回に分けてエンコードする。1 回めで映像全体を調べて、場面ごとの複雑さを記録する。2 回めで、その記録をもとにビットを配分する。

```console
$ ffmpeg -v error -y -i input.mp4 -c:v libx264 -b:v 1M -pass 1 -an -f null /dev/null
$ ffmpeg -v error -i input.mp4 -c:v libx264 -b:v 1M -pass 2 -an twopass.mp4
$ ffprobe -v error -show_entries format=bit_rate,size -of default=nw=1 twopass.mp4
size=1248134
bit_rate=998507
```

1 回めは記録を取るだけなので、出力は捨てる。`-f null /dev/null` は、何も書き出さない出力の指定である。Windows では `/dev/null` の代わりに `NUL` と書く。1 回めと 2 回めで、`-b:v` などエンコードの設定は同じにする。

1 回めの記録はカレントディレクトリの `ffmpeg2pass-0.log` と `ffmpeg2pass-0.log.mbtree` に書かれる。

```console
$ ls
b1m.mp4
ffmpeg2pass-0.log
ffmpeg2pass-0.log.mbtree
input.mp4
movie.mkv
subs.srt
twopass.mp4
```

**記録のファイルは自動では消えない。** 終わったら自分で消す。同じディレクトリで二つの 2 パスエンコードを同時に走らせると、記録のファイルを取り合う。そのときは `-passlogfile` で、記録のファイル名の先頭の部分を変える。

## `-maxrate` / `-bufsize`: 品質を保ちつつ上限を設ける

配信では、平均の大きさよりも「どの瞬間も回線の太さを超えない」ことが求められる。`-crf` で品質を決めたうえで、`-maxrate` でビットレートの上限を、`-bufsize` で上限を判定する区間の長さを指定できる。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 23 -maxrate 1M -bufsize 2M -an capped.mp4
$ ffprobe -v error -show_entries format=bit_rate -of default=nw=1 capped.mp4
bit_rate=1077034
```

`-crf 23` だけなら毎秒 3 メガビットほどになる映像が、上限の近くに抑えられた。`-bufsize` は `-maxrate` の 1 倍から 2 倍にすることが多い。小さくするほど上限が厳密に守られるが、動きの激しい場面の画質が落ちやすくなる。

## どれを使うか

| 目的 | 指定 |
|---|---|
| 画質を決めて、大きさは成り行きでよい | `-crf` |
| 大きさを決めたい | `-b:v` と 2 パス |
| 画質を決めたいが、瞬間のビットレートに上限がある | `-crf` と `-maxrate`、`-bufsize` |

手元に保存するだけなら `-crf` で足りる。ビットレートの指定が必要になるのは、大きさや回線に外から制約が付いているときである。
