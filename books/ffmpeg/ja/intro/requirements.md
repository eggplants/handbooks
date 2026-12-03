# 動作環境

FFmpeg プロジェクトが公式に配布しているのは、ソースコードだけである。実行ファイルは、OS のパッケージや、第三者がビルドしたものを使う。そのため「FFmpeg が動く環境」は、ソースをビルドできる環境と、ビルド済みの実行ファイルが手に入る環境の二つに分けて考えることになる。

## 対応する OS

ソースは Linux、macOS、Windows、BSD でビルドできる。Windows では MinGW-w64 か Microsoft Visual C++ を使う。ビルド済みの実行ファイルも、Linux、macOS、Windows のものが公式サイトのダウンロードページから案内されている。

## ビルドに必要なもの

ソースからビルドするには、次のものが必要になる。

- C11 に対応した C コンパイラー
- GNU Make 3.81 以降。BSD の `make` ではビルドできない
- x86 では `nasm`。アセンブリで書かれた高速なコードをビルドするために使う

x86 のアセンブラーには、以前は `yasm` も使えた。`yasm` への対応は 8.0 で打ち切られている。

## 外部ライブラリ

H.264 のエンコーダーである libx264 のように、FFmpeg の外で開発されているライブラリは、既定ではどれも無効になっている。ビルドするときに `--enable-libx264` のようなオプションで一つずつ有効にする。そのため、同じバージョンの `ffmpeg` でも、ビルドした人によって使えるエンコーダーが違う。

手元の `ffmpeg` がどの設定でビルドされたかは、`-buildconf` で表示できる。

```console
$ ffmpeg -hide_banner -buildconf

  configuration:
    --prefix=/usr/local
    --enable-gpl
    --enable-version3
    --enable-libx264
    --enable-libx265
    --enable-libvpx
    --enable-libopus
    --enable-libmp3lame
    --enable-libvorbis
    --enable-libass
    --enable-libfreetype
    --enable-libfontconfig
    --enable-libharfbuzz
    --enable-libfribidi
    --enable-libsvtav1
    --enable-libdav1d
    --enable-libaom
    --enable-libwebp
    --enable-libvidstab
    --enable-libzimg
    --enable-gnutls
    --enable-libxml2
    --enable-sdl2
    --disable-doc
    --disable-debug

Exiting with exit code 0
```

`ffplay` だけは窓を開いて音を出すために SDL2 を必要とする。SDL2 がない環境でビルドすると、`ffmpeg` と `ffprobe` だけができる。
