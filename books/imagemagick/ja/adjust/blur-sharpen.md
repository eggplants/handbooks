# `-blur` / `-sharpen` / `-unsharp`: ぼかしとシャープ

背景をぼかしたい。`-blur` に、半径と標準偏差（シグマ）を渡す。

```console
$ magick scene.png -blur 0x2 blur2.png
$ magick scene.png -blur 0x6 blur6.png
$ magick scene.png blur2.png blur6.png +append -resize 60% blur.png
```

![左から、元の風景、シグマ 2 でぼかした風景、シグマ 6 でぼかした風景](../images/blur.png)

`-blur 半径xシグマ` のうち、強さを決めるのはシグマである。大きいほど強くぼける。半径は計算に使う範囲を決めるだけで、**0 にしておくと、ImageMagick が意味のある最大の半径を選ぶ。** 迷ったら `0xシグマ` と書く。

`-blur` は、横方向、縦方向と、1 次元の計算を 2 回に分けて行う。`-gaussian-blur` は、2 次元の計算を一度に行うので、結果はほぼ同じで、時間が掛かる。4000×3000 の画像で試した手元の環境では、`-gaussian-blur` の CPU 時間は、`-blur` の 2 倍を超えた。

## `-sharpen` / `-unsharp`: 引き締める

縮小した写真は、輪郭が甘くなる。シャープを掛けると、輪郭が引き締まる。

```console
$ magick scene.png -resize 50% small.png
$ magick small.png -unsharp 0x1 sharp.png
$ magick small.png -unsharp 0x1+3 strong.png
$ magick small.png sharp.png strong.png -crop 80x50+10+45 +repage +append -sample 300% sharpen.png
```

![左から、縮小した風景、-unsharp 0x1 で引き締めた風景、-unsharp 0x1+3 で強く引き締めた風景。右は輪郭の周りに縁取りが出ている](../images/sharpen.png)

`-unsharp 半径xシグマ+ゲイン+しきい値` は、元の画像とぼかした画像の差を、元の画像に足し戻す。ゲインは足す量で、既定は 1.0 である。しきい値は、差がそれ以下の部分に変化を加えない境目で、既定は 0.05 になる。

ゲインを大きくすると、輪郭の周りに白や黒の縁取り（ハロー）が出る。写真を縮めたあとに、`-unsharp 0x1` を足すくらいが目安である。

`-sharpen 半径xシグマ` は、同じ系統の操作で、ゲインとしきい値がなく、半径とシグマだけで強さが決まる。量を細かく決めたいときは `-unsharp` を使う。

シャープは輪郭だけでなくノイズも強める。縮小で甘くなった輪郭を補う目的なら、縮小のあとに掛ける。
