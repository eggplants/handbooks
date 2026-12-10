# `-append` / `+append`: 画像を並べる

2 枚の画像を横に並べて、1 枚にしたい。`+append` を付ける。

```console
$ magick scene.png logo.png +append side.png
$ magick identify -format '%wx%h\n' side.png
448x200
```

幅は 320 + 128 = 448 になり、高さは大きいほうの 200 になった。縦に並べるときは、`-append` を使う。

![+append は画像を左から右へ横に並べ、-append は上から下へ縦に並べる](../images/append.svg)

`+` と `-` の違いは、`+append` が横、`-append` が縦である。

## 大きさの違う画像を並べる

大きさが違う画像を並べると、小さいほうの周りに余白ができる。余白の色は `-background`、位置は `-gravity` で決める。

```console
$ magick scene.png logo.png -background '#ffd23f' -gravity center +append center.png
```

![風景の画像の右に、ロゴが上下の中央に揃えて並んでいる。ロゴの上下の余白は黄色](../images/center.png)

`-gravity` を付けないと、画像は上に揃い、余白は `-background` の既定の色（白）になる。

## 画像に文字を付ける

`label:` で作った文字の画像を、`-append` で画像の下に付けると、キャプション付きの画像になる。

```console
$ magick scene.png \( -size 320x30 -background '#ffd23f' -fill '#3b3b3b' -font DejaVu-Sans-Bold -pointsize 18 -gravity center label:Caption \) -append captioned.png
$ magick identify -format '%wx%h\n' captioned.png
320x230
```

![風景の画像の下に、黄色い帯があり、中央に Caption と書かれている](../images/captioned.png)

丸括弧の中に `-size` や `-background` などの設定を書いたのは、丸括弧の外の画像に影響させないためである（[「画像リストと丸括弧」](../cli/image-list.md)）。

並べる順番はコマンドラインに書いた順である。キャプションを上に付けたいときは、`label:` を先に書く。
