# HLS に分割する

長い動画を一つの MP4 のまま配信すると、見る側は途中から再生しにくく、回線が細くなっても画質を落とせない。HLS（HTTP Live Streaming）は、動画を数秒ごとの小さなファイルに分け、その一覧を書いたテキストファイルと一緒に置いておく配信の方式である。普通のウェブサーバーに置くだけで配信できる。

![ffmpeg は動画を数秒ごとのセグメントに分け、その一覧をプレイリストに書く](../images/hls.svg)

分けたファイルをセグメント、一覧をプレイリストと呼ぶ。プレーヤーはプレイリストを読み、必要なセグメントだけを順に取得する。

## 分割する

出力の拡張子を `.m3u8` にすると、`ffmpeg` は HLS として書き出す。

```console
$ mkdir hls
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 23 -g 60 -keyint_min 60 -sc_threshold 0 -c:a aac -b:a 128k -hls_time 2 -hls_playlist_type vod -hls_segment_filename "hls/seg%03d.ts" hls/index.m3u8
$ ls hls
index.m3u8
seg000.ts
seg001.ts
seg002.ts
seg003.ts
seg004.ts
```

10 秒の動画が 2 秒ずつの五つのセグメントになった。プレイリストの中身は次のようなテキストである。

```console
$ cat hls/index.m3u8
#EXTM3U
#EXT-X-VERSION:3
#EXT-X-TARGETDURATION:2
#EXT-X-MEDIA-SEQUENCE:0
#EXT-X-PLAYLIST-TYPE:VOD
#EXTINF:2.000000,
seg000.ts
#EXTINF:2.000000,
seg001.ts
#EXTINF:2.000000,
seg002.ts
#EXTINF:2.000000,
seg003.ts
#EXTINF:2.000000,
seg004.ts
#EXT-X-ENDLIST
```

`#EXTINF` の行がセグメントの長さ、その次の行がファイル名である。最後の `#EXT-X-ENDLIST` は、これ以上セグメントが増えないことを示す。

| オプション | 内容 |
|---|---|
| `-hls_time 2` | セグメントの長さの目標（秒）。既定は 2 |
| `-hls_playlist_type vod` | 録画済みの動画として書く。すべてのセグメントをプレイリストに載せる |
| `-hls_segment_filename` | セグメントのファイル名。`%03d` が連番になる |

**`-hls_playlist_type vod` を付けないと、プレイリストには最後の 5 個のセグメントしか残らない。** `ffmpeg` の HLS の出力は既定では生配信を想定していて、古いセグメントを一覧から外していく。録画済みの動画を分割するときは、`-hls_playlist_type vod` か `-hls_list_size 0` を付ける。

## キーフレームをそろえる

`-g 60 -keyint_min 60 -sc_threshold 0` は、キーフレームを正確に 60 フレームごと、つまり 2 秒ごとに置くための指定である。

セグメントはキーフレームから始まらなければならない。`ffmpeg` は、`-hls_time` の長さを過ぎたあとの最初のキーフレームで、セグメントを切る。キーフレームの間隔が長いと、セグメントも長くなる。`input.mp4` を再エンコードせずに分割すると、それが分かる。

```console
$ mkdir copy
$ ffmpeg -v error -i input.mp4 -c copy -hls_time 2 -hls_playlist_type vod -hls_segment_filename "copy/seg%03d.ts" copy/index.m3u8
$ grep EXTINF copy/index.m3u8
#EXTINF:8.333333,
#EXTINF:1.666667,
```

2 秒を指定したのに、8.33 秒と 1.67 秒の二つにしかならなかった。`input.mp4` のキーフレームが 0 秒と 8.33 秒にしかないためである。

三つのオプションの役割は、次のとおりである。

| オプション | 内容 |
|---|---|
| `-g 60` | キーフレームの間隔の上限を 60 フレームにする |
| `-keyint_min 60` | 間隔の下限も 60 フレームにする |
| `-sc_threshold 0` | 場面の切り替わりで、キーフレームを追加しないようにする |

フレームレートが毎秒 30 フレームなら 60、毎秒 24 フレームなら 48 と、セグメントの長さに合わせて値を変える。

## fMP4 のセグメントにする

セグメントの形式は既定では MPEG-TS（`.ts`）である。`-hls_segment_type fmp4` を付けると、MP4 を分割した形式（fMP4）になる。H.265 や AV1 を HLS で配信するときは、こちらを使う。

```console
$ mkdir fmp4
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 23 -g 60 -keyint_min 60 -sc_threshold 0 -c:a aac -b:a 128k -hls_time 2 -hls_playlist_type vod -hls_segment_type fmp4 -hls_segment_filename "fmp4/seg%03d.m4s" fmp4/index.m3u8
$ ls fmp4
index.m3u8
init.mp4
seg000.m4s
seg001.m4s
seg002.m4s
seg003.m4s
seg004.m4s
```

セグメントのほかに、`init.mp4` ができる。全セグメントに共通の情報をまとめたファイルで、プレイリストから参照される。

## 確かめる

プレイリストは `ffprobe` や `ffmpeg` の入力としてそのまま読める。全体の長さが元と同じになっているかを確かめておく。

```console
$ ffprobe -v error -show_entries format=format_name,duration -of default=nw=1 hls/index.m3u8
format_name=hls
duration=10.000000
```

HLS から一本の MP4 に戻すのも、プレイリストを入力にするだけである。

```console
$ ffmpeg -v error -i hls/index.m3u8 -c copy restored.mp4
$ ffprobe -v error -show_entries format=duration -of default=nw=1 restored.mp4
duration=10.026667
```

## 再生する

Safari は `<video>` 要素の `src` にプレイリストの URL を書くだけで再生できる。ほかのブラウザーでは JavaScript のプレーヤーライブラリを使って再生する。置くだけで配信できるとはいえ、サーバーが `.m3u8` と `.ts` を正しい種類のデータとして返すように設定されているかは、確かめておく。

回線の太さに合わせて画質を切り替える配信では、解像度とビットレートを変えた複数の HLS を用意し、それらをまとめるプレイリストをもう一つ作る。`ffmpeg` の `-var_stream_map` と `-master_pl_name` で一度に作れるが、本書では扱わない。
