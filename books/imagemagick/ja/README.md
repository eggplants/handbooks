# はじめに

スマートフォンで撮った写真をブログに載せるときは、向きと大きさを直す作業が一枚ごとに要る。画像編集ソフトで開き、回し、縮めて、書き出す。三枚目あたりで、同じ操作を繰り返していることに気づく。

ImageMagick はこの繰り返しをコマンド一つにまとめるソフトウェアである。画像を読み込み、向きを直し、大きさを変え、不要な情報を捨てて書き出すまでを、コマンドラインに並べた指定の順に行う。

```console
$ magick identify phone.jpg
phone.jpg JPEG 200x150 200x150+0+0 8-bit sRGB 7779B 0.000u 0:00.000
$ magick phone.jpg -auto-orient -resize 100x -strip phone-small.jpg
$ magick identify phone-small.jpg
phone-small.jpg JPEG 100x133 100x133+0+0 8-bit sRGB 4350B 0.000u 0:00.000
```

`phone.jpg` は、横長の画素のまま保存され、「右に 90 度回して表示する」という向きの情報（EXIF の Orientation）が付いたファイルである。`-auto-orient` が向きの情報どおりに画素を回し、`-resize 100x` が横幅を 100 ピクセルにそろえ、`-strip` が撮影日時や位置情報などのメタデータを取り除く。結果は縦長の 100×133 になる。

![一枚ずつ画像編集ソフトで開いて直す作業と、コマンド一つで全部の画像を直す作業の比較](images/before-after.svg)

コマンドはファイルの一覧を渡せば何百枚にも同じ指定を適用できる。ImageMagick にできるのは縮小や回転だけではない。形式の変換、色の調整、文字や図形の描き込み、複数の画像の合成、アニメーション GIF の組み立て、画像どうしの差の検出まで、同じコマンドラインの書き方で扱える。

## 対象読者

シェルでコマンドを実行でき、PNG と JPEG の違いをおおまかに知っている人を想定している。色空間や ICC プロファイルの知識は要らない。必要になった章で説明する。

## 対象バージョン

本書の説明と実行例は ImageMagick 7.1.2-36（2026 年 11 月 16 日リリース）にもとづく。手元のバージョンは `magick -version` で確かめられる。実行例は、公式が配布するソースの tarball（`ImageMagick-7.1.2-36.tar.xz`）を Ubuntu 24.04 の Docker イメージでビルドして採った。

```console
$ magick -version
Version: ImageMagick 7.1.2-36 Q16-HDRI x86_64 983df25e4:20261116 https://imagemagick.org
Copyright: (C) 1999 ImageMagick Studio LLC
License: https://imagemagick.org/license/
Features: Cipher DPC HDRI OpenMP(4.5)
Delegates (built-in): bzlib cairo djvu fftw fontconfig freetype heic jbig jng jp2 jpeg jxl lcms lqr lzma openexr pangocairo png raqm raw rsvg tiff webp x xml zlib zstd
Compiler: gcc (13.3)
```

`Q16-HDRI` は画素の精度の組み合わせで、[「動作環境」](intro/requirements.md)で説明する。`Delegates (built-in)` の行は組み込まれた画像形式のライブラリを並べたもので、行の中身は環境によって違う。PDF の読み込みには Ghostscript 10.02.1 を、文字の描画には DejaVu Sans と IPA ゴシックのフォントを使った。

## 表記

コマンドの入力行は `$` で始めて、出力と区別する。実行例のログイン名は `alice`、ホームディレクトリは `/home/alice` である。実行例は特に断らない限り `/home/alice/work` の下で動かした。ここには、この本のために作った見本の画像が入っている。作り方は付録の[「見本の画像」](appendix/samples.md)にある。

| ファイル | 内容 |
|---|---|
| `scene.png` | 風景を描いた 320×200 の PNG |
| `photo.jpg` | `scene.png` を JPEG にしたもの |
| `phone.jpg` | 横向きの画素に向きの情報が付いた 200×150 の JPEG |
| `logo.png` | 透明な背景を持つ 128×128 の PNG |
| `icon.svg` | 手で書いた SVG |

`identify` の一行の末尾にある処理時間（`0.000u 0:00.000`）は、実行のたびに変わるので、`0.000u 0:00.000` に固定してある。ページに載せた画像はコマンドの結果を `-strip` でメタデータを除いて保存したものである。

## 読み方

日々の操作は第 1 部の[「基本的な使い方」](basics/README.md)で足りる。第 2 部は思ったとおりの結果にならないときに読む。オプションを書く順番で結果が変わる理由が分かる。第 3 部は加工の種類ごとの章で、必要なところから引ける。第 4 部は設定ファイル、資源の制限、ライブラリとしての使い方を扱う。第 5 部には実例を置いた。付録にはオプションの分類、`-compose` の演算子の一覧、ImageMagick 6 からの移行、エラーメッセージの読み方がある。
