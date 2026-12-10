# ImageMagick とはなにか

ImageMagick は画像の変換、加工、合成を行うソフトウェアスイートである。形式を変える、大きさを変える、複数の画像を重ねる、文字を描き入れるといった処理を、コマンドラインから、あるいはプログラムのライブラリとして実行できる。

開発は、非営利組織の ImageMagick Studio LLC が行っている。最初の版は 1990 年に公開され、中心部分は C で書かれている。ソースは <https://github.com/ImageMagick/ImageMagick> で公開されている。

ライセンスは ImageMagick License である。個人でも企業でも、商用でも無償で使える。再配布するときは、ライセンスの写しを付け、ImageMagick Studio LLC への帰属を示す必要がある。ソースの公開は求められず、GPL v3 とも両立するとライセンスの文面に書かれている。

## 構成

ImageMagick は同じ核の上に複数の入口を持つ。

![コマンドの magick、MagickWand、MagickCore、形式ごとのコーダーと外部の delegate が層になっている](../images/components.svg)

画像を読み書きして加工する処理の本体は、C のライブラリ MagickCore にある。MagickWand はその上に作られた高水準の C のライブラリで、コマンドラインの `magick` の実装も MagickWand の中にある。C++ からは Magick++ を、Perl からは PerlMagick を使う。

形式ごとの読み書きは、コーダー（`coders/` の下の C のファイル）が受け持つ。PNG や JPEG のように外部のライブラリを使う形式は、そのライブラリを delegate として呼び出す。PDF や PostScript のように外部のプログラム（Ghostscript）に処理を任せる形式もある。対応する形式は `magick -list format` で一覧できる。

```console
$ magick -list format | head -n 8
   Format  Mode  Description
-------------------------------------------------------------------------------
      3FR  r--   Hasselblad CFV/H3D39II Raw Format (0.21.2-Release)
      3G2  r--   Media Container
      3GP  r--   Media Container
        A* rw+   Raw alpha samples
      AAI* rw+   AAI Dune image
       AI  rw-   Adobe Illustrator CS2
```

`Mode` 列の三文字は左から順に、読める（`r`）、書ける（`w`）、複数の画像を一つのファイルに持てる（`+`）を表す。形式名の右の `*` はファイルの代わりにメモリ上のデータを直接読み書きできることを示す。

## `magick` と旧名のコマンド

ImageMagick 7 のコマンドは `magick` に一本化されている。ImageMagick 6 までは、用途ごとに別のコマンドがあった。7 でも、`convert` や `identify` などの旧名は `magick` へのシンボリックリンクとして残っている。リンクの名前で、どの機能として動くかが決まる。

```console
$ readlink "$(command -v identify)"
magick
$ identify scene.png
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
$ magick identify scene.png
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
```

どちらの書き方でも結果は同じである。`magick` の引数の先頭にサブコマンド名を書く形が、7 の標準の書き方で、本書もこの形で書く。

| コマンド | 役割 |
|---|---|
| `magick` | 画像を読み、加工し、書き出す（旧 `convert`） |
| `magick identify` | 画像の情報を表示する |
| `magick mogrify` | 画像を加工して、元のファイルを置き換える |
| `magick composite` | 二つの画像を重ねる |
| `magick montage` | 複数の画像を並べて一枚にする |
| `magick compare` | 二つの画像の差を測る |
| `magick stream` | 画像の画素を、一行ずつ読みながら生のデータとして書き出す |
| `magick conjure` | MSL（Magick Scripting Language）のスクリプトを実行する |
| `magick display` / `magick animate` / `magick import` | 画像の表示、アニメーションの再生、画面の取り込み（X サーバーが要る） |

`convert` は ImageMagick 7 では非推奨である。実行すると、警告が標準エラー出力に出る。

```console
$ convert scene.png converted.png
WARNING: The convert command is deprecated in IMv7, use "magick" instead of "convert" or "magick convert"

```

警告が出るだけで、変換自体は行われる。ImageMagick 6 を前提にした記事のコマンドは、先頭の `convert` を `magick` に置き換えれば動くことが多い。ただし、7 で結果が変わる指定もある（付録の[「ImageMagick 6 からの移行」](../appendix/migration.md)）。OS が配るパッケージによっては、入っているのが ImageMagick 6 で、`magick` がないこともある。入れたもののバージョンは、[「ImageMagick の導入」](install.md)の手順で確かめる。
