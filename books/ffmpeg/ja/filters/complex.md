# `-filter_complex`: 複数の入力と出力をつなぐ

二本の動画を左右に並べる。一本の動画から、大きさの違う二つのファイルを同時に作る。`-vf` は入力も出力も一本のときにしか使えないので、こうした処理は書けない。`-filter_complex` は、フィルターの入力と出力にラベルを付けて、自由につなげる。

## ラベルでつなぐ

`-filter_complex` の中ではフィルターの前に入力のラベルを、後ろに出力のラベルを、`[名前]` の形で書く。

```text
[0:v]scale=640:-2[small]
```

これは「入力 0 の映像を受け取り、縮小して、結果に `small` という名前を付ける」と読む。入力のラベルの `[0:v]` は `-map` と同じ「入力の番号:ストリーム指定子」の書き方である。出力のラベルは自分で好きな名前を付ける。

名前を付けた結果は `-map` で出力のファイルに入れる。

```console
$ ffmpeg -v error -i input.mp4 -filter_complex "[0:v]scale=640:-2[small]" -map "[small]" -map 0:a -c:a copy small.mp4
$ ffprobe -v error -show_entries stream=codec_type,width -of csv=p=0 small.mp4
video,640
audio
```

`-map "[small]"` がフィルターの結果を、`-map 0:a` が入力の音声を選んでいる。フィルターを通していない音声は、`-c:a copy` でコピーできる。

**名前を付けた出力は必ずどこかで使わなければならない。** `-map` を書き忘れると、エラーで止まる。

```console
$ ffmpeg -v error -i input.mp4 -filter_complex "[0:v]scale=640:-2[small]" forgot.mp4
[fc#0 @ 0x5b49639e6980] Filter 'scale:default' has output 0 (small) unconnected
Error binding filtergraph inputs/outputs: Invalid argument
```

出力のラベルを書かなければ、結果は自動的に最初の出力ファイルに入る。入力が一本、出力が一本なら、ラベルを省いて `-vf` と同じように書ける。

## `;` で複数の流れを並べる

`,` でつないだ一続きの流れを、チェーンと呼ぶ。`-filter_complex` には、`;` で区切って複数のチェーンを書ける。あるチェーンの出力のラベルを、別のチェーンの入力のラベルに書くと、二つがつながる。

次の例は `split` で映像を二本に分け、それぞれを違う大きさに縮めて、二つのファイルに書き出す。

```console
$ ffmpeg -v error -i input.mp4 -filter_complex "[0:v]split[a][b];[a]scale=640:-2[small];[b]scale=320:-2[tiny]" -map "[small]" -map 0:a small2.mp4 -map "[tiny]" -map 0:a tiny.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 small2.mp4
640,360
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 tiny.mp4
320,180
```

三つのチェーンは、次のようにつながっている。

1. `[0:v]split[a][b]`: 入力の映像を複製して、`a` と `b` にする。
2. `[a]scale=640:-2[small]`: `a` を幅 640 に縮めて、`small` にする。
3. `[b]scale=320:-2[tiny]`: `b` を幅 320 に縮めて、`tiny` にする。

一つのラベルを入力として使えるのは一度だけである。同じ映像を二か所で使いたいときは、この例のように `split` で分ける。音声を分けるフィルターは `asplit` である。

`-map` は出力のオプションなので、どの出力ファイルの前に書いたかで、入る先が決まる。`-map "[small]" -map 0:a` は `small2.mp4` に、`-map "[tiny]" -map 0:a` は `tiny.mp4` にかかっている。入力のデコードは一回で済むので、同じコマンドを二回実行するより速い。

## 複数の入力をまとめる

入力を複数受け取るフィルターは、入力のラベルを並べて書く。音声を混ぜる `amix` を例にする。`movie.mkv` の二本の音声を、一本に混ぜる。

```console
$ ffmpeg -v error -i movie.mkv -filter_complex "[0:a:0][0:a:1]amix=inputs=2[mixed]" -map 0:v -map "[mixed]" -c:v copy mixed.mp4
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 mixed.mp4
h264,video
aac,audio
```

`[0:a:0][0:a:1]` が、入力 0 の 1 番めと 2 番めの音声である。`amix` はそれらを混ぜて、一本の音声にする。映像にはフィルターをかけていないので、`-map 0:v` で選んで `-c:v copy` でコピーした。

映像を重ねる `overlay` は[「`overlay`: 映像を重ねる」](overlay.md)で、映像を並べる `hstack` と `xstack` は[「`hstack` / `xstack`: 動画を並べる」](../recipes/stack.md)で扱う。つなぐ `concat` は[「`concat`: 複数のファイルをつなぐ」](../time/concat.md)で説明した。

## 長いフィルターグラフをファイルに書く

フィルターグラフが長くなると、コマンドラインでは読みにくい。オプションの名前の前に `/` を付けると、値をファイルから読ませられる。

```console
$ printf '[0:v]split[a][b];\n[a]scale=640:-2[small];\n[b]scale=320:-2[tiny]\n' > graph.txt
$ cat graph.txt
[0:v]split[a][b];
[a]scale=640:-2[small];
[b]scale=320:-2[tiny]
$ ffmpeg -v error -y -i input.mp4 -/filter_complex graph.txt -map "[small]" -map 0:a small2.mp4 -map "[tiny]" -map 0:a tiny.mp4
```

ファイルの中では改行を入れられるので、チェーンごとに行を分けて書ける。シェルの引用符を気にしなくてよくなるのも利点である。
