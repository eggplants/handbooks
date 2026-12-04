# Installing `ffmpeg`

There are three ways to install it: use your OS's package manager, put a prebuilt executable in place, or build from source. The package manager is the quickest, but the version you get and the external libraries enabled in it depend on the distributor. After installing, check whether you got 9.1, the same version as this book.

## Homebrew

```console
$ brew install ffmpeg
```

This installs all three commands: `ffmpeg`, `ffprobe`, and `ffplay`.

## `apt`

```console
$ sudo apt install ffmpeg
```

Debian and Ubuntu fix the version for each release. Debian 13 installs the 7.1 series, which is older than the version this book covers. If you need a newer version, use a static build, described next, or build from source.

## `winget`

```console
$ winget install Gyan.FFmpeg
```

This installs the Windows executables built by gyan.dev.

## Static builds

The download page on the official site, <https://ffmpeg.org/download.html>, lists executables built by third parties for each OS. They are static builds that include all the libraries they depend on, so you can use one by extracting the archive and placing `ffmpeg`, `ffprobe`, and `ffplay` in a directory on your `PATH`.

## Build from source

When you want to choose the combination of external libraries yourself, build from source. Extract the release archive and run `configure`, `make`, and `make install`, in that order.

```console
$ curl -fsSLO https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz
$ tar xf ffmpeg-9.1.tar.xz
$ cd ffmpeg-9.1
$ ./configure --enable-gpl --enable-libx264 --enable-libopus
$ make -j8
$ sudo make install
```

Before you enable an external library, as in `--enable-libx264`, install its development package (on Debian, `libx264-dev`). `./configure --help` lists the libraries you can enable. libx264 is GPL, so `configure` stops with an error unless you also pass `--enable-gpl`.

## Check the installation

`-version` prints the version and the build configuration.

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

The first line is the version, and the `configuration:` line is the build configuration. If an item such as `--enable-libx264` is listed, you can use that library. The lines below show the versions of the libraries that are included.
