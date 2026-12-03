# `-framerate` / `-pattern_type`: 連番の画像から動画を作る

定点カメラの写真が数百枚ある。レンダリングした画像が番号の付いたファイルで並んでいる。これらを一本の動画にするには、連番のファイル名を入力として渡す。

例として、[「`-frames:v` / `-update`: 静止画を取り出す」](extract.md)で取り出した 10 枚の PNG を使う。

```console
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

入力のファイル名は番号の部分を `%03d` と書く。`-framerate` は入力のオプションで、1 秒あたりに何枚の画像を見せるかを決める。

```console
$ ffmpeg -v error -framerate 2 -i frames/%03d.png -c:v libx264 -pix_fmt yuv420p slideshow.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 slideshow.mp4
r_frame_rate=2/1
nb_frames=10
duration=5.000000
```

10 枚を毎秒 2 枚で見せるので、5 秒の動画になった。`-pix_fmt yuv420p` を付けているのは、PNG の色の持ち方のままエンコードすると、再生できない機器があるためである。理由は[「`-pix_fmt` / `-movflags +faststart`: どこでも再生できる MP4 にする」](../video/compat.md)で説明した。

## `-framerate` を忘れると

**`-framerate` を書かないと、毎秒 25 枚として読まれる。**

```console
$ ffmpeg -v error -i frames/%03d.png -c:v libx264 -pix_fmt yuv420p default.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate:format=duration -of default=nw=1 default.mp4
r_frame_rate=25/1
duration=0.400000
```

10 枚が 0.4 秒で流れ去る動画になった。スライドショーのつもりで作ったのに一瞬で終わるときは、これが原因である。

## 出力のフレームレートを別に決める

毎秒 2 フレームの動画はプレーヤーによってはうまく再生できない。画像を見せる速さはそのままに、動画としてのフレームレートを上げるには、出力の側に `-r` を書く。

```console
$ ffmpeg -v error -framerate 2 -i frames/%03d.png -c:v libx264 -r 30 -pix_fmt yuv420p smooth.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 smooth.mp4
r_frame_rate=30/1
nb_frames=150
duration=5.000000
```

長さは 5 秒のままで、フレームは 150 枚になった。一枚の画像が 15 フレームぶん複製されている。入力の `-framerate` が見せる速さを、出力の `-r` が動画のフレームレートを決める、と分けて考える。

## 番号が 1 から始まらないとき

`ffmpeg` は、番号が 0 から 4 のどれかで始まる連番を自動で見つける。それより大きい番号から始まるときは、`-start_number` で最初の番号を指定する。

```console
$ ffmpeg -v error -framerate 2 -start_number 5 -i frames/%03d.png -c:v libx264 -pix_fmt yuv420p from5.mp4
$ ffprobe -v error -show_entries stream=nb_frames -of default=nw=1 from5.mp4
nb_frames=6
```

5 番から 10 番までの 6 枚が読まれた。番号が途中で飛んでいると、`ffmpeg` はそこで読むのをやめる。

## `-pattern_type glob`: 連番でないファイル名

ファイル名に規則的な番号が付いていないときは、ワイルドカードで指定できる。`-pattern_type glob` を付けて、パターンを引用符で囲む。

```console
$ ffmpeg -v error -framerate 2 -pattern_type glob -i "frames/*.png" -c:v libx264 -pix_fmt yuv420p globbed.mp4
$ ffprobe -v error -show_entries format=duration -of default=nw=1 globbed.mp4
duration=5.000000
```

ファイルは名前の順に読まれる。引用符で囲まないと、シェルが先にパターンを展開して、二枚め以降のファイル名が出力として扱われてしまう。この機能は Windows では使えない。

画像の大きさがそろっていないと、エンコーダーが途中で止まるか、二枚め以降が一枚めの大きさに合わせて拡大、縮小される。先に `scale` と `pad` で大きさをそろえておく。

## 一枚の画像と音声から動画を作る

音声だけの録音を、動画しか受け付けないサービスに上げたい。一枚の画像を、音声の長さだけ表示し続ける動画を作る。

```console
$ ffmpeg -v error -i input.mp4 -vn audio.wav
$ ffmpeg -v error -loop 1 -framerate 1 -i frames/003.png -i audio.wav -c:v libx264 -tune stillimage -pix_fmt yuv420p -c:a aac -shortest still.mp4
$ ffprobe -v error -show_entries format=duration -of default=nw=1 still.mp4
duration=10.000000
$ ls -sh still.mp4
220K still.mp4
```

`-loop 1` は、画像を終わりなく繰り返して読む入力のオプションである。`-framerate 1` で毎秒 1 枚にして、エンコードするフレームを減らしている。`-shortest` は、短いほうの入力である音声が終わったところで、出力を打ち切る。`-tune stillimage` は、動きのない映像に向けた libx264 の調整である。
