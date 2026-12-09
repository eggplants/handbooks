# Option order: settings and operations

If you write `-resize 50%` before the input file, `magick` stops with an error.

```console
$ magick -resize 50% scene.png half.png
magick: no images found for operation `-resize' at CLI arg 1 @ error/operation.c/CLIOption/5488.
```

In articles for ImageMagick 6, you often see examples that write options before the input file. In 7, ImageMagick executes an option at the position where you write it, against the state at that moment. Before anything is read there is no image yet, so `-resize` has nothing to work on.

## Operations: process the images in the current list

An option that processes images, such as `-resize` or `-blur`, is called an operation. An operation runs once, at the point where you write it, on every image that is in the image list at that time.

```console
$ magick scene.png logo.png -resize 50% -format '%f %wx%h\n' info:
scene.png 160x100
logo.png 64x64
$ magick scene.png -resize 50% logo.png -format '%f %wx%h\n' info:
scene.png 160x100
logo.png 128x128
```

The first command reads two images and then shrinks them, so both become half size. The second shrinks only `scene.png` and then reads `logo.png`, so `logo.png` stays at 128×128.

## Settings: change the values that later reading and operations use

An option that changes a value that later processing refers to, such as `-size`, `-fill`, `-background`, `-gravity`, or `-quality`, is called a setting. A setting stays in effect until you change it to another value, and it does not affect processing that has already run.

```console
$ magick -size 20x10 xc:red before.png
$ magick xc:red -size 20x10 after.png
$ magick identify -format '%f %wx%h\n' before.png after.png
before.png 20x10
after.png 1x1
```

`xc:red` is an image that you read after deciding its size with `-size`. The first command, which wrote `-size` first, gives 20×10. The second, which wrote it later, had already finished reading `xc:red` before `-size` took effect, so the image stayed at the default 1×1.

The same is true when an operation refers to a setting. `-extent` paints the margin with the color of `-background`.

```console
$ magick logo.png -background '#ffd23f' -extent 160x160 e1.png
$ magick logo.png -extent 160x160 -background '#ffd23f' e2.png
$ magick e1.png -format '%[pixel:p{0,0}]\n' info:
srgb(255,210,63)
$ magick e2.png -format '%[pixel:p{0,0}]\n' info:
srgb(255,255,255)
```

The top-left pixel is yellow, `srgb(255,210,63)`, in the first and white in the second. In the second, the `-background` in effect when `-extent` ran was still the default white.

## The order of operations changes the result

The order of operations also changes the result. As in the example at the start of [How the command line works](README.md), swapping `-resize` and `-crop` changes the size of the image. When you are unsure about the order, add the operations one at a time and check the result each time.

## Options that are neither settings nor operations

`magick -help` divides the options into six groups. The counts come from counting the `magick -help` output of 7.1.2-36.

| Group | Count | Role | Examples |
|---|---|---|---|
| Image Settings | 89 | Settings. They change the defaults for later reading, operations, and writing | `-size`, `-fill`, `-gravity`, `-quality` |
| Image Operators | 136 | Operations. They process the images in the current list one at a time | `-resize`, `-blur`, `-rotate` |
| Image Channel Operators | 2 | They extract or swap channels | `-separate`, `-channel-fx` |
| Image Sequence Operators | 23 | Operations that work on the list as a whole | `-append`, `-flatten`, `-layers`, `-crop`, `-write` |
| Image Stack Operators | 6 | They change the order or contents of the list | `-clone`, `-delete`, `-swap` |
| Miscellaneous Options | 7 | Options that do not handle images | `-version`, `-list`, `-debug` |

The classification is a clue for predicting behavior. Operations that can change the number or contents of the list, such as `-crop` and `-write`, are in `Image Sequence Operators`. The classification of all the options is in [Option categories](../appendix/options.md).

## `-` and `+`: pairs with opposite effects

Many options, like `-adjoin` and `+adjoin`, have opposite effects depending on whether the leading symbol is `-` or `+`.

| Option | `-` | `+` |
|---|---|---|
| `-adjoin` | Writes several images to one file (the default) | Writes each image to a separate file |
| `-append` | Lines them up vertically | Lines them up horizontally |
| `-repage` | Specifies a geometry | Erases the page geometry |
| `-clone` | Duplicates the specified image | Duplicates the last image |

The meaning of `+` is decided option by option, and it is not always "turn it off". The pairs in the table are the ones this book uses.
