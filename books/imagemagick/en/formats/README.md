# Format-specific settings

Even for the same image, the file size and the quality change with the format you write and its settings. If you change the `-quality` of a JPEG from 30 to 100, the file for the same `scene.png` grows from 2580 bytes to 29575 bytes. The meaning of `-quality` differs by format, and each format has its own `-define` settings.

- JPEG is the standard format for photos. This page covers quality, color subsampling, and the loss from saving again and again ([JPEG](jpeg.md)).
- PNG is a lossless format. This page covers the compression settings and the handling of palettes ([PNG](png.md)).
- WebP and AVIF are newer formats that can sometimes show the same look in a smaller file ([WebP and AVIF](webp-avif.md)).

`magick -list format` shows which formats can be read and written. The list changes with the build and the libraries you installed ([Operating environment](../intro/requirements.md)).
