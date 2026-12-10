# WebP and AVIF

WebP and AVIF are newer formats than JPEG and PNG, and they can sometimes show the same look in a smaller file. In this environment both can be read and written.

```console
$ magick -list format | grep -E '^ *(WEBP|AVIF)\*? ' | cut -c1-90
     AVIF  rw+   AV1 Image File Format (1.17.6)
     WEBP* rw+   WebP Image Format (libwebp 1.3.2 [020F])
```

## Compare on the same picture

We write the same picture to JPEG, WebP, and AVIF and line up the size and the closeness to the original (PSNR).

```console
$ magick scene.png -quality 80 cmp80.jpg
$ magick scene.png -quality 80 cmp80.webp
$ magick scene.png -quality 50 cmp50.avif
$ magick scene.png -quality 80 cmp80.avif
$ for f in cmp80.jpg cmp80.webp cmp50.avif cmp80.avif; do printf '%s: %s bytes, PSNR ' $f $(wc -c < $f); magick compare -metric PSNR scene.png $f null: 2>&1 | cut -d' ' -f1; done
cmp80.jpg: 5349 bytes, PSNR 34.4129
cmp80.webp: 2838 bytes, PSNR 35.3059
cmp50.avif: 1464 bytes, PSNR 34.3045
cmp80.avif: 2641 bytes, PSNR 35.4424
```

For this landscape picture, WebP was about half the size of JPEG, and AVIF at quality 50 was smaller still, with a PSNR about the same as JPEG's. These results are the values for this one image and change with the content of the photo. Decide by comparing the size and the look on your own images.

The meaning of the `-quality` value differs by format. Passing the same number does not give the same image quality.

## WebP

WebP has a lossy mode and a lossless mode. `-define webp:lossless=true` makes it lossless.

```console
$ magick scene.png -define webp:lossless=true lossless.webp
$ magick compare -metric AE scene.png lossless.webp null:
0 (0)
$ ls -l lossless.webp cmp80.webp | awk '{print $5, $9}'
2838 cmp80.webp
3630 lossless.webp
```

`compare` printed 0, so the lossless WebP matches the original pixels.

WebP can also hold an alpha channel.

```console
$ magick logo.png -quality 80 logo.webp
$ magick identify -format '%f: opaque=%[opaque]\n' logo.webp
logo.webp: opaque=False
```

You pass other settings with `-define webp:`. They include `webp:method` (0 to 6; the larger, the slower and the smaller), `webp:target-size` (a target for the file size), and `webp:alpha-quality`.

## AVIF

AVIF is a still-image format that uses AV1, a video compression, and for the same look it often gets smaller still. Writing takes longer than JPEG or WebP. You can set the speed with `-define heic:speed=`. On a larger image, we compare a fast setting and a slow one.

```console
$ magick scene.png -resize 400% big.png
$ magick big.png -quality 50 -define heic:speed=9 fast.avif
$ magick big.png -quality 50 -define heic:speed=0 slow.avif
$ ls -l fast.avif slow.avif | awk '{print $5, $9}'
5593 fast.avif
2652 slow.avif
```

The larger the number, the faster; the smaller the number, the slower and the smaller the file. For this 1280×800 image, `speed=9` took about 0.04 seconds and `speed=0` took about 9 seconds of CPU time (values measured once each in this environment). The file sizes differed by nearly a factor of two.

HEIC, which uses the same container as AVIF, is not covered here because the file it wrote was empty in this environment.
