# System requirements

The FFmpeg project officially distributes only source code. For executables, you use your OS's package or a build made by a third party. So "an environment where FFmpeg runs" has two cases: an environment where you can build the source, and one where you can get a prebuilt executable.

## Supported operating systems

You can build the source on Linux, macOS, Windows, and BSD. On Windows, use MinGW-w64 or Microsoft Visual C++. The download page on the official site also points to prebuilt executables for Linux, macOS, and Windows.

## Build requirements

Building from source requires the following.

- A C compiler that supports C11
- GNU Make 3.81 or later. BSD `make` cannot build it
- `nasm` on x86, used to build the fast code written in assembly

`yasm` used to work as the x86 assembler too. Support for `yasm` was dropped in 8.0.

## External libraries

Libraries developed outside FFmpeg, such as libx264, the H.264 encoder, are all disabled by default. You enable them one at a time when you build, with options such as `--enable-libx264`. So even two builds of the same version of `ffmpeg` can offer different encoders, depending on who built them.

You can display the configuration your `ffmpeg` was built with using `-buildconf`.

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

Only `ffplay` needs SDL2, which it uses to open a window and play sound. If you build without SDL2, you get only `ffmpeg` and `ffprobe`.
