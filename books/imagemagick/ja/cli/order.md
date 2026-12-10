# オプションの順番: 設定と操作

`-resize 50%` を入力ファイルの前に書くと、`magick` はエラーで止まる。

```console
$ magick -resize 50% scene.png half.png
magick: no images found for operation `-resize' at CLI arg 1 @ error/operation.c/CLIOption/5488.
```

ImageMagick 6 の記事ではオプションを入力ファイルの前に書く例をよく見かける。7 では、オプションは書いた位置で、そのときの状態に対して実行される。読み込む前にはまだ画像がないので、`-resize` の相手がいない。

## 操作: いまのリストにある画像を加工する

`-resize` や `-blur` のように、画像を加工するオプションを操作と呼ぶ。操作は書いた時点で画像のリストに入っているすべての画像に対して、一度だけ実行される。

```console
$ magick scene.png logo.png -resize 50% -format '%f %wx%h\n' info:
scene.png 160x100
logo.png 64x64
$ magick scene.png -resize 50% logo.png -format '%f %wx%h\n' info:
scene.png 160x100
logo.png 128x128
```

一つ目は二枚を読んでから縮めるので、どちらも半分になる。二つ目は `scene.png` だけを縮めてから `logo.png` を読むので、`logo.png` は 128×128 のままである。

## 設定: あとの読み込みと操作が使う値を変える

`-size`、`-fill`、`-background`、`-gravity`、`-quality` のように、あとの処理が参照する値を変えるオプションを設定と呼ぶ。設定は次に別の値に変えるまで有効で、すでに実行された処理には影響しない。

```console
$ magick -size 20x10 xc:red before.png
$ magick xc:red -size 20x10 after.png
$ magick identify -format '%f %wx%h\n' before.png after.png
before.png 20x10
after.png 1x1
```

`xc:red` は、大きさを `-size` で決めてから読む画像である。`-size` を先に書いた一つ目は 20×10 になり、あとに書いた二つ目は、`-size` が効く前に `xc:red` を読み終えているので、既定の 1×1 のままになった。

操作が設定を参照する場合も同じである。`-extent` は、余白を `-background` の色で塗る。

```console
$ magick logo.png -background '#ffd23f' -extent 160x160 e1.png
$ magick logo.png -extent 160x160 -background '#ffd23f' e2.png
$ magick e1.png -format '%[pixel:p{0,0}]\n' info:
srgb(255,210,63)
$ magick e2.png -format '%[pixel:p{0,0}]\n' info:
srgb(255,255,255)
```

左上の画素は、一つ目が黄色 `srgb(255,210,63)`、二つ目が白である。二つ目では、`-extent` を実行したときの `-background` がまだ既定の白だった。

## 操作の順番で結果が変わる

操作どうしの順番も結果を変える。[「コマンドラインの仕組み」](README.md)の冒頭の例のように、`-resize` と `-crop` では、並べ替えると画像の大きさが変わる。順番に迷ったときは、操作を一つずつ足しながら、そのつど結果を確かめる。

## 設定でも操作でもないオプション

オプションは、`magick -help` が六つのグループに分けている。数は 7.1.2-36 の `magick -help` を数えたものである。

| グループ | 数 | 働き | 例 |
|---|---|---|---|
| Image Settings | 89 | 設定。あとの読み込み、操作、書き出しの既定値を変える | `-size`、`-fill`、`-gravity`、`-quality` |
| Image Operators | 136 | 操作。いまのリストの画像を一枚ずつ加工する | `-resize`、`-blur`、`-rotate` |
| Image Channel Operators | 2 | チャンネルを取り出したり入れ替えたりする | `-separate`、`-channel-fx` |
| Image Sequence Operators | 23 | リスト全体を相手にする操作 | `-append`、`-flatten`、`-layers`、`-crop`、`-write` |
| Image Stack Operators | 6 | リストの並びや中身を変える | `-clone`、`-delete`、`-swap` |
| Miscellaneous Options | 7 | 画像を扱わないオプション | `-version`、`-list`、`-debug` |

分類は、挙動を予想するための手がかりになる。`-crop` や `-write` のように、リストの枚数や中身を変えうる操作は、`Image Sequence Operators` に入っている。全オプションの分類は[「オプションの分類」](../appendix/options.md)にある。

## `-` と `+`: 逆の働きの組

`-adjoin` と `+adjoin` のように、先頭の記号が `-` か `+` かで、働きが逆になるオプションが多い。

| オプション | `-` | `+` |
|---|---|---|
| `-adjoin` | 複数の画像を一つのファイルに書く（既定） | 画像ごとに別のファイルへ書く |
| `-append` | 縦に並べる | 横に並べる |
| `-repage` | ジオメトリを指定する | ページジオメトリを消す |
| `-clone` | 指定した画像を複製する | 最後の画像を複製する |

`+` の意味はオプションごとに決まっていて、「無効にする」とは限らない。表の組はこの本で使う。
