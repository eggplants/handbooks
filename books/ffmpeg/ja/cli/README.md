# コマンドラインの組み立て

`ffmpeg -i input.mp4 output.mkv -c copy` と書いても、ストリームコピーにはならない。`-c copy` を出力のファイル名より前に移すと、期待どおりに動く。`ffmpeg` のオプションは何を書くかだけでなく、どこに書くかで意味が決まる。

```console
$ ffmpeg -v warning -i input.mp4 output.mkv -c copy
Trailing option(s) found in the command: may be ignored.
```

警告は出るが、変換そのものは既定の設定で最後まで進む。エラーにはならないので、`-v error` を付けていると気づけない。

## オプションは直後のファイルにかかる

`ffmpeg` のコマンドラインは先頭から順に三つの部分に分かれる。

![グローバルオプションは先頭に書く。入力のオプションは -i の前に、出力のオプションは出力ファイル名の前に書く](../images/option-position.svg)

- グローバルオプション: `-y` や `-v` のように、コマンド全体にかかるもの。先頭に書く。
- 入力のオプション: `-i` の前に書く。直後の `-i` で指定した入力にだけかかる。
- 出力のオプション: 出力のファイル名の前に書く。直後の出力にだけかかる。

`-i` が付いていない引数はすべて出力のファイル名として扱われる。冒頭の `-c copy` はどの出力よりも後ろにあったので、かかる相手がなかった。

オプションはファイルを一つ書くたびに白紙に戻る。出力を二つ書くと、それがよく分かる。

```console
$ ffmpeg -v error -i input.mp4 -t 3 a.mp4 -c copy b.mkv
$ ffprobe -v error -show_entries format=duration -of csv=p=0 a.mp4
3.000000
$ ffprobe -v error -show_entries format=duration -of csv=p=0 b.mkv
10.026000
```

`-t 3` は `a.mp4` にだけかかり、`-c copy` は `b.mkv` にだけかかった。`a.mp4` は再エンコードされた 3 秒の動画になり、`b.mkv` は 10 秒すべてをコピーしたものになる。一回の実行で入力を読むのは一度だけなので、同じ入力から複数の出力を作るときは、コマンドを分けるより速い。

## 同じオプションでも、位置で意味が変わる

入力にも出力にも書けるオプションがある。`-t` や `-ss` のような時間の指定と、`-c`、`-r`、`-f` などである。書く位置によって、かかる相手が変わる。

| 書き方 | 意味 |
|---|---|
| `-f lavfi -i testsrc2` | 入力の形式を指定する |
| `-f matroska output.dat` | 出力の形式を指定する |
| `-c:v h264 -i input.mp4` | 入力を読むデコーダーを指定する |
| `-c:v libx264 output.mp4` | 出力を書くエンコーダーを指定する |
| `-t 3 -i input.mp4` | 入力から読む長さを 3 秒に制限する |
| `-t 3 output.mp4` | 出力が 3 秒になったら書くのをやめる |

`-ss` は位置によって速さと正確さが変わる。これは[「`-ss` / `-t` / `-to`: 範囲を切り出す」](../time/trim.md)で説明する。

## 複数の入力

`-i` は何回でも書ける。入力は書いた順に 0、1、2 と番号が付き、ストリームは「入力の番号:ストリームの番号」で指す。`0:1` は最初の入力の 2 番めのストリームである。

この章の残りのページでは、ストリームが四本入った `movie.mkv` を例に使う。`input.mp4` の映像と音声に、880 Hz の音声と字幕を足して作る。字幕は次の `subs.srt` である。

```console
$ cat subs.srt
1
00:00:01,000 --> 00:00:04,000
こんにちは。

2
00:00:05,000 --> 00:00:09,000
これは字幕の例です。
```

```console
$ ffmpeg -v error -i input.mp4 -f lavfi -i sine=frequency=880:sample_rate=48000 -i subs.srt -map 0:v -map 0:a -map 1:a -map 2 -c:v copy -c:a aac -ac 2 -t 10 -metadata:s:a:0 language=jpn -metadata:s:a:1 language=eng -metadata:s:s:0 language=jpn movie.mkv
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 movie.mkv
0,h264,video
1,aac,audio,jpn
2,aac,audio,eng
3,ass,subtitle,jpn
```

入力が三つあり、`-map` が四回、`:v` や `:s:a:0` の付いたオプションが並んでいる。長いが、すべて出力のオプションで、`movie.mkv` にかかっている。`:v` や `:a:0` の読み方は[「ストリーム指定子: `-c:v` の `:v` を読む」](specifiers.md)で、`-map` は[「`-map`: 出力に入れるストリームを選ぶ」](map.md)で説明する。

できた `movie.mkv` には、映像、日本語の音声、英語の音声、字幕が入っている。字幕のコーデックが `ass` になっているのは、Matroska の字幕の既定のエンコーダーが ASS だからである。
