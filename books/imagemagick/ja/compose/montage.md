# `magick montage`: コンタクトシートを作る

たくさんの画像を、ファイル名のラベル付きで、一枚の一覧にしたい。`magick montage` は、そのための専用のコマンドである。

```console
$ magick rose: rose.png
$ magick montage -label '%f' scene.png photo.jpg logo.png rose.png -tile 2x2 -geometry 160x100+8+8 -background '#fffaf0' -depth 8 sheet.png
$ magick identify -format '%wx%h\n' sheet.png
352x274
```

![2 列 2 行に、風景、写真、ロゴ、バラの 4 枚が並び、それぞれの下にファイル名のラベルがある](../images/sheet.png)

`-tile 2x2` は、列と行の数（`列x行`）である。`-geometry 160x100+8+8` は、一枚あたりの大きさと、周りの余白で、画像を、この枠の中に縦横比を保って収める。`-label '%f'` は、各画像の下に出す文字で、`%f` はファイル名である。

**`-label` は、ラベルを付ける画像を読み込む前に書く。** 設定はそのあとに読み込む画像に効く。上の例では `-label '%f'` を、画像の名前より前に置いた。

## 余白をなくして並べる

`-geometry +0+0` だけを指定すると、画像は元の大きさのまま、余白なしで並ぶ。`-tile` を省いた 2 枚は 1 行に並んだ。

```console
$ magick montage scene.png photo.jpg -geometry +0+0 plain.png
$ magick identify -format '%wx%h\n' plain.png
640x200
```

## 飾りを付ける

`-shadow` で影を、`-frame` で枠を付けられる。

```console
$ magick montage -label '%f' -shadow -frame 4 -background '#fffaf0' scene.png logo.png -tile 2x1 -geometry 160x100+12+12 -depth 8 frames.png
```

![風景とロゴが、枠と影付きで 2 枚並び、下にファイル名のラベルがある](../images/frames.png)

`magick montage` は、読み込んだ画像すべてを一枚の画像にするコマンドで、`-append` よりも、枠、ラベル、余白を一度に決めたいときに向く。画像の数が多いときは、シェルのワイルドカードで `magick montage *.png` のように渡せる。
