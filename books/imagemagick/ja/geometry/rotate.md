# `-rotate` / `-flip` / `-flop`: 回す、裏返す

画像を回す操作は角度を渡す `-rotate` と、向きが決まった `-flip`、`-flop` の二種類に分かれる。

```console
$ magick scene.png -rotate 90 -format '%wx%h\n' info:
200x320
$ magick scene.png -rotate -90 -format '%wx%h\n' info:
200x320
```

角度は時計回りに度で指定する。90 度回すと 320×200 が 200×320 になり、負の値は反時計回りに回す。

## 90 度の倍数でない角度

45 度のような角度で回すと、四隅に空きができるので、画像の大きさが増える。空きは `-background` の色で塗られる。

```console
$ magick logo.png -rotate 45 -format '%wx%h %[pixel:p{0,0}]\n' info:
184x184 srgba(255,255,255,1)
$ magick logo.png -background none -rotate 45 -format '%wx%h %[pixel:p{0,0}]\n' info:
184x184 srgba(0,0,0,0)
```

一つ目の空きは白、二つ目は `-background none` で透明になった。PNG のような透明を持てる形式では、透明にするほうが多い。

回したあとのページジオメトリは元のキャンバスとずれた値になることがある。

```console
$ magick scene.png -rotate 45 -format '%wx%h %g\n' info:
370x370 370x370-25-85
```

大きさは 370×370 で、ページジオメトリは `370x370-25-85` になった。続けて重ねたり並べたりするときは、`+repage` で記録を消す（[「`-crop` / `-trim` / `+repage`: 切り抜く」](crop.md)）。

## `>` / `<`: 横長か縦長のときだけ回す

`-rotate` の角度に `>` を付けると、幅が高さより大きい（横長の）ときだけ回し、`<` を付けると、幅が高さより小さい（縦長の）ときだけ回す。

```console
$ magick scene.png -rotate '90>' -format '%wx%h\n' info:
200x320
$ magick logo.png -rotate '90>' -format '%wx%h\n' info:
128x128
```

横長の `scene.png` は回って 200×320 になり、正方形の `logo.png` は、幅が高さより大きくないので回らなかった。向きがまちまちの写真を、縦長にそろえたいときに使う。

## `-flip` / `-flop`: 裏返す

`-flip` は上下を、`-flop` は左右を、鏡に映したように入れ替える。

```console
$ magick scene.png -resize 160x \( -clone 0 -flip \) \( -clone 0 -flop \) +append flip-flop.png
```

![左から、元の風景、上下を入れ替えた風景、左右を入れ替えた風景](../images/flip-flop.png)

`-flip` は上下の、`-flop` は左右の入れ替えである。丸括弧の中の `-clone 0` は外のリストの 0 番目（元の画像）を複製するので、二つの操作はどちらも元の画像に掛かる（[「画像リストと丸括弧」](../cli/image-list.md)）。

## `-auto-orient`: EXIF の向きに合わせて回す

スマートフォンの写真は画素を横向きのまま保存して、EXIF の `Orientation` に、何度回して見るかを書く。`-auto-orient` は、その記録のとおりに画素を回し、`Orientation` を `TopLeft`（回さない）に戻す。

```console
$ magick phone.jpg -format '%wx%h %[orientation]\n' info:
200x150 RightTop
$ magick phone.jpg -auto-orient -format '%wx%h %[orientation]\n' info:
150x200 TopLeft
```

200×150 の `phone.jpg` が 150×200 の縦長になった。`-auto-orient` のあとに縮小などの加工を重ねるときは、`-auto-orient` を先頭に近い位置に書く。向きの扱いは[「EXIF と向き」](../meta/exif.md)で詳しく説明する。
