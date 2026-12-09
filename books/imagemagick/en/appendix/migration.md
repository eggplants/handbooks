# Migrating from ImageMagick 6

You want to run a script written for ImageMagick 6 on 7. In most cases it works just by changing the leading `convert` to `magick`. There are, however, a few specifications whose results or behavior change in 7. This appendix goes through the changes listed in the official documentation that we confirmed by running them.

What we compared were the `imagemagick` package of Ubuntu 24.04 (6.9.12-98 Q16) and the 7.1.2-36 (Q16-HDRI) of this book. The results for 6 were obtained by running in a separate container and are shown in `text` blocks. The results for 7 are output from the same environment as the earlier examples.

## Command names

6 has no `magick`, and the commands are split by purpose. In 7, everything is unified under `magick`.

| 6 | 7 |
|---|---|
| `convert INPUT OUTPUT` | `magick INPUT OUTPUT` |
| `identify IMAGE` | `magick identify IMAGE` |
| `mogrify OPTIONS IMAGE` | `magick mogrify OPTIONS IMAGE` |
| `composite TOP-IMAGE BOTTOM-IMAGE OUTPUT` | `magick composite TOP-IMAGE BOTTOM-IMAGE OUTPUT` |
| `montage IMAGE… OUTPUT` | `magick montage IMAGE… OUTPUT` |
| `compare IMAGE IMAGE DIFFERENCE-IMAGE` | `magick compare IMAGE IMAGE DIFFERENCE-IMAGE` |

In the container with 6, checking which commands exist gave the following. Only `magick` is missing.

```text
$ which convert identify mogrify composite montage compare magick
/usr/bin/convert
/usr/bin/identify
/usr/bin/mogrify
/usr/bin/composite
/usr/bin/montage
/usr/bin/compare
```

The old command names remain in 7 as well, but `convert` prints a warning. In new scripts, use `magick` ([What ImageMagick is](../intro/what-is-imagemagick.md)).

## Options cannot be written before the image

With `convert` in 6, you could shrink an image even when you wrote the option before the input file.

```text
$ convert -resize 50% scene.png out.png
$ identify out.png
out.png PNG 160x100 160x100+0+0 8-bit sRGB 7453B 0.000u 0:00.000
```

In 7, ImageMagick executes an option against the state at the position where you wrote it. Before reading there is no image yet, so it is an error.

```console
$ magick -resize 50% scene.png out.png
magick: no images found for operation `-resize' at CLI arg 1 @ error/operation.c/CLIOption/5488.
$ magick scene.png -resize 50% out.png
```

Move operation options to after the image is read. The reason is explained in [Option order: settings and operations](../cli/order.md).

## `compare -metric AE` is not a pixel count

In 6, `AE` returned the number of pixels that differ. The result of drawing a red square of 41×31 = 1271 pixels on the landscape image and comparing is as follows.

```text
$ compare -metric AE scene.png edited.png null:
1271
$ compare -metric RMSE scene.png edited.png null:
6476.23 (0.0988209)
```

When you make the same comparison with 7.1.2-36, `AE` returns not the pixel count but a value that totals the size of the differences. You count pixels with `PDC`.

```console
$ magick scene.png -fill red -draw 'rectangle 100,60 140,90' edited.png
$ magick compare -metric AE scene.png edited.png null:
861.804 (0.0134657)
$ magick compare -metric PDC scene.png edited.png null:
1271 (0.0198594)
$ magick compare -metric RMSE scene.png edited.png null:
6476.23 (0.0988209)
```

`PDC` is 1271, which matches the `AE` of 6. `RMSE` gave the same value, 6476.23 (0.0988209), in both 6 and 7 in this example. The details of `compare` are in [`magick compare`: measure the difference between images](../meta/compare.md).

## `-evaluate` also applies to alpha

According to the official documentation, in 7 alpha was added to the default targets of operations (in 6 it was only red, green, and blue). When we applied `-evaluate multiply 0.5` in 6 to `logo.png`, which has transparency, only the colors were halved and the alpha stayed at 1.

```text
$ convert logo.png -evaluate multiply 0.5 half.png
$ convert half.png -format '%[pixel:p{64,64}]\n' info:
srgba(31,61,110,1)
```

In 7.1.2-36, the alpha is halved too.

```console
$ magick logo.png -format 'original: %[pixel:p{64,64}]\n' info:
original: srgba(63,123,220,1)
$ magick logo.png -evaluate multiply 0.5 half.png
$ magick half.png -format 'no -channel: %[pixel:p{64,64}]\n' info:
no -channel: srgba(32,62,110,0.501961)
$ magick logo.png -channel RGB -evaluate multiply 0.5 +channel rgb-only.png
$ magick rgb-only.png -format '-channel RGB: %[pixel:p{64,64}]\n' info:
-channel RGB: srgba(32,62,110,1)
```

When you want to apply it to the colors only, narrow the target with `-channel RGB` and restore it afterward with `+channel` ([`-channel` / `-evaluate` / `-fx`: channels and expressions](../adjust/channels.md)). With `-negate` and `-gamma` on the same image, the alpha did not change in either 6 or 7.

## Options whose names changed

The `-matte` and `+matte` of 6 still work in 7, but a warning appears.

```console
$ magick scene.png -matte matte.png
magick: option has been replaced '-matte', use "-alpha Set" at CLI arg 2 @ warning/operation.c/CLISimpleOperatorImage/2826.
$ magick identify -format '%[type]\n' matte.png
TrueColorAlpha
```

As the warning says, rewrite `-matte` as `-alpha Set` and `+matte` as `-alpha Off`.

## The range of values widened

The default build of 7 has HDRI enabled. Even if a pixel value goes beyond the range of 0 to 1, it is kept in the intermediate calculation. In the Q16 of 6, a value beyond the range is clamped to 1 on the spot.

```text
$ convert xc:gray50 -evaluate multiply 3 -format '%[fx:r]\n' info:
1
```

```console
$ magick xc:gray50 -evaluate multiply 3 -format '%[fx:r]\n' info:
1.49412
```

In 7, the value 1.49412, which exceeds 1, remained. It is clamped to 1 when written to a PNG. You can tell whether a build is HDRI from `Q16-HDRI` in `magick -version`. Depending on the package, some builds of 7 have HDRI disabled.

## Other changes the official documentation lists

The following changes are in the official documentation (Porting to ImageMagick Version 7), and this book has not verified them by running anything.

- An image can have a read mask and a write mask (`-read-mask`, `-write-mask`). For compatibility, `-mask` can also be used.
- Curly braces `{` `}` can save and restore the settings of an image. For the image list, the parentheses `\(` `\)` do the same job.
- The upper limit on the number of characters on the command line grew from 4096 to 131072.
- `Magick-config` and `Wand-config` are gone. Use `MagickCore-config` and `MagickWand-config` instead.
- The headers of the C API changed from `magick/` and `wand/` to `MagickCore/` and `MagickWand/`. The Magick++ API has not changed from 6 ([Magick++: use it from C++](../api/magickpp.md)).
- A gray image now needs only one channel, and processing got faster.

## Migration steps

1. Replace the `convert`, `identify`, `mogrify`, `composite`, `montage`, and `compare` in your scripts with `magick`, `magick identify`, and so on.
2. Move operation options that come before the input to after the input.
3. If you were counting pixels with `compare -metric AE`, switch to `PDC`.
4. If you apply `-evaluate` or similar to an image with alpha, narrow the target with `-channel RGB`.
5. Process the same input with 6 and 7, and compare the outputs with `compare -metric RMSE`. You can check differences you cannot see by eye with numbers.
