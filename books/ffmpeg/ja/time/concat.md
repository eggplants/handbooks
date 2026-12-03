# `concat`: 複数のファイルをつなぐ

カメラが録画を一定の大きさごとに分割した。あるいは、別々に撮った前半と後半を一本にしたい。`ffmpeg` には「concat」と名の付く機能が複数あり、つなぐファイルの形式がそろっているかどうかで使い分ける。

- 形式がそろっている: concat demuxer。再エンコードせずにつなげる
- 形式が違う: `concat` フィルター。再エンコードしてつなぐ

例として、5 秒の動画を二本用意する。解像度、フレームレート、コーデックは同じにしてある。

```console
$ ffmpeg -v error -f lavfi -i testsrc2=size=1280x720:rate=30 -f lavfi -i sine=frequency=440:sample_rate=48000 -t 5 -ac 2 part1.mp4
$ ffmpeg -v error -f lavfi -i smptebars=size=1280x720:rate=30 -f lavfi -i sine=frequency=880:sample_rate=48000 -t 5 -ac 2 part2.mp4
```

## concat demuxer: 再エンコードせずにつなぐ

つなぐファイルを、つなぐ順に一行ずつ書いたリストを作る。

```console
$ printf "file 'part1.mp4'\nfile 'part2.mp4'\n" > list.txt
$ cat list.txt
file 'part1.mp4'
file 'part2.mp4'
```

このリストを `-f concat` で入力として読ませる。`ffmpeg` からは、リストに書いたファイルが一本の長い入力に見える。

```console
$ ffmpeg -v error -f concat -i list.txt -c copy joined.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 joined.mp4
10.021354
```

`-c copy` なので、圧縮し直さずに一瞬で終わる。リストのファイル名はリストを置いたディレクトリからの相対パスとして解釈される。

### `-safe 0`: 絶対パスを書く

リストに絶対パスを書くと、既定では拒否される。

```console
$ printf "file '/home/alice/videos/part1.mp4'\nfile '/home/alice/videos/part2.mp4'\n" > abs.txt
$ ffmpeg -v error -f concat -i abs.txt -c copy joined2.mp4
[in#0 @ 0x6269b3876c40] Unsafe file name '/home/alice/videos/part1.mp4'
[in#0 @ 0x6269b3876940] Error opening input: Operation not permitted
Error opening input file abs.txt.
Error opening input files: Operation not permitted
```

concat demuxer は、リストが他人から渡されたものでも安全に扱えるよう、絶対パスや `..` を含むパスを受け付けない。自分で作ったリストなら、`-safe 0` でこの検査を外す。`-safe` は入力のオプションなので、`-i` の前に書く。

```console
$ ffmpeg -v error -f concat -safe 0 -i abs.txt -c copy joined2.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 joined2.mp4
10.021354
```

### 形式がそろっていないとき

concat demuxer は、すべてのファイルが同じコーデック、同じ解像度、同じサンプリング周波数であることを前提にしている。そろっていないファイルをつないでも、止まらずに最後まで進む。

```console
$ ffmpeg -v error -f lavfi -i smptebars=size=640x360:rate=25 -f lavfi -i sine=frequency=880:sample_rate=44100 -t 5 small.mp4
$ printf "file 'part1.mp4'\nfile 'small.mp4'\n" > mixed.txt
$ ffmpeg -v error -f concat -i mixed.txt -c copy broken.mp4
$ ffprobe -v error -show_entries format=duration:stream=codec_type,width,height -of csv=p=0 broken.mp4
video,1280,720
audio
9.208833
```

**エラーは出ないが、できたファイルは壊れている。** 5 秒と 5 秒をつないだのに長さは 10 秒にならない。解像度は一本めの 1280×720 と記録されているが、後半には 640×360 のパケットがそのまま書き写されている。`-v error` を `-v warning` に変えると、時刻が逆戻りしているという警告が大量に出ていることが分かる。concat demuxer でつないだあとは、長さが合計と合っているかを確かめる。

## `concat` フィルター: 形式が違うファイルをつなぐ

形式が違うファイルは、デコードしてからつなぎ、エンコードし直す。これには `concat` フィルターを使う。

```console
$ ffmpeg -v error -i part1.mp4 -i small.mp4 -filter_complex "[1:v]scale=1280:720,fps=30[v1];[0:v][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" joined3.mp4
$ ffprobe -v error -show_entries format=duration:stream=codec_type,width,height -of csv=p=0 joined3.mp4
video,1280,720
audio
10.000000
```

`-filter_complex` の中身は `;` で区切った二つの部分からなる。

1. `[1:v]scale=1280:720,fps=30[v1]`: 二本めの映像を、一本めと同じ解像度とフレームレートに直して、`v1` という名前を付ける。
2. `[0:v][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]`: 一本めの映像と音声、二本めの映像と音声を順に渡してつなぎ、結果に `v` と `a` という名前を付ける。

`concat` のオプションは、`n` がつなぐ本数、`v` と `a` が一本あたりの映像と音声のストリーム数である。入力は「一本めの映像、一本めの音声、二本めの映像、二本めの音声」の順に並べる。最後の `-map "[v]" -map "[a]"` で、名前を付けた結果を出力に入れている。この書き方は[「`-filter_complex`: 複数の入力と出力をつなぐ」](../filters/complex.md)で詳しく説明する。

`concat` フィルターも、映像の解像度はそろっていなければならない。先に `scale` でそろえなかった場合は、エラーで止まる。音声のサンプリング周波数の違いは、`ffmpeg` が自動で変換する。
