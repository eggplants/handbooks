# `-font` / `-pointsize`: フォントを選ぶ

文字を描くには、フォントが要る。ImageMagick が使えるフォントは、`magick -list font` で確かめられる。

```console
$ magick -list font | grep -c 'Font:'
107
$ magick -list font | grep 'Font: \(DejaVu\|IPA\)' | tr '\n' ' '
  Font: DejaVu-Sans   Font: DejaVu-Sans-Bold   Font: DejaVu-Sans-Mono   Font: DejaVu-Sans-Mono-Bold   Font: DejaVu-Sans-Mono-Bold-Oblique   Font: DejaVu-Sans-Mono-Oblique   Font: DejaVu-Serif   Font: DejaVu-Serif-Bold   Font: IPAGothic   Font: IPAPGothic
```

フォントの名前は `Font:` に続くハイフンでつないだ形である。一つの名前に、ファイルの場所（`glyphs:`）と、字体の情報が対応する。

```console
$ magick -list font | grep -A7 'Font: DejaVu-Sans$'
  Font: DejaVu-Sans
    family: DejaVu Sans
    style: Normal
    stretch: Normal
    weight: 400
    metrics: not defined
    glyphs: /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
    index: 0
```

ここで使っている環境には、`DejaVu` と `IPA ゴシック` が入っている。数と名前は、環境によって違う。

## `-font`: フォントを決める

`-font` に、一覧にある名前か、フォントのファイルのパスを渡す。

```console
$ magick -size 360x50 xc:white -font DejaVu-Sans-Bold -pointsize 30 -annotate +10+36 'Handbook' bold.png
$ magick -size 360x50 xc:white -font /usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf -pointsize 30 -annotate +10+36 'Handbook' serif.png
$ magick bold.png serif.png -append fonts.png
```

![上は DejaVu Sans の太字、下は DejaVu Serif の Handbook という文字](../images/fonts.png)

名前で指定する形は短くて読みやすいが、環境ごとにフォントが違うと、同じ名前が見つからないことがある。ファイルのパスで指定すれば、フォントのファイルさえあれば、環境を問わず同じ字体で描ける。

**`-font` はあとの文字描画にだけ効く設定で、描く操作より前に書く。** `-annotate` を先に書くと、既定のフォントで描かれる。

## 日本語を描くには日本語のフォントが要る

日本語の字形を持たないフォントで日本語を描くと、文字が欠ける。日本語の字形を持つフォントを指定する。

```console
$ magick -size 360x50 xc:white -pointsize 28 -annotate +10+36 '日本語の見出し' default.png
$ magick -size 360x50 xc:white -font IPAGothic -pointsize 28 -annotate +10+36 '日本語の見出し' ja.png
$ magick default.png ja.png -append ja-fonts.png
```

![上は既定のフォントで描いた日本語で、字形が出ていない。下は IPAGothic で描いた日本語の見出し](../images/ja-fonts.png)

## 見つからないフォントは警告になる

存在しない名前を渡すと、警告が出る。終了コードは 0 のまま、既定のフォントで描かれる。

```console
$ magick -size 200x40 xc:white -font NoSuchFont -annotate +10+30 Hello a.png
magick: unable to read font `NoSuchFont' @ warning/annotate.c/RenderType/1027.
$ magick -size 200x40 xc:white -annotate +10+30 Hello b.png
$ magick compare -metric AE a.png b.png null:
0 (0)
```

警告が出ても画像はできるので、スクリプトの中で気づきにくい。想定した字体になっているかは、画像を見て確かめる。

## `-pointsize` と `-density`

`-pointsize` は、文字の大きさをポイントで決める。`-density` を決めないと 1 ポイントが 1 ピクセルになる。

```console
$ magick -pointsize 24 label:Hello size1.png
$ magick -density 144 -pointsize 24 label:Hello size2.png
$ magick identify size1.png size2.png
size1.png PNG 56x35 56x35+0+0 8-bit Grayscale Gray 256c 737B 0.000u 0:00.000
size2.png PNG 111x68 111x68+0+0 8-bit Grayscale Gray 256c 1173B 0.000u 0:00.000
```

`-density 144` で、画像の大きさが約 2 倍になった。`-density` は、1 インチあたりの画素数で、既定の 72 のときに 1 ポイントが 1 ピクセルになる。
