# 入力と出力のファイル名

`magick` に渡すファイル名のうち、最後の一つが出力で、それより前はすべて入力である。入力のつもりで最後に書いたファイルは、上書きされる。

```console
$ cp logo.png logo-copy.png
$ magick scene.png logo-copy.png
$ magick identify -format '%f %wx%h\n' logo-copy.png
logo-copy.png 320x200
```

**`magick scene.png logo-copy.png` は、`scene.png` を出力ではなく入力、`logo-copy.png` を出力として読む。** 加工の指定がなくても、最後のファイルは出力として書かれる。128×128 だった `logo-copy.png` は `scene.png` の複製になった。

## `形式:`: 形式を明示する

ファイル名の前に `形式:` を付けると、拡張子や中身に頼らず、形式を決められる。読むときには、ヘッダーを持たない生のデータを読むのに使う。書くときには、拡張子と別の形式にしたい場合と、標準出力へ書く場合に使う。

```console
$ magick scene.png png:- | magick png:- -resize 50% half.png
$ magick identify half.png
half.png PNG 160x100 160x100+0+0 8-bit sRGB 7148B 0.000u 0:00.000
```

`-` は標準入力と標準出力を表す。一つ目の `magick` は PNG を標準出力へ書き、二つ目の `magick` は標準入力から PNG として読んで半分に縮めた。

形式の接頭辞にはファイルを読む形式のほかに、画像を生成するもの（`xc:`、`gradient:`、`label:`、`pattern:`）がある。これらは[「`gradient:` / `xc:` / `pattern:`: 画像を生成する」](../draw/generate.md)で説明する。

## `[ ]`: 読み込む画像や領域を選ぶ

複数の画像を持つファイルは、ファイル名のあとに `[ ]` を付けて、読む画像を選べる。番号は 0 から数える。

```console
$ magick -size 8x8 xc:red xc:green xc:blue three.gif
$ magick 'three.gif[1]' -format '%[pixel:p{0,0}]\n' info:
srgb(0,128,0)
$ magick 'three.gif[0-1]' -format '%f ' info:
three.gif three.gif
```

`[1]` は二番目の画像、`[0-1]` は最初の二枚である。PDF ではページを選ぶのに使う（[「PDF と SVG を読む」](../frames/pdf-svg.md)）。

`[ ]` にジオメトリを書くと、読むときに領域を切り出す。

```console
$ magick 'scene.png[100x50+10+20]' -format '%wx%h %g\n' info:
100x50 320x200+10+20
```

100×50 の画像になるが、ページジオメトリの `320x200+10+20` に、元の画像のどこから切り出したかが残る。`+repage` で消す方法は[「`-crop` / `-trim` / `+repage`: 切り抜く」](../geometry/crop.md)にある。

シェルは `[` と `]` を特別に扱うことがあるので、引用符で囲む。

## ワイルドカード

`*` と `?` を含むファイル名は、シェルが展開する。引用符で囲むと、シェルは展開せず、`magick` が自分で展開する。

```console
$ magick -size 8x8 xc:red a1.png
$ magick -size 8x8 xc:blue a2.png
$ magick 'a*.png' +append -format '%wx%h\n' info:
16x8
```

`a1.png` と `a2.png` が横に並び、16×8 の画像になった。`magick` に展開させる書き方は、ファイルが数万個あって、シェルが `Argument list too long` で止まるときに役に立つ。

## `@リスト`: ファイル名の一覧から読む

`@` で始めたファイル名は、そのファイルに書かれた名前の一覧として扱われる。名前は空白や改行で区切られるので、1 行に 1 つずつ書くとよい。空白を含む名前は、引用符で囲む。

```console
$ printf 'scene.png\nlogo.png\n' > list.txt
$ magick @list.txt -format '%f\n' info:
scene.png
logo.png
```

Debian のパッケージが入れる `policy.xml` は、この `@` の形式を禁止している（[「`policy.xml`: 何を許すかを決める」](../config/policy.md)）。

## 複数の画像を書く

複数の画像を、一枚しか持てない形式へ書くと、連番のファイルが作られる。

```console
$ magick three.gif out.png
$ ls out*
out-0.png
out-1.png
out-2.png
```

連番の形はファイル名に `%d` を書いて決める。`%03d` のように桁を指定でき、`-scene` で開始番号を変えられる。

```console
$ magick three.gif frame-%03d.png
$ magick three.gif -scene 5 s-%d.png
$ ls frame-* s-*
frame-000.png
frame-001.png
frame-002.png
s-5.png
s-6.png
s-7.png
```

複数の画像を一つのファイルにまとめる形式（GIF、PDF、TIFF）へ書くときに、画像ごとに別のファイルへ分けたければ、`+adjoin` を付ける。

```console
$ magick three.gif +adjoin adj.gif
$ ls adj*
adj-0.gif
adj-1.gif
adj-2.gif
```

## `-set filename:`: 出力名に画像の情報を入れる

出力のファイル名の中に、画像の情報を入れられる。まず `-set filename:名前 値` で値を作り、ファイル名の `%[filename:名前]` で取り出す。

```console
$ magick scene.png -set filename:size '%wx%h' 'scene-%[filename:size].png'
$ ls scene-*
scene-320x200.png
```

`%wx%h` は幅と高さを表すパーセントエスケープで、[「`-format`: パーセントエスケープで情報を取り出す」](escapes.md)で説明する。
