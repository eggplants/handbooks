# Installing ImageMagick

Choose a method by your OS and the version you want. Whichever method you use, run `magick -version` afterward to check that you have the 7 series and that it handles the formats you need.

## `apt`: Debian and Ubuntu

The version you get from `apt install imagemagick` depends on the distribution release.

| Distribution | `imagemagick` package | `magick` |
|---|---|---|
| Debian 13 | 7.1.1-43 | present |
| Ubuntu 24.04 | 6.9.12-98 | absent |

**On Ubuntu 24.04, `apt install imagemagick` installs ImageMagick 6, and the `magick` command is not available.** You get only the older commands such as `convert` and `identify`. To run the examples in this book that use `magick`, use a distribution release that ships `magick`, or install 7 from the official executables or a source build, both described below.

```console
$ sudo apt install imagemagick ghostscript
$ magick -version | head -n 1
```

`ghostscript` is needed to read PDF and PostScript ([Operating environment](requirements.md)). The Debian package puts settings in `/etc/ImageMagick-7/policy.xml` that forbid reading from external URLs and set memory limits ([`policy.xml`: decide what to allow](../config/policy.md)).

## Homebrew

On macOS, you can use the Homebrew `imagemagick` formula. The official documentation advises also installing Ghostscript if you work with PDFs.

```console
$ brew install imagemagick
$ brew install ghostscript
```

The Homebrew `imagemagick` is 7.1.2-36 at the time of writing (December 2026). We did not run the examples in this book on Homebrew.

## Windows

Besides the official installer, you can install it with a package manager. The packages for the Q16-HDRI build that the official documentation lists are as follows.

```console
> winget install ImageMagick.Q16-HDRI
> scoop install main/imagemagick
> choco install imagemagick
```

The name of an installer, such as `ImageMagick-7.1.2-36-Q16-HDRI-x64-dll.exe` on the release page, contains the pixel precision (`Q8`, `Q16`, or `Q16-HDRI`), the CPU, and `dll` or `static`. We did not run the Windows commands in this book.

## Official executables: AppImage and the portable tarball

On Linux, you can use the AppImage (`ImageMagick-7.1.2-36-x86_64.AppImage`) or the portable tarball from the release page without building anything. Neither bundles every library. Desktop distributions mostly have what is missing, but a minimal Docker image does not, and the program may fail to start.

The AppImage does not bundle fontconfig, FreeType, X11, HarfBuzz, or FriBidi. In a minimal Ubuntu 24.04 image, it did not start until we installed the following. In an environment where FUSE is not available, run it with `APPIMAGE_EXTRACT_AND_RUN=1`.

```console
$ sudo apt install libfontconfig1 libfreetype6 libx11-6 libharfbuzz0b libfribidi0
$ chmod +x ImageMagick-7.1.2-36-x86_64.AppImage
$ APPIMAGE_EXTRACT_AND_RUN=1 ./ImageMagick-7.1.2-36-x86_64.AppImage -version | head -n 1
```

The portable tarball contains just one file, `bin/magick`, after you extract it. In the same image, it did not start because `libgomp1` (the OpenMP library) was missing, and even after we installed that, it could not draw text because there was no fontconfig configuration file.

```console
$ sudo apt install libgomp1 fontconfig fonts-dejavu-core
$ tar xf ImageMagick-7.1.2-36-portable-Q16-HDRI-linux-x64.tar.xz
$ ./ImageMagick-7.1.2-36-portable-Q16-HDRI-linux-x64/bin/magick -version | head -n 1
```

Before we installed `fontconfig`, `Fontconfig error: Cannot load default config file: File not found` appeared, and operations that draw text failed with `unable to read font`.

## Building from source

From the source tarball, you can choose the format libraries you need and build. The examples in this book come from a build on Ubuntu 24.04 with the following steps.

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

`./configure` automatically uses the libraries it finds. `--with-rsvg` (SVG rendering) and `--with-fftw` (Fourier transforms) are disabled by default, so name them if you want them. The summary that `./configure` prints at the end shows which formats were enabled.

The default install location is `/usr/local`. Besides `magick`, `make install` puts the old command names such as `convert`, `identify`, and `mogrify` in place as symbolic links to `magick`. `./configure --help` has an item `--enable-legacy-support` (disabled by default), but the Makefile of 7.1.2-36 does not refer to this setting, and the old command names are always installed.

## Checking the installation

Check the version and the pixel precision on the `Version` line of `magick -version`. Find the formats it handles with `magick -list format`.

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

If the list has no line for the format you want, ImageMagick was built without the library for that format. Install the library you need and build again. Even when the list has a `PDF` line, PDFs cannot be read unless Ghostscript is installed.
