# `scale` / `crop` / `pad`: 大きさを変える

4K で撮った動画を、フル HD に縮めて渡したい。横長の動画を、縦長の画面いっぱいに表示させたい。大きさを変えるフィルターは三つあり、役割が違う。`scale` は拡大と縮小、`crop` は切り抜き、`pad` は余白の追加である。

## `scale`: 拡大、縮小する

`scale` には幅と高さを渡す。

```console
$ ffmpeg -v error -i input.mp4 -vf scale=640:360 -c:a copy small.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 small.mp4
640,360
```

幅と高さを両方書くと、元の縦横比を自分で計算することになる。片方を `-1` にすると、もう片方から縦横比を保つ値が計算される。ただし、`-1` は端数の出る大きさで失敗する。

```console
$ ffmpeg -v error -i input.mp4 -vf scale=853:-1 -c:a copy odd.mp4 2>&1 | head -2
[libx264 @ 0x5b6c2aca1d80] width not divisible by 2 (853x480)
[vost#0:0/libx264 @ 0x5b6c2acd3dc0] [enc:libx264 @ 0x5b6c2acc7180] Error while opening encoder - maybe incorrect parameters such as bit_rate, rate, width or height.
```

libx264 が `yuv420p` でエンコードするとき、幅と高さは偶数でなければならない。色を 2×2 ピクセルごとに記録するためである。`-2` と書くと、縦横比を保ったうえで偶数に丸められる。幅のほうを奇数にしてしまったら、そちらは自分で直す。

```console
$ ffmpeg -v error -i input.mp4 -vf scale=854:-2 -c:a copy even.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 even.mp4
854,480
```

片方を決めてもう片方を任せるなら、いつも `-2` を使えばよい。

値には式も書ける。`iw` と `ih` が入力の幅と高さである。

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=iw/2:ih/2" -c:a copy half.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 half.mp4
640,360
```

出力のオプションの `-s 640x360` はフィルターの最後に `scale` を足すのと同じ働きをする。ほかのフィルターと組み合わせるときは、順番を自分で決められる `scale` を使う。

## 縦横比を変えるとき

1280×720 の横長の動画を、720×720 の正方形にしたいとする。`scale=720:720` と書くと、ピクセルの数は 720×720 になるが、絵は横に押しつぶされる。`ffmpeg` はこのとき、元の縦横比で表示するための情報をファイルに書き込むので、プレーヤーによっては横長に引き伸ばし直して表示する。どちらにしても、正方形の枠に形を保ったまま収まった絵にはならない。

![横長の映像を正方形にするとき、scale だけでは形がゆがむ。crop は端を切り落とし、pad は余白を足す](../images/scale-crop-pad.svg)

形を保ったまま縦横比を変える方法は、端を切り落とすか、余白を足すかの二つである。

## `crop`: 切り抜く

`crop` には切り抜く幅、高さ、左上の位置を渡す。位置を省くと、中央が切り抜かれる。

```console
$ ffmpeg -v error -i input.mp4 -vf "crop=720:720" -c:a copy cropped.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 cropped.mp4
720,720
```

左上から切り抜くなら `crop=720:720:0:0`、右端なら `crop=720:720:iw-720:0` と書く。

上下や左右に黒い帯の入った動画から、帯を取り除くのにも `crop` を使う。帯の大きさは `cropdetect` フィルターが調べてくれる。ログに `crop=幅:高さ:x:y` の形で候補が表示されるので、それをそのまま `-vf` に渡す。

## `pad`: 余白を足す

`pad` には余白を足したあとの幅と高さ、元の絵を置く位置を渡す。次の例は幅を 720 に縮めてから、上下に余白を足して正方形にする。

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=720:-2,pad=720:720:(ow-iw)/2:(oh-ih)/2" -c:a copy padded.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 padded.mp4
720,720
```

`ow` と `oh` は余白を足したあとの幅と高さ、`iw` と `ih` は足す前の幅と高さである。`(ow-iw)/2:(oh-ih)/2` は、元の絵を中央に置く位置になる。余白は黒で塗られる。色を変えるには `pad=720:720:(ow-iw)/2:(oh-ih)/2:white` のように 5 番めに書く。

## 決まった枠に収める

入力の縦横比が分からないまま、「1920×1080 に収めたい」ということは多い。`scale` の `force_original_aspect_ratio` を使うと、縦横比を保ったまま、枠に収まる大きさ、または枠を覆う大きさを計算してくれる。

枠に収めて、足りないところに余白を足すには、`decrease` と `pad` を組み合わせる。

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" -t 1 -an fit.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 fit.mp4
1080,1920
```

枠を覆うように拡大して、はみ出たところを切り落とすには、`increase` と `crop` を組み合わせる。

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -t 1 -an fill.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 fill.mp4
1080,1920
```

どちらも 1080×1920 の縦長の動画になる。前者は横長の絵の上下に大きな余白が付き、後者は絵の中央だけが画面いっぱいに表示される。

## 回転と反転

| フィルター | 動作 |
|---|---|
| `transpose=1` | 時計回りに 90 度回す |
| `transpose=2` | 反時計回りに 90 度回す |
| `hflip` | 左右を反転する |
| `vflip` | 上下を反転する |

180 度回すには、`hflip,vflip` とつなぐ。

```console
$ ffmpeg -v error -i input.mp4 -vf "transpose=1" -t 1 -an rotated.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 rotated.mp4
720,1280
```

スマートフォンで撮った動画は、絵を回さずに「回して表示する」という情報だけを持っていることがある。`ffmpeg` は既定で、この情報に従って絵を回してからフィルターに渡す。そのため、こうした動画に `transpose` を重ねてかけると、回しすぎになる。
