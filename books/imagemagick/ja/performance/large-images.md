# 大きな画像を速く処理する

数千万画素の写真を、何百枚も縮小する。1 枚あたりの時間が少し違うだけで、全体の時間は大きく変わる。この節では大きな画像を速く処理するための工夫を、実際に測って比べる。時間はシェルの `time` で測れる。数値はこの本の実行環境で 1 回ずつ測ったもので、マシンによって変わる。秒数は目安にとどめ、比率で比べる。

比べるために、9600×6000 の PNG と JPEG を作る。

```console
$ magick scene.png -resize 3000% huge.png
$ magick huge.png -quality 92 huge.jpg
$ magick identify -format '%f: %wx%h、%b\n' huge.png huge.jpg
huge.png: 9600x6000、1.60754MB
huge.jpg: 9600x6000、1.11243MB
```

## 画素を読まない: `-ping`

大きさだけが知りたいときは、画素を読み込む必要がない。`-ping` を付けると、`identify` は、ファイルの先頭（ヘッダー）だけを読む。

```console
$ magick identify -ping -format '%wx%h\n' huge.png
9600x6000
```

`-format` を付けた `identify` は、`-ping` がないと、画素まで読み込む。この環境では、`-format '%wx%h'` が約 0.8 秒、`-ping` を添えると約 0.01 秒だった。`-format` を付けない `identify` はもともとヘッダーだけを読むので、約 0.01 秒である。

**`-ping` を付けると、画素から計算する項目は、正しい値にならない。** 色の数を表す `%k` は `-ping` では 0 と出る。

```console
$ magick identify -ping -format '%k 色\n' huge.png
0 色
$ magick identify -format '%k 色\n' huge.png
31590 色
```

画素が要る項目では、`-ping` を外す。`-verbose` は、画素の統計も計算するので、この画像で 14 秒ほどかかった。

## JPEG は、小さく縮めるなら読み込みから小さくする

JPEG はデコードのときに、画像を 8 分の 1 ずつの縮尺で小さくして取り出せる。`-define jpeg:size=` に、縮めたあとの大きさのめやすを渡すと、ImageMagick は、その大きさ以上になる、いちばん小さい縮尺で読む。

```console
$ magick huge.jpg -thumbnail 200x thumb1.jpg
$ magick -define jpeg:size=400x400 huge.jpg -thumbnail 200x thumb2.jpg
$ magick identify -format '%f: %wx%h、%b\n' thumb1.jpg thumb2.jpg
thumb1.jpg: 200x125、6249B
thumb2.jpg: 200x125、6171B
$ magick compare -metric RMSE thumb1.jpg thumb2.jpg null:
331.115 (0.00505249)
$ magick -define jpeg:size=400x400 huge.jpg -format '読み込まれた大きさ: %wx%h\n' info:
読み込まれた大きさ: 1200x750
```

どちらも 200×125 の画像ができ、差は画素の値の 0.5% ほどである。かかった時間は、前者が約 0.6 秒、後者が約 0.08 秒で、8 倍ほどの差があった。

**`-define jpeg:size=` は、入力のファイル名より前に書く。** 入力のあとに書くと、読み込みが終わったあとなので、効かない。この環境では、あとに書いた場合は、書かなかった場合と同じ時間がかかった。

注意点が 2 つある。1 つ目は、読み込まれた画像が縮んだ大きさになることで、`-crop` の位置などは縮んだ画像で数える。2 つ目は、縮尺が 8 分の 1 ずつなので、読み込まれる大きさが渡した大きさに近いとは限らないことである。上の `400x400` では、幅 9600 の画像が幅 1200 で読み込まれた。

## 読むときの切り抜きは、速くならない

画像の一部だけがほしいときに、ファイル名に `[300x300+0+0]` と書くと、読む範囲を決められる。ただし、読み込みが速くなるとは限らない。

```console
$ magick 'huge.jpg[300x300+0+0]' piece1.png
$ magick huge.jpg -crop 300x300+0+0 +repage piece2.png
$ magick 'huge.png[300x300+0+0]' piece3.png
$ magick huge.png -crop 300x300+0+0 +repage piece4.png
```

JPEG と PNG のどちらでも、2 つの書き方の時間はほぼ同じだった（JPEG で約 0.5 秒、PNG で約 0.9 秒）。ファイルを全部読んでから切り抜くのと、変わらない。

## 縮小を先に、重い処理をあとに

ぼかすなどの、重い処理は、画素の数に比例して時間がかかる。先に縮小すれば、あとの処理の対象が減る。

```console
$ magick huge.png -resize 50% big.png
$ magick big.png -blur 0x8 -resize 25% a.png
$ magick big.png -resize 25% -blur 0x2 b.png
$ magick compare -metric RMSE a.png b.png null:
20.5082 (0.000312935)
```

`a.png` は、ぼかしてから縮め、`b.png` は、縮めてからぼかした。`-blur` のシグマは、画素の単位なので、縮小のあとは、縮小した割合（4 分の 1）に合わせて、8 を 2 にした。結果の差は画素の値の 0.03% ほどで、見分けられない。かかった時間は、前者が約 2.5 秒、後者が約 0.4 秒で、6 倍ほどの差があった。

縮める割合を決めて、それに合わせて処理の強さを決められる場合は、先に縮める。

## スレッドと並列

ImageMagick は 1 枚の画像を処理するときに、複数のスレッドを使う。この環境の CPU は 8 コアで、並列の数の上限（`Thread`）は、8 から 1 を引いた 7 である。`-blur 0x4` を 4800×3000 の画像に掛けて、スレッドの数を変えて測った。

| `-limit thread` | 時間 |
|---|---|
| 1 | 約 4.7 秒 |
| 2 | 約 3.2 秒 |
| 7（既定） | 約 2.4 秒 |

スレッドを 7 倍にしても、時間は 2 分の 1 ほどにしか縮まらない。画像の読み込みや書き出しのような、並列にできない部分があるためである。

画像が何枚もあるときは、1 枚ごとのスレッドを減らして、複数のコマンドを同時に動かす方法がある。4800×3000 の画像 8 枚に `-blur 0x4` を掛けるとき、順番に処理すると約 20 秒、`xargs -P 8` で 8 つ同時に動かし、それぞれに `-limit thread 1` を付けると約 15 秒だった。

```console
$ for i in 1 2 3 4 5 6 7 8; do cp big.png b$i.png; done
$ ls b?.png | xargs -P 8 -I{} magick -limit thread 1 {} -blur 0x4 out-{}
$ ls out-*
out-b1.png
out-b2.png
out-b3.png
out-b4.png
out-b5.png
out-b6.png
out-b7.png
out-b8.png
```

同時に動かす数は CPU のコアの数と、使うメモリの合計で決める。`-blur` は、元の画像とは別に結果の画像を作るので、4800×3000 の画像 1 枚の処理に、その 2 倍の約 350MB が要る。8 つ同時に動かせば、約 2.8GB になる（[「`-limit`: メモリとディスクの上限を決める」](limits.md)）。
