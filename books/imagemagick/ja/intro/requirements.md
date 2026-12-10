# 動作環境

ImageMagick を動かせるかどうかは、OS と CPU の組み合わせ、画素の精度、外部のプログラムの三つで決まる。

## 対応する OS と CPU

公式のリリースページが配る実行ファイルは、次の環境向けである。これ以外の環境ではソースからビルドする。

| OS | CPU | 配布の形 |
|---|---|---|
| Linux | x86_64、arm64（glibc 向けと musl 向け） | portable の tarball |
| Linux | x86_64 | AppImage |
| macOS | arm64 | portable の tarball |
| Windows | x86、x64、arm64 | インストーラー、portable の 7z |

## 画素の精度: Q8、Q16、HDRI

配布物の名前に付く `Q8`、`Q16`、`Q16-HDRI` は、ImageMagick が画素を内部でどう持つかを表す。Q のあとの数字は 1 チャンネルあたりのビット数で、HDRI は値を浮動小数点数で持つことを示す。ソースでは次の型で定義されている。

| 名前 | 1 チャンネルの型 | 値の基準 |
|---|---|---|
| Q8 | 8 ビットの整数 | 0〜255 |
| Q16 | 16 ビットの整数 | 0〜65535 |
| Q16-HDRI | 32 ビットの浮動小数点数 | 0〜65535 を基準に、負の値や範囲外の値も持てる |

公式の配布物とパッケージの多くは Q16 か Q16-HDRI で、ImageMagick 7 は HDRI を既定で有効にする。手元のものは `magick -version` の `Version` の行（`Q16-HDRI`）と `Features` の行（`HDRI`）で分かる。

HDRI は計算の誤差が小さい一方、メモリを多く使う。1 画素に必要なバイト数はチャンネル数に 1 チャンネルの型の大きさを掛けたものである。Q16-HDRI で RGB の画像なら 3 チャンネルで 12 バイトになる。

```console
$ magick -debug cache -size 4000x4000 xc:red null: 2>&1 | grep -o '(Heap Memory, 4000[^)]*)'
(Heap Memory, 4000x4000x3 183.105MiB)
```

`4000x4000x3` は、幅、高さ、チャンネル数で、4000 × 4000 × 3 × 4 バイトの 183.105 MiB が画素のために確保されている。非 HDRI の Q16 は 1 チャンネルが 2 バイトなので、同じ画像で半分になる。

多くの画像形式は、0 から 65535（Q16 の場合）の範囲の外の値を保存できない。HDRI のビルドは、途中の計算では範囲外の値も持てるが、書き出す前に範囲内に収められる。範囲外の値が必要なときは、EXR のような浮動小数点を持てる形式に書く。

## 外部のプログラム

形式によっては、ImageMagick が外部のプログラムを呼び出す。

Ghostscript（`gs`）は PDF、PostScript、EPS、Adobe Illustrator のファイルを読むときに要る。画像を PDF に書き出すだけなら要らない。入っていないと、読む段階で失敗する。

```console
$ magick scene.png doc.pdf
$ PATH=/usr/local/bin magick identify doc.pdf 2>&1 | sed 's/ -sstdout.*//'
sh: 1: gs: not found
identify: FailedToExecuteCommand `'gs'
```

動画の形式は `ffmpeg` を呼び出して読み書きする。どのプログラムをどの形式に使うかは、設定ファイル `delegates.xml` に書かれている。

文字を描くときは、フォントのファイルが要る。ImageMagick は FreeType でフォントを読み、fontconfig が入っていれば、OS に入っているフォントを名前で探せる。フォントの扱いは[「`-font` / `-pointsize`: フォントを選ぶ」](../draw/fonts.md)で説明する。
