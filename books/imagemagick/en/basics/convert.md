# `magick`: convert formats

Say you want to turn a PNG on your machine into a JPEG to put on the web. It is enough to give `magick` the input and output file names, one after the other.

```console
$ magick scene.png scene.jpg
$ magick identify scene.png scene.jpg
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
scene.jpg JPEG 320x200 320x200+0+0 8-bit sRGB 11476B 0.000u 0:00.000
```

The output format is decided by the extension of the file name. You gave the name `scene.jpg`, so it was written as a JPEG. This picture has many flat areas of a single color, so the PNG at 6394 bytes is smaller than the JPEG at 11476 bytes. Which one comes out smaller depends on the nature of the format and the content of the picture.

## Naming the format explicitly

When you want to write in a format other than the one the extension suggests, or write to standard output instead of a file, put `FORMAT:` before the file name.

```console
$ magick scene.png jpg:- | file -
/dev/stdin: JPEG image data, JFIF standard 1.01, aspect ratio, density 1x1, segment length 16, baseline, precision 8, 320x200, components 3
$ magick scene.png jpg:scene.dat
$ magick identify scene.dat
scene.dat JPEG 320x200 320x200+0+0 8-bit sRGB 11476B 0.000u 0:00.000
```

`-` stands for standard input and standard output. `jpg:-` tells it to write to standard output as a JPEG, and `file -` identified the contents as JPEG. `jpg:scene.dat` writes a JPEG regardless of the extension. [Input and output file names](../cli/filenames.md) covers the format prefix and `-` in detail.

If you do not specify it and the input is not a JPEG, a JPEG is written at quality 92 (for a JPEG input, the estimated quality of the input is used; see [JPEG](../formats/jpeg.md)). Change it with `-quality`: the larger the number, the better the quality, and the larger the file.

```console
$ for q in 30 60 90; do magick scene.png -quality $q q$q.jpg; done
$ ls -l q30.jpg q60.jpg q90.jpg | awk '{print $5, $9}'
2580 q30.jpg
3874 q60.jpg
10383 q90.jpg
```

The meaning of `-quality` differs by format. [Format-specific settings](../formats/README.md) explains it for JPEG, PNG, WebP, and AVIF.

## Converting a transparent image to JPEG

**If you convert a PNG with transparent areas to a JPEG, the areas that were transparent turn black.** A JPEG cannot hold transparency, so `magick` writes the color that was under the transparency as it is (black in `logo.png`).

```console
$ magick logo.png logo.jpg
$ magick logo.jpg -format '%[pixel:p{0,0}]\n' info:
srgb(0,0,0)
```

The top-left pixel is `srgb(0,0,0)`, black. When you want to place the image on a white background, decide the background color first and then remove the transparency.

```console
$ magick logo.png -background white -alpha remove -alpha off logo-white.jpg
$ magick logo-white.jpg -format '%[pixel:p{0,0}]\n' info:
srgb(255,255,255)
```

`-alpha remove` fills the transparent areas with the background color. `-alpha off` removes the alpha channel itself; we added it because it is the standard way to write this, and it has been since ImageMagick 6. The order and the reason are in [`-alpha` / `-background` / `-flatten`: handle transparency](../color/alpha.md).

## Overwriting needs no confirmation

**Even if the output file already exists, `magick` overwrites it without asking.** It also does not stop you from naming the same file as input and output by mistake.

```console
$ magick scene.png a.png
$ magick logo.png a.png
$ magick identify a.png
a.png PNG 128x128 128x128+0+0 8-bit sRGB 1815B 0.000u 0:00.000
```

With the second command, `a.png` became the logo instead of the landscape. When you want to keep the original image, write to a different name or a different directory.

## Relation to `convert`

The `convert scene.png scene.jpg` that appears in articles written for ImageMagick 6 means the same as `magick scene.png scene.jpg`. In 7, running `convert` prints a warning ([What ImageMagick is](../intro/what-is-imagemagick.md)).
