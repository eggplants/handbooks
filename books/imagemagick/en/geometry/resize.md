# `-filter` / `-thumbnail` / `-sample`: choose the quality and speed of shrinking

There are other operations for shrinking an image besides `-resize`, and they differ in the quality and speed of the result and in how they handle metadata.

| Operation | How it shrinks | When to use it |
|---|---|---|
| `-resize` | Interpolates with a filter. High quality | Ordinary shrinking and enlarging |
| `-thumbnail` | When shrinking a lot, it first drops pixels and then, unless you give `-filter`, finishes with `LanczosSharp` (not the default of `-resize`). It discards metadata such as EXIF | Large numbers of thumbnails |
| `-sample` | Drops or repeats pixels. No new colors appear | Enlarging pixel art, or when speed is the priority |
| `-scale` | Averages blocks of pixels (the same result as the `Box` filter). It ignores `-filter` | Fast shrinking, and enlarging by integer factors |
| `-adaptive-resize` | Interpolates with a data-dependent triangulation. The official documentation says `-filter` selects another method, but in 7.1.2-36 adding it did not change the result | Shrinking when you want to keep outlines |

## `-filter`: decide how to interpolate

`-resize` computes the value of each new pixel from the pixels around it. The filter is how it weights that calculation. You choose which one to use with `-filter`.

```console
$ magick -list filter | tr '\n' ' '
Bartlett Blackman Bohman Box Catrom Cosine Cubic Gaussian Hamming Hann Hermite Jinc Kaiser Lagrange Lanczos Lanczos2 Lanczos2Sharp LanczosRadius LanczosSharp MagicKernelSharp2013 MagicKernelSharp2021 Mitchell Parzen Point Quadratic Robidoux RobidouxSharp Sinc SincFast Spline CubicSpline Triangle Welch
```

The main filters are `Lanczos`, `Mitchell`, `Catrom`, `Triangle`, `Box`, and `Point`. A `-resize` with no `-filter` uses `Mitchell` when enlarging or for images that have an alpha channel or a palette, and `Lanczos` for all other shrinking (a branch in the source of `ResizeImage`).

`-filter` is a setting, so write it before `-resize`. Crop out a part with a fence of fine lines, shrink it by half with `Point` (which takes the nearest pixel) and with `Lanczos`, then enlarge both four times to make them easier to see, and line them up.

```console
$ magick scene.png -crop 60x40+112+138 +repage fence.png
$ magick fence.png -filter Point -resize 50% -sample 400% point.png
$ magick fence.png -filter Lanczos -resize 50% -sample 400% lanczos.png
$ magick point.png lanczos.png +append filters.png
```

![The fence part shrunk by half and enlarged four times. On the left, in Point, the lines of the fence almost disappear; on the right, in Lanczos, the lines remain](../images/filters.png)

## `-thumbnail`: shrink quickly, discarding metadata

`-thumbnail` removes comments and profiles such as EXIF from the result. A thumbnail does not need shooting information, so the file also gets smaller.

```console
$ magick phone.jpg -resize 50% resized.jpg
$ magick phone.jpg -thumbnail 50% thumb.jpg
$ magick identify -verbose resized.jpg | grep -c 'exif:'
19
$ magick identify -verbose thumb.jpg | grep -c 'exif:' || true
0
$ ls -l resized.jpg thumb.jpg | awk '{print $5, $9}'
3558 resized.jpg
3138 thumb.jpg
```

The result of `-resize` keeps the `exif:` lines, and the result of `-thumbnail` does not.

**`-thumbnail` also discards the EXIF orientation.** Unless you fix the orientation first with `-auto-orient`, photos from a smartphone stay lying on their side ([EXIF and orientation](../meta/exif.md)).

## `-sample`: enlarge without interpolation

When you enlarge pixel art, interpolation blurs the outlines. `-sample` repeats the original pixels as they are, so the boundaries stay crisp.

```console
$ magick logo.png -resize 16x16 tiny.png
$ magick tiny.png -sample 800% sample.png
$ magick tiny.png -resize 800% resize.png
$ magick sample.png resize.png +append compare-sample.png
```

![The logo shrunk to 16×16 and enlarged to 800%. On the left, with -sample, the pixels are blocky; on the right, with -resize, the outline is smoothly blurred](../images/compare-sample.png)

## Shrinking while keeping the brightness

By default, `-resize` averages the pixel values as they are. The values are stored with a gamma curve applied, so shrinking a fine pattern of light and dark makes the whole thing darker. Check it by shrinking a black pixel and a white pixel into one.

```console
$ magick -size 1x1 xc:black -size 1x1 xc:white +append bw.png
$ magick bw.png -filter Box -resize '1x1!' -format '%[pixel:p{0,0}]\n' info:
gray(50%)
$ magick bw.png -colorspace RGB -filter Box -resize '1x1!' -colorspace sRGB -format '%[pixel:p{0,0}]\n' info:
srgb(73.5357%,73.5357%,73.5357%)
```

The first gives a value halfway between black and white, a 50% gray. The second converts to a linear color space, shrinks, and converts back, and it gives a 73.5% gray, which is the average taken as light intensity. In ImageMagick 7, `-colorspace RGB` stands for linear RGB, and sRGB, which has a gamma, is written `sRGB`. When fine stripes or text look different in brightness after shrinking, shrink in a linear space.

## `-liquid-rescale`: change the aspect ratio to fit the content

`-liquid-rescale` removes the inconspicuous parts of the image first and changes the aspect ratio. It can keep conspicuous things such as people and buildings without distorting them much.

```console
$ magick scene.png -liquid-rescale '60x100%!' liquid.png
$ magick identify liquid.png
liquid.png PNG 192x200 192x200+0+0 8-bit sRGB 5980B 0.000u 0:00.000
```

![The landscape at 60% of its width. The shapes of the house and the tree barely change, and the empty sky and hills are narrowed](../images/liquid.png)

This operation needs a build that includes `liblqr`. It does not work unless `lqr` is in the `Delegates (built-in)` line of `magick -version`.
