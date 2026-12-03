# サムネイルとコンタクトシートを作る

動画の一覧に並べる小さな画像が欲しい。長い動画の内容を、一枚の画像で見渡したい。どちらも動画からフレームを取り出して加工する処理で、[「`-frames:v` / `-update`: 静止画を取り出す」](../stills/extract.md)の応用である。

## サムネイルを一枚作る

位置を決めて一枚取り出し、小さくする。

```console
$ ffmpeg -v error -ss 3 -i input.mp4 -vf "scale=320:-2" -frames:v 1 -update 1 -q:v 3 thumb.jpg
$ ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x thumb.jpg
320x180
```

位置を決め打ちにすると、真っ黒な場面や、場面が切り替わる途中のぼやけたフレームに当たることがある。`thumbnail` フィルターは指定した枚数のフレームを見比べて、その中でいちばん代表的な一枚を選ぶ。

```console
$ ffmpeg -v error -i input.mp4 -vf "thumbnail=100,scale=320:-2" -frames:v 1 -update 1 -q:v 3 auto.jpg
```

`thumbnail=100` は、先頭の 100 フレームから一枚を選ぶ。数を大きくするほど、広い範囲から選べるが、そのぶんメモリーと時間を使う。

動画の長さに対する割合で位置を決めたいときは、`ffprobe` で長さを調べて計算する。次の例は全体の 3 割の位置を使う。

```console
$ t=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4 | awk '{ print $1 * 0.3 }'); echo "$t"; ffmpeg -v error -ss "$t" -i input.mp4 -vf "scale=320:-2" -frames:v 1 -update 1 -q:v 3 percent.jpg
3
```

## コンタクトシートを作る

一定の間隔で取り出したフレームを、一枚の画像に並べたものをコンタクトシートと呼ぶ。`tile` フィルターが流れてくるフレームを格子に並べる。

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=1,scale=320:-2,tile=5x2" -frames:v 1 -update 1 sheet.png
$ ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x sheet.png
1600x360
```

フィルターは三つの段階になっている。

1. `fps=1`: 1 秒に 1 枚のフレームを取り出す。
2. `scale=320:-2`: 幅 320 に縮める。
3. `tile=5x2`: 横 5 枚、縦 2 枚に並べて、一枚の画像にする。

10 秒の動画から 10 枚を取り出し、5×2 の格子に並べたので、1600×360 の画像ができた。

### 時刻を入れて、間隔を空ける

各コマに時刻を入れ、コマのあいだに余白を取ると、見やすくなる。

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=1,scale=320:-2,drawtext=text='%{pts\:hms}':fontcolor=white:fontsize=20:x=6:y=h-th-6:box=1:boxcolor=black@0.6,tile=5x2:margin=8:padding=8:color=white" -frames:v 1 -update 1 sheet2.png
```

![10 枚のフレームを 5×2 に並べ、それぞれの左下に時刻を入れたコンタクトシート](../images/contact-sheet.png)

`drawtext` を `tile` の前に置いているので、並べる前の一枚ずつに時刻が描かれる。`tile` の `margin` は外側の余白、`padding` はコマのあいだの余白、`color` は余白の色である。

### 動画の長さに合わせる

コマの数を決めておき、動画の長さに合わせて間隔を変えたいことが多い。長さをコマの数で割って、`fps` に渡す。次の例はどんな長さの動画からも 4×3 の 12 コマを作る。

```console
$ d=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4); ffmpeg -v error -i input.mp4 -vf "fps=12/$d,scale=320:-2,tile=4x3" -frames:v 1 -update 1 sheet3.png
$ ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x sheet3.png
1280x540
```

`fps=12/10.000000` は、10 秒のあいだに 12 枚を取り出す指定になる。`fps` には、このように分数を書ける。

## 一定の間隔でたくさん作る

シークバーにマウスを載せたときに出る小さな画像のように、一定の間隔のサムネイルが大量に要るときは、連番で書き出す。

```console
$ mkdir thumbs
$ ffmpeg -v error -i input.mp4 -vf "fps=1/2,scale=160:-2" -q:v 5 thumbs/%03d.jpg
$ ls thumbs
001.jpg
002.jpg
003.jpg
004.jpg
005.jpg
```

`fps=1/2` は 2 秒に 1 枚である。`tile` と組み合わせて一枚の大きな画像にまとめ、表示する側で切り出して使う方法もある。
