# `overlay`: 映像を重ねる

動画の隅に、ロゴや透かしを入れたい。画面の録画の隅に、カメラの映像を小さく重ねたい。`overlay` は、一本の映像の上にもう一本の映像や画像を重ねるフィルターである。入力が二本あるので、`-filter_complex` で書く。

例に使うロゴを作っておく。青い長方形に白い文字を置いた、200×80 の PNG である。

```console
$ ffmpeg -v error -f lavfi -i "color=c=0x3f7bdc:size=200x80,drawtext=text=acme:fontcolor=white:fontsize=48:x=(w-tw)/2:y=(h-th)/2" -frames:v 1 logo.png
```

これを `input.mp4` の右上に重ねる。

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "[0:v][1:v]overlay=W-w-20:20" -c:a copy logo.mp4
```

![右上にロゴが重なった映像](../images/overlay-result.png)

`[0:v][1:v]overlay` は、先に書いた `[0:v]` を下に、後に書いた `[1:v]` を上にして重ねる。`overlay` のオプションは上の映像を置く位置の x と y である。

## 位置を式で書く

位置には次の変数を使った式を書ける。

| 変数 | 意味 |
|---|---|
| `W`、`H` | 下の映像の幅と高さ |
| `w`、`h` | 上の映像の幅と高さ |
| `t` | 時刻（秒） |

`W-w-20:20` は、右端から 20 ピクセル、上端から 20 ピクセルの位置になる。四隅と中央は、次のように書ける。

| 位置 | 式 |
|---|---|
| 左上 | `20:20` |
| 右上 | `W-w-20:20` |
| 左下 | `20:H-h-20` |
| 右下 | `W-w-20:H-h-20` |
| 中央 | `(W-w)/2:(H-h)/2` |

## 重ねる前に大きさを変える

ロゴが大きすぎるときは、重ねる前に `scale` で縮める。縮めた結果にラベルを付けて、`overlay` に渡す。

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "[1:v]scale=100:-1[small];[0:v][small]overlay=20:H-h-20" -c:a copy logo-small.mp4
```

同じ書き方で、動画の上に別の動画を小さく重ねられる。次の例は `movie.mkv` の映像を幅 320 に縮めて、右下に重ねる。

```console
$ ffmpeg -v error -i input.mp4 -i movie.mkv -filter_complex "[1:v]scale=320:-2[pip];[0:v][pip]overlay=W-w-20:H-h-20" -map 0:a -c:a copy pip.mp4
```

音声はどちらの入力のものを使うかを `-map` で決める。ここでは `-map 0:a` で `input.mp4` の音声を選んだ。フィルターの出力にはラベルを付けていないので、映像は自動的に出力に入る。

## 透明な部分

PNG の透明な部分は、そのまま下の映像が透けて見える。ロゴ全体を半透明にしたいときは、重ねる前に透明度を変える。`colorchannelmixer=aa=0.5` は、不透明度を半分にする。`format=rgba` は、透明度を持てる形式に変換するために挟んでいる。

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "[1:v]format=rgba,colorchannelmixer=aa=0.5[logo];[0:v][logo]overlay=W-w-20:20" -c:a copy logo-alpha.mp4
```

## 時間を区切って重ねる

`enable` に式を渡すと、式が真のあいだだけ重ねる。次の例は 2 秒から 5 秒のあいだだけロゴを表示する。

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "[0:v][1:v]overlay=W-w-20:20:enable='between(t,2,5)'" -c:a copy logo-timed.mp4
```

## 出力の長さ

`overlay` の出力は既定では下の映像と上の映像の長いほうに合わせて続く。静止画は一枚で終わるので、動画に画像を重ねるぶんには動画の長さで終わる。動画どうしを重ねて、短いほうで打ち切りたいときは、`overlay=shortest=1` を指定する。

逆に、静止画を下にして、その上に動画を重ねるときは、静止画を繰り返し読ませる必要がある。入力のオプション `-loop 1` を画像の前に書く。このとき画像は終わりなく続くので、`shortest=1` か `-t` で長さを決める。

```console
$ ffmpeg -v error -f lavfi -i "color=c=white:size=1280x720" -frames:v 1 bg.png
$ ffmpeg -v error -loop 1 -i bg.png -i input.mp4 -filter_complex "[1:v]scale=960:-2[v];[0:v][v]overlay=(W-w)/2:(H-h)/2:shortest=1" -map 1:a -c:a copy framed.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 framed.mp4
10.000000
```
