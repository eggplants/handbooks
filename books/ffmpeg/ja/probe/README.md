# `ffprobe` で詳しく調べる

フォルダーに動画が百本あり、その中から 4K のものだけを選び出したい。変換した結果が指定どおりの解像度になっているかを、スクリプトで確かめたい。[「`ffprobe`: ファイルの中身を調べる」](../basics/probe.md)で見た表示は人が読むためのもので、こうした用途には向かない。行の形がストリームの種類によって違い、項目の順番も一定ではないからである。

`ffprobe` には、もう一つの使い方がある。知りたい項目を名前で指定し、プログラムが読みやすい形式で出力させる方法である。本書のここまでの実行例でも、結果を確かめるためにこの使い方を繰り返し使ってきた。

![ファイル全体の情報、ストリームごとの情報、圧縮されたパケット、展開したフレームの四つを、それぞれのオプションで表示する](../images/ffprobe-sections.svg)

`ffprobe` が見せる情報は四つの階層に分かれている。

- `-show_format`: ファイル全体。コンテナの形式、長さ、大きさ、タグ
- `-show_streams`: ストリームごと。コーデック、解像度、フレームレート、サンプリング周波数
- `-show_packets`: パケットごと。圧縮されたままの単位の、時刻と大きさ
- `-show_frames`: フレームごと。展開した一枚ずつの、種類と時刻

上の二つは、ファイルの見出しを読むだけなので一瞬で終わる。下の二つは、ファイルを最後まで読むので、長い動画では時間がかかる。

```console
$ ffprobe -v error -show_format input.mp4
[FORMAT]
filename=input.mp4
nb_streams=2
nb_programs=0
nb_stream_groups=0
format_name=mov,mp4,m4a,3gp,3g2,mj2
format_long_name=QuickTime / MOV
start_time=0.000000
duration=10.000000
size=4069123
bit_rate=3255298
probe_score=100
TAG:major_brand=isom
TAG:minor_version=512
TAG:compatible_brands=isomiso2avc1mp41
TAG:encoder=Lavf63.16.100
[/FORMAT]
```

`[FORMAT]` と `[/FORMAT]` に挟まれた部分が一つのまとまりである。`-show_streams` なら、ストリームの数だけ `[STREAM]` のまとまりが並ぶ。項目は数十あるので、普段は次のページの方法で、必要なものだけを選んで表示する。
