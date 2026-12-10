# ImageMagick の導入

入れる方法は OS と、欲しいバージョンで選ぶ。どの方法でも、入れたあとは `magick -version` で、7 の系列であることと、必要な形式を扱えることを確かめる。

## `apt`: Debian と Ubuntu

`apt install imagemagick` で入るバージョンはディストリビューションの版によって違う。

| ディストリビューション | `imagemagick` パッケージ | `magick` |
|---|---|---|
| Debian 13 | 7.1.1-43 | ある |
| Ubuntu 24.04 | 6.9.12-98 | ない |

**Ubuntu 24.04 で `apt install imagemagick` すると、ImageMagick 6 が入り、`magick` コマンドは使えない。** 入るのは `convert` や `identify` といった旧来のコマンドだけである。本書の `magick` を使った例を動かすには、`magick` が入るディストリビューションの版を使うか、後述の公式の実行ファイルかソースのビルドで 7 を入れる。

```console
$ sudo apt install imagemagick ghostscript
$ magick -version | head -n 1
```

`ghostscript` は PDF や PostScript を読むときに要る（[「動作環境」](requirements.md)）。Debian のパッケージは `/etc/ImageMagick-7/policy.xml` に、外部の URL の読み込みを禁止する設定やメモリの上限を置いている（[「`policy.xml`: 何を許すかを決める」](../config/policy.md)）。

## Homebrew

macOS では Homebrew の `imagemagick` が使える。公式のドキュメントは PDF を扱うなら Ghostscript も入れるよう案内している。

```console
$ brew install imagemagick
$ brew install ghostscript
```

Homebrew の `imagemagick` は本書の執筆時点（2026 年 12 月）で 7.1.2-36 である。本書の実行例を Homebrew 上では動かしていない。

## Windows

公式のインストーラーのほか、パッケージマネージャーで入れられる。公式のドキュメントが案内する Q16-HDRI 版のパッケージは、次のとおりである。

```console
> winget install ImageMagick.Q16-HDRI
> scoop install main/imagemagick
> choco install imagemagick
```

インストーラーはリリースページの `ImageMagick-7.1.2-36-Q16-HDRI-x64-dll.exe` のように、画素の精度（`Q8`、`Q16`、`Q16-HDRI`）と CPU、`dll` か `static` かが名前に入っている。本書の Windows のコマンドは動かしていない。

## 公式の実行ファイル: AppImage と portable の tarball

Linux ではリリースページの AppImage（`ImageMagick-7.1.2-36-x86_64.AppImage`）か portable の tarball を、ビルドせずに使える。どちらもすべてのライブラリを同梱しているわけではない。デスクトップ向けのディストリビューションなら入っているものがほとんどだが、最小の Docker イメージでは足りず、起動しないことがある。

AppImage は fontconfig、FreeType、X11、HarfBuzz、FriBidi を同梱しない。Ubuntu 24.04 の最小のイメージでは、次を入れるまで起動しなかった。FUSE が使えない環境では、`APPIMAGE_EXTRACT_AND_RUN=1` を付けて実行する。

```console
$ sudo apt install libfontconfig1 libfreetype6 libx11-6 libharfbuzz0b libfribidi0
$ chmod +x ImageMagick-7.1.2-36-x86_64.AppImage
$ APPIMAGE_EXTRACT_AND_RUN=1 ./ImageMagick-7.1.2-36-x86_64.AppImage -version | head -n 1
```

portable の tarball は、展開すると `bin/magick` が一つだけ入っている。同じイメージでは `libgomp1`（OpenMP のライブラリ）がなくて起動せず、入れたあとも、fontconfig の設定ファイルがないので文字を描けなかった。

```console
$ sudo apt install libgomp1 fontconfig fonts-dejavu-core
$ tar xf ImageMagick-7.1.2-36-portable-Q16-HDRI-linux-x64.tar.xz
$ ./ImageMagick-7.1.2-36-portable-Q16-HDRI-linux-x64/bin/magick -version | head -n 1
```

`fontconfig` を入れる前は、`Fontconfig error: Cannot load default config file: File not found` が出て、文字を描く操作が `unable to read font` で失敗した。

## ソースからビルドする

ソースの tarball から、必要な形式のライブラリを選んでビルドできる。本書の実行例は次の手順で Ubuntu 24.04 の上にビルドしたものである。

```console
$ sudo apt install build-essential pkg-config ghostscript fontconfig \
    fonts-dejavu-core fonts-ipafont-gothic libgomp1 \
    libjpeg-dev libpng-dev libtiff-dev libwebp-dev libfreetype-dev libfontconfig-dev \
    liblcms2-dev liblzma-dev libxml2-dev zlib1g-dev libbz2-dev libzstd-dev \
    libheif-dev libjxl-dev libraw-dev libopenexr-dev libopenjp2-7-dev \
    librsvg2-dev libpango1.0-dev libraqm-dev liblqr-1-0-dev libdjvulibre-dev \
    libjbig-dev libfftw3-dev
$ tar xf ImageMagick-7.1.2-36.tar.xz
$ cd ImageMagick-7.1.2-36
$ ./configure --with-rsvg --with-fftw
$ make -j"$(nproc)"
$ sudo make install
$ sudo ldconfig
```

`./configure` は、見つかったライブラリを自動で使う。`--with-rsvg`（SVG の描画）と `--with-fftw`（フーリエ変換）は既定では無効なので、使うなら明示する。`./configure` が最後に出す一覧で、どの形式が有効になったかを確かめられる。

インストール先の既定は `/usr/local` である。`make install` は、`magick` のほかに、`convert`、`identify`、`mogrify` などの旧名のコマンドを `magick` へのシンボリックリンクとして置く。`./configure --help` には `--enable-legacy-support`（既定は無効）という項目があるが、7.1.2-36 の Makefile はこの設定を参照しておらず、旧名のコマンドは常に入る。

## 入ったことを確かめる

`magick -version` の `Version` の行で、バージョンと画素の精度を確かめる。扱える形式は `magick -list format` で調べる。

```console
$ magick -version | head -n 1
Version: ImageMagick 7.1.2-36 Q16-HDRI x86_64 983df25e4:20261116 https://imagemagick.org
$ magick -list format | grep -E '^ +(PNG|JPEG|WEBP|AVIF|JXL|PDF|SVG)\*? '
     AVIF  rw+   AV1 Image File Format (1.17.6)
     JPEG* rw-   Joint Photographic Experts Group JFIF format (libjpeg-turbo 2.1.5)
      JXL* rw+   JPEG XL (ISO/IEC 18181) (libjxl 0.7.0)
      PDF  rw+   Portable Document Format
      PNG* rw-   Portable Network Graphics (libpng 1.6.43)
      SVG  rw+   Scalable Vector Graphics (RSVG 2.58.0)
     WEBP* rw+   WebP Image Format (libwebp 1.3.2 [020F])
```

使いたい形式の行がなければ、ImageMagick がその形式のライブラリなしでビルドされている。必要なライブラリを入れて、ビルドし直す。`PDF` の行があっても、Ghostscript が入っていなければ、PDF は読めない。
