# `palettegen` / `paletteuse`: GIF を作る

操作の手順を見せる短い動画を、README やチャットに貼りたい。貼る先が動画に対応していなければ、GIF にするしかない。`ffmpeg` で GIF を作るのは簡単で、出力の拡張子を `.gif` にすればよい。

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2" -t 5 plain.gif
$ ls -sh plain.gif
432K plain.gif
```

GIF は圧縮の効率が悪いので、そのままでは巨大になる。フレームレートを毎秒 10 フレームに、幅を 480 ピクセルに落とし、長さを 5 秒に限った。この三つを小さくするのが、GIF を作るときの基本である。

## 256 色の制約

GIF の一枚の画像に使える色は、256 色までである。どの 256 色を使うかを決めた表を、パレットと呼ぶ。`ffmpeg` は、指定がなければ、どの映像にも同じ汎用のパレットを使う。映像に出てこない色にもパレットの枠を割くことになるので、グラデーションに縞が出たり、色がざらついたりしやすい。

映像に合わせたパレットを作ってから変換すると、色の再現がよくなる。

![palettegen が映像から 256 色のパレットを作り、paletteuse がそのパレットで映像を GIF の色に置き換える](../images/gif-palette.svg)

`palettegen` フィルターは映像全体を見て、よく使われる色からパレットを作る。`paletteuse` フィルターは映像とパレットを受け取り、映像の色をパレットの色に置き換える。

## 一つのコマンドで作る

`split` で映像を二本に分け、片方からパレットを作り、もう片方にそのパレットを適用する。

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2,split[a][b];[a]palettegen[p];[b][p]paletteuse" -t 5 good.gif
$ ls -sh plain.gif good.gif
744K good.gif
432K plain.gif
```

`-vf` の中身は次の三つの部分からなる。

1. `fps=10,scale=480:-2,split[a][b]`: フレームレートと大きさを落としてから、映像を `a` と `b` に分ける。
2. `[a]palettegen[p]`: `a` からパレットを作り、`p` とする。
3. `[b][p]paletteuse`: `b` に、パレット `p` を適用する。

`-vf` の中でもラベルと `;` は使える。最初の入力と最後の出力が一本ずつであれば、途中で枝分かれしていてもよい。

**パレットを作っても、ファイルは小さくならない。** この例ではむしろ大きくなった。パレットを作る目的は色の再現であり、大きさを減らすには、フレームレート、大きさ、長さを削る。

## パレットを画像として保存する

パレットは 16×16 の画像として保存できる。同じパレットを複数の GIF に使い回したいときは、二回に分けて実行する。

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2,palettegen" -update 1 palette.png
$ ffprobe -v error -show_entries stream=width,height -of default=nw=1 palette.png
width=16
height=16
$ ffmpeg -v error -i input.mp4 -i palette.png -filter_complex "[0:v]fps=10,scale=480:-2[v];[v][1:v]paletteuse" -t 5 twostep.gif
```

二回めは入力が二つになるので、`-filter_complex` で書く。

## 調整するオプション

| 指定 | 内容 |
|---|---|
| `palettegen=max_colors=64` | パレットの色数を減らす。ファイルは小さくなり、色は粗くなる |
| `palettegen=stats_mode=diff` | 動いている部分の色を優先する。背景が動かない画面の録画に向く |
| `paletteuse=dither=bayer` | 色の置き換え方を変える。既定より小さくなりやすいが、模様が見える |
| `-loop 0` | 無限に繰り返す（既定）。`-loop -1` で繰り返さない |

## GIF の代わりに

貼る先が対応しているなら、GIF より動画のほうがずっと小さい。同じ内容を H.264 の MP4 にして比べる。

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2" -t 5 -an -pix_fmt yuv420p -movflags +faststart small.mp4
$ ls -sh good.gif small.mp4
744K good.gif
116K small.mp4
```

アニメーションに対応した WebP も、GIF より小さくなる。出力の拡張子を `.webp` にして、`-loop 0` を付ける。

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2" -t 5 -loop 0 anim.webp
$ ls -sh good.gif anim.webp
280K anim.webp
744K good.gif
```
