# 画像リストと丸括弧

縮めた画像を、元の画像の横に並べたい。元の画像を縮める操作はリストにある画像すべてに掛かるので、元の画像まで縮んでしまう。丸括弧で、操作を掛ける範囲を区切る。

```console
$ magick scene.png \( +clone -resize 50% \) +append side.png
$ magick identify side.png
side.png PNG 480x200 320x200+0+0 8-bit sRGB 14068B 0.000u 0:00.000
```

![元の風景の画像の右に、半分に縮めた複製が並んでいる](../images/side.png)

`\(` から `\)` までが一つの小さなリストである。丸括弧を開くと、外のリストは脇に置かれ、中は空のリストから始まる。丸括弧の中の `+clone` は外のリストの最後の画像（`scene.png`）を複製して、中のリストに入れる。`-resize 50%` は、中のリストにある複製だけに掛かる。`\)` で閉じると、中のリストの画像が外のリストの末尾に加わり、`+append` が二枚を横に並べた。

![丸括弧の中のリストにだけ -resize が掛かり、閉じるともとのリストの末尾に戻る](../images/image-list.svg)

出力の `identify` に出ているページジオメトリは、元の `scene.png` の `320x200+0+0` のままである。見た目には影響しないので、気になるときは `+repage` で消す（[「`-crop` / `-trim` / `+repage`: 切り抜く」](../geometry/crop.md)）。

## 丸括弧はシェルに渡すときに守る

`(` と `)` はシェルにとって特別な文字である。バックスラッシュか引用符で守る。

```console
$ magick scene.png \( +clone -resize 50% \) +append side.png
$ magick scene.png '(' +clone -resize 50% ')' +append side.png
```

Windows のコマンドプロンプトでは、バックスラッシュも引用符も要らない。

## リストの確かめ方

リストの中身は `info:` で一枚ずつ出力すると分かる。

```console
$ magick scene.png logo.png \( +clone -resize 50% \) -format '%p:%f %wx%h\n' info:
0:scene.png 320x200
1:logo.png 128x128
2:logo.png 64x64
```

`%p` はリストの番号（0 から数える）である。三枚目は `+clone` で作った `logo.png` の複製で、64×64 に縮んでいる。

## 丸括弧の中で変えた設定は外に残る

**丸括弧の中で変えた設定は、丸括弧を閉じても元に戻らない。** 丸括弧が区切るのは操作の範囲で、設定の範囲ではない。

```console
$ magick logo.png \( +clone -background '#ffd23f' \) -delete 1 -extent 160x160 leak.png
$ magick leak.png -format '%[pixel:p{0,0}]\n' info:
srgb(255,210,63)
```

丸括弧の中で決めた `-background` が外の `-extent` でも使われ、余白が黄色になった。`-respect-parentheses` を先に書くと、丸括弧を閉じたときに設定が元に戻る。

```console
$ magick logo.png -respect-parentheses \( +clone -background '#ffd23f' \) -delete 1 -extent 160x160 keep.png
$ magick keep.png -format '%[pixel:p{0,0}]\n' info:
srgb(255,255,255)
```

## `-clone` / `-delete` / `-swap` / `-reverse`

丸括弧のほかに、リストの並びや中身を直接いじる操作がある。`-clone`、`-delete`、`-swap` は、番号でリストの位置を指す。番号は 0 から数え、負の数は末尾から数える（`-1` が最後）。

```console
$ magick scene.png logo.png photo.jpg -delete 1 -format '%f ' info:
scene.png photo.jpg
$ magick scene.png logo.png photo.jpg -reverse -format '%f ' info:
photo.jpg logo.png scene.png
$ magick scene.png logo.png photo.jpg +swap -format '%f ' info:
scene.png photo.jpg logo.png
$ magick scene.png logo.png photo.jpg -swap 0,2 -format '%f ' info:
photo.jpg logo.png scene.png
$ magick scene.png logo.png -clone 0 -format '%f ' info:
scene.png logo.png scene.png
```

| 操作 | 働き |
|---|---|
| `-delete 1` | 番号が 1 の画像を取り除く |
| `-reverse` | リストの順番を逆にする |
| `+swap` | 最後の二枚を入れ替える |
| `-swap 0,2` | 番号が 0 と 2 の画像を入れ替える |
| `-clone 0` | 番号が 0 の画像の複製を、リストの末尾に足す（丸括弧の中では、外のリストの画像を複製する） |

`-insert` は、最後の画像を指定した位置に差し込み、`-duplicate` は複製を複数作る。

最後の画像を取り除くときは、`+delete` か `-delete -1` と書く。`-delete 0-1` のように範囲でも指定できる。
