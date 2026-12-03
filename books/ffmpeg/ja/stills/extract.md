# `-frames:v` / `-update`: 静止画を取り出す

動画の 3 秒めの一コマを、画像として保存したい。`-ss` で位置を決め、`-frames:v 1` で書き出すフレームを一枚に限り、出力を画像のファイル名にする。

```console
$ ffmpeg -v error -ss 3 -i input.mp4 -frames:v 1 -update 1 frame.png
$ ffprobe -v error -show_entries stream=codec_name,width,height -of default=nw=1 frame.png
codec_name=png
width=1280
height=720
```

`-update 1` は、連番ではなく一つのファイルに書くという指定である。付けなくても一枚は書き出されるが、ファイル名に `%03d` のような番号の部分がないという警告が出る。

`-ss` は `-i` の前に書く。後ろに書くと、先頭から 3 秒めまでをデコードしてから書き出すので、長い動画の終わり近くでは時間がかかる。

## 形式と品質

出力の拡張子で形式が決まる。PNG は劣化しないが大きく、JPEG は小さいが劣化する。JPEG の品質は `-q:v` で指定する。2 から 31 の値で、小さいほど高品質である。

```console
$ ffmpeg -v error -ss 3 -i input.mp4 -frames:v 1 -update 1 -q:v 2 high.jpg
$ ffmpeg -v error -ss 3 -i input.mp4 -frames:v 1 -update 1 -q:v 15 low.jpg
$ ls -sh frame.png high.jpg low.jpg
160K frame.png
 68K high.jpg
 24K low.jpg
```

WebP にしたいときは、拡張子を `.webp` にする。

## 一定の間隔で取り出す

出力のファイル名に番号の部分を入れると、フレームごとに一枚ずつ書き出される。そのままでは毎秒 30 枚になるので、`fps` フィルターで間引く。`fps=1` は 1 秒に 1 枚である。

```console
$ mkdir frames
$ ffmpeg -v error -i input.mp4 -vf fps=1 frames/%03d.png
$ ls frames
001.png
002.png
003.png
004.png
005.png
006.png
007.png
008.png
009.png
010.png
```

10 秒の動画から 10 枚が取り出された。番号は 1 から始まる。10 秒に 1 枚なら `fps=1/10`、1 分に 1 枚なら `fps=1/60` と書く。

小さな JPEG にしたいときは、`scale` をつないで、`-q:v` で品質を決める。

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=1,scale=320:-2" -q:v 3 frames/thumb%02d.jpg
$ ls frames | grep -c thumb
10
```

**出力先のディレクトリは先に作っておく。** `ffmpeg` はディレクトリを作らない。存在しないディレクトリを指定すると、エラーで止まる。

## キーフレームだけを取り出す

場面の切り替わりを代表する画像が欲しいときは、キーフレームだけを取り出す方法がある。入力のオプション `-skip_frame nokey` はキーフレーム以外のデコードを省く。

```console
$ ffmpeg -v error -skip_frame nokey -i input.mp4 -fps_mode passthrough key%02d.png
$ ls key*.png
key01.png
key02.png
```

`input.mp4` のキーフレームは二つだったので、二枚が書き出された。`-fps_mode passthrough` を付けないと、`ffmpeg` はフレームレートを一定に保とうとして、あいだを同じ画像で埋めてしまう。

差分のフレームをデコードしないので、すべてのフレームを調べる方法よりずっと速い。長い動画の内容を、手早くつかむのに向いている。
