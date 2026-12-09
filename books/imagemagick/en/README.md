# Introduction

To put a photo from a smartphone on a blog, you have to fix its orientation and size, one photo at a time. You open it in an image editor, rotate it, shrink it, and export it. By the third photo, you notice you are repeating the same steps.

ImageMagick is software that folds this repetition into a single command. It reads the image, fixes its orientation, changes its size, drops the information you do not need, and writes the result, doing each step in the order you list the options on the command line.

```console
$ magick identify phone.jpg
phone.jpg JPEG 200x150 200x150+0+0 8-bit sRGB 7779B 0.000u 0:00.000
$ magick phone.jpg -auto-orient -resize 100x -strip phone-small.jpg
$ magick identify phone-small.jpg
phone-small.jpg JPEG 100x133 100x133+0+0 8-bit sRGB 4350B 0.000u 0:00.000
```

`phone.jpg` is stored with its pixels in landscape, and it carries an orientation tag (the EXIF Orientation) that says "rotate 90 degrees clockwise when displaying". `-auto-orient` rotates the pixels as the tag says, `-resize 100x` sets the width to 100 pixels, and `-strip` removes metadata such as the shooting date and the location. The result is a portrait image of 100×133.

![Fixing images one at a time in an image editor, compared with fixing all of them with a single command](images/before-after.svg)

If you give the command a list of files, it applies the same options to hundreds of images. ImageMagick can do more than shrink and rotate: converting formats, adjusting colors, drawing text and shapes, combining several images, assembling an animated GIF, and detecting the differences between images are all written in the same command-line style.

## Audience

This book assumes you can run commands in a shell and have a rough idea of how PNG and JPEG differ. You do not need to know about color spaces or ICC profiles. Each chapter explains what it needs.

## Version

The explanations and examples in this book are based on ImageMagick 7.1.2-36, released on November 16, 2026. `magick -version` shows the version you have. The examples were run on a build of the official source tarball (`ImageMagick-7.1.2-36.tar.xz`) in an Ubuntu 24.04 Docker image.

```console
$ magick -version
Version: ImageMagick 7.1.2-36 Q16-HDRI x86_64 983df25e4:20261116 https://imagemagick.org
Copyright: (C) 1999 ImageMagick Studio LLC
License: https://imagemagick.org/license/
Features: Cipher DPC HDRI OpenMP(4.5)
Delegates (built-in): bzlib cairo djvu fftw fontconfig freetype heic jbig jng jp2 jpeg jxl lcms lqr lzma openexr pangocairo png raqm raw rsvg tiff webp x xml zlib zstd
Compiler: gcc (13.3)
```

`Q16-HDRI` is a combination of pixel-precision settings, explained in [Operating environment](intro/requirements.md). The `Delegates (built-in)` line lists the image format libraries built in, and its contents differ between environments. We used Ghostscript 10.02.1 to read PDFs, and the DejaVu Sans and IPA Gothic fonts to draw text.

## Conventions

Command lines start with `$` to set them apart from their output. The login name in the examples is `alice`, and the home directory is `/home/alice`. Unless noted otherwise, the examples ran under `/home/alice/work`, which holds the sample images made for this book. [Sample images](appendix/samples.md) in the appendix explains how to make them.

| File | Contents |
|---|---|
| `scene.png` | A 320×200 PNG of a landscape |
| `photo.jpg` | `scene.png` as a JPEG |
| `phone.jpg` | A 200×150 JPEG whose pixels are in landscape and that carries an orientation tag |
| `logo.png` | A 128×128 PNG with a transparent background |
| `icon.svg` | A hand-written SVG |

The processing time at the end of an `identify` line (`0.000u 0:00.000`) changes on every run, so the examples print it as a fixed value, `0.000u 0:00.000`. The images shown on the pages are the results of the commands, saved with `-strip` to remove their metadata.

## Reading this book

[Basic usage](basics/README.md) in Part 1 covers day-to-day operations. Read Part 2 when a result is not what you expected, because it explains why the order of the options changes the result. Part 3 has one chapter for each kind of processing, so you can jump to what you need. Part 4 covers configuration files, resource limits, and using ImageMagick as a library. Part 5 holds worked examples. The appendix has the option categories, a list of the `-compose` operators, notes on migrating from ImageMagick 6, and a guide to reading error messages.
