# `-pix_fmt` / `-movflags +faststart`: どこでも再生できる MP4 にする

`ffmpeg` で作った MP4 が自分のパソコンでは再生できるのに、スマートフォンでは真っ黒になる。ブラウザーに載せると、全部を読み込むまで再生が始まらない。コーデックは H.264 で合っている。こうした問題はコーデックの名前より一段細かい設定で起きる。

## `-pix_fmt yuv420p`: 色の持ち方をそろえる

ピクセルフォーマットは一つのピクセルの色をどう記録するかを表す。動画でいちばん広く使われているのは `yuv420p` で、明るさはピクセルごとに、色は 2×2 ピクセルごとに記録する。ハードウェアのデコーダーの多くは、H.264 についてはこの形式しか扱えない。

`ffmpeg` は、入力のピクセルフォーマットをなるべく保とうとする。画面の録画や PNG の連番のように、色をピクセルごとに持つ入力をそのまま libx264 に渡すと、`yuv444p` の H.264 ができる。

```console
$ ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=30 -t 2 -pix_fmt yuv444p -c:v libx264 y444.mp4
$ ffprobe -v error -show_entries stream=profile,pix_fmt -of default=nw=1 y444.mp4
profile=High 4:4:4 Predictive
pix_fmt=yuv444p
```

プロファイルが `High 4:4:4 Predictive` になっている。ソフトウェアで再生するプレーヤーなら開けるが、スマートフォンやテレビでは再生できないことが多い。出力に `-pix_fmt yuv420p` を指定すると、変換してからエンコードする。

```console
$ ffmpeg -v error -i y444.mp4 -pix_fmt yuv420p y420.mp4
$ ffprobe -v error -show_entries stream=profile,pix_fmt -of default=nw=1 y420.mp4
profile=High
pix_fmt=yuv420p
```

入力がカメラやスマートフォンで撮った動画なら、最初から `yuv420p` であることが多く、指定は要らない。入力が画像や画面の録画のとき、または入力が何か分からないスクリプトでは、付けておくと安全である。

## `-movflags +faststart`: 読み込みながら再生できるようにする

MP4 は映像と音声のデータ本体（`mdat`）と、そのどこに何があるかを記した索引（`moov`）からなる。`ffmpeg` は、データを書き終えてから索引を作るので、索引はファイルの終わりに置かれる。

```console
$ ffprobe -v trace input.mp4 2>&1 | grep -o "type:'[a-z]*' parent:'root'"
type:'ftyp' parent:'root'
type:'free' parent:'root'
type:'mdat' parent:'root'
type:'moov' parent:'root'
```

`mdat` のあとに `moov` がある。ブラウザーが先頭から順に読み込むと、索引が届くのは最後になり、それまで再生を始められない。`-movflags +faststart` を付けると、`ffmpeg` は書き終えたあとに索引を先頭へ移す。

```console
$ ffmpeg -v error -i input.mp4 -c copy -movflags +faststart web.mp4
$ ffprobe -v trace web.mp4 2>&1 | grep -o "type:'[a-z]*' parent:'root'"
type:'ftyp' parent:'root'
type:'moov' parent:'root'
type:'free' parent:'root'
type:'mdat' parent:'root'
```

`moov` が `mdat` の前に来た。中身は変わらないので、既にある MP4 に対しては `-c copy` でかけ直せば済む。ウェブに載せる MP4 にはいつも付けておいてよい。索引を移すためにファイルを書き直すので、大きなファイルでは終わり際に少し時間がかかる。

## `-profile:v` / `-level`: 古い機器に合わせる

H.264 には使ってよい機能の範囲を定めたプロファイルと、解像度やビットレートの上限を定めたレベルがある。古い機器は、対応するプロファイルとレベルが限られる。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -profile:v main -level 4.0 -an main.mp4
$ ffprobe -v error -show_entries stream=profile,level -of default=nw=1 main.mp4
profile=Main
level=40
```

libx264 の既定は入力に合わせて自動で選ばれる。`yuv420p` の 8 ビットなら `High` になり、ここ十数年の機器ならほぼ再生できる。特定の古い機器で再生できないと分かったときに、`main` や `baseline` へ下げる。

## `-tag:v hvc1`: H.265 を Apple の機器で再生する

H.265 を MP4 に入れるとき、`ffmpeg` はコーデックの識別子を `hev1` と書く。Apple の機器やソフトウェアは `hvc1` と書かれたものしか再生しないことがある。`-tag:v hvc1` で識別子を変えられる。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx265 -t 2 -an default.mp4
$ ffmpeg -v error -i input.mp4 -c:v libx265 -t 2 -tag:v hvc1 -an apple.mp4
$ ffprobe -v error -show_entries stream=codec_tag_string -of default=nw=1 default.mp4
codec_tag_string=hev1
$ ffprobe -v error -show_entries stream=codec_tag_string -of default=nw=1 apple.mp4
codec_tag_string=hvc1
```

これらをまとめた、ウェブ向けの一行は[「ウェブ向けの MP4 を作る」](../recipes/web-mp4.md)にある。
