# `ffmpeg` の導入

導入の方法は OS のパッケージマネージャーを使う、ビルド済みの実行ファイルを置く、ソースからビルドする、の三つに分かれる。手早いのはパッケージマネージャーだが、入るバージョンと、有効になっている外部ライブラリは配布元によって違う。本書と同じ 9.1 が入るかどうかを、入れたあとに確かめておく。

## Homebrew

```console
$ brew install ffmpeg
```

`ffmpeg`、`ffprobe`、`ffplay` の三つが入る。

## `apt`

```console
$ sudo apt install ffmpeg
```

Debian と Ubuntu では、リリースごとにバージョンが固定されている。Debian 13 で入るのは 7.1 系で、本書の対象より古い。新しいバージョンが必要なら、次の静的ビルドか、ソースからのビルドを使う。

## `winget`

```console
$ winget install Gyan.FFmpeg
```

gyan.dev がビルドした Windows 用の実行ファイルが入る。

## 静的ビルド

公式サイトのダウンロードページ <https://ffmpeg.org/download.html> は、第三者がビルドした実行ファイルを OS ごとに案内している。依存するライブラリをすべて含めた静的ビルドなので、アーカイブを展開して `ffmpeg`、`ffprobe`、`ffplay` を `PATH` の通ったディレクトリに置けば使える。

## ソースからビルドする

外部ライブラリの組み合わせを自分で決めたいときは、ソースからビルドする。リリースのアーカイブを展開し、`configure`、`make`、`make install` の順に実行する。

```console
$ curl -fsSLO https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz
$ tar xf ffmpeg-9.1.tar.xz
$ cd ffmpeg-9.1
$ ./configure --enable-gpl --enable-libx264 --enable-libopus
$ make -j8
$ sudo make install
```

`--enable-libx264` のように有効にする外部ライブラリは、先に開発用のパッケージ（Debian なら `libx264-dev`）を入れておく。`./configure --help` で、有効にできるライブラリの一覧が表示される。libx264 は GPL なので、`--enable-gpl` を一緒に付けないと `configure` がエラーで止まる。

## 入ったことを確かめる

`-version` でバージョンとビルドの設定が表示される。

```console
$ ffmpeg -version
ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers
built with gcc 14 (Debian 14.2.0-19)
configuration: --prefix=/usr/local --enable-gpl --enable-version3 --enable-libx264 --enable-libx265 --enable-libvpx --enable-libopus --enable-libmp3lame --enable-libvorbis --enable-libass --enable-libfreetype --enable-libfontconfig --enable-libharfbuzz --enable-libfribidi --enable-libsvtav1 --enable-libdav1d --enable-libaom --enable-libwebp --enable-libvidstab --enable-libzimg --enable-gnutls --enable-libxml2 --enable-sdl2 --disable-doc --disable-debug
libavutil      61. 19.100 / 61. 19.100
libavcodec     63. 24.100 / 63. 24.100
libavformat    63. 16.100 / 63. 16.100
libavdevice    63.  5.100 / 63.  5.100
libavfilter    12.  8.100 / 12.  8.100
libswscale     10.  5.100 / 10.  5.100
libswresample   7.  6.100 /  7.  6.100

Exiting with exit code 0
```

一行目がバージョン、`configuration:` の行がビルドの設定である。`--enable-libx264` のような項目が並んでいれば、そのライブラリを使える。その下の行は含まれているライブラリのバージョンを示す。
