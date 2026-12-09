# `-format`: extract information with percent escapes

You want to print the shooting date and the model name of a photo on one line, along with the width and height of the image. If you give `-format` a string containing specifiers that start with `%` (percent escapes), they are replaced with information about the image.

```console
$ magick phone.jpg -format 'file=%f base=%t ext=%e format=%m size=%wx%h bytes=%b depth=%z quality=%Q colors=%k\n' info:
file=phone.jpg base=phone ext=jpg format=JPEG size=200x150 bytes=7779B depth=8 quality=92 colors=3040
```

`info:` is an output target that writes the string composed by `-format` to standard output, without writing an image. To do the same with `identify`, write `magick identify -format '…' phone.jpg`. No newline is added to the end of the output, so write `\n`.

## Commonly used specifiers

| Specifier | Contents |
|---|---|
| `%f` | File name (`phone.jpg`) |
| `%t` | File name without the extension (`phone`) |
| `%e` | Extension (`jpg`) |
| `%m` | Format (`JPEG`) |
| `%w`, `%h` | Width and height |
| `%G` | Width and height in the form `200x150` |
| `%g` | Page geometry (`200x150+0+0`) |
| `%b` | File size (`7779B`) |
| `%z` | Bit depth |
| `%Q` | Quality of JPEG and similar formats |
| `%k` | Number of colors in the image |
| `%n` | Number of images in the list |
| `%p` | Position in the list (from 0) |
| `%A` | State of the alpha channel (`Blend` or `Undefined`) |
| `%#` | Hash value (SHA-256) computed from the pixel contents |
| `%%` | `%` itself |

## `%[ ]`: specify by name

What does not fit in one character after `%` is written as `%[NAME]`.

```console
$ magick phone.jpg -format '%[colorspace] %[type] %[orientation] %[exif:Model] %[pixel:p{10,10}] %[fx:w*h]\n' info:
sRGB TrueColor RightTop Acme Phone 3 srgb(88,162,223) 30000
```

| Specifier | Contents |
|---|---|
| `%[colorspace]` | Color space |
| `%[type]` | Image type (for example `TrueColor`, `Grayscale`, or `PaletteAlpha`) |
| `%[orientation]` | EXIF orientation |
| `%[exif:Model]` | An EXIF tag. Write the tag name after `exif:` |
| `%[pixel:p{10,10}]` | Color of the pixel at coordinates (10,10) |
| `%[fx:w*h]` | Result of an `-fx` expression. In this example, width × height |
| `%[mean]`, `%[min]`, `%[max]` | Mean, minimum, and maximum of the pixel values |
| `%[filename:NAME]` | The value set with `-set filename:NAME` |

**The scale of pixel-value statistics changes with the precision of the ImageMagick build.** In Q16, they come back as values from 0 to 65535. When you want a value normalized to 0 to 1, use `%[fx:mean]`.

```console
$ magick phone.jpg -format '%[mean] %[fx:mean]\n' info:
41912.6 0.639545
```

## Where you can use them

Other places besides `-format` also interpret percent escapes.

`-print` writes a string to standard output for the image at that point on the command line. Use it when you want to check before writing the output.

```console
$ magick scene.png -resize 50% -print '%f: %wx%h\n' half.png
scene.png: 160x100
```

`-annotate` and `label:`, which draw text, replace the `%` in the string you give them by the same rules.

```console
$ magick scene.png -gravity SouthEast -fill white -undercolor '#00000080' -pointsize 14 -annotate +4+4 ' %f %wx%h ' labeled.png
```

![The landscape image with "scene.png 320x200" drawn at the bottom right](../images/labeled.png)

You can also use them in output file names. The method with `%[filename:NAME]` was explained in [Input and output file names](filenames.md).

You can also use them in the value when you attach a property to an image with `-set`.

```console
$ magick scene.png -set comment 'resized from %wx%h' -resize 50% -format '%[comment]\n' info:
resized from 320x200
```

`-set comment` records the width and height from before `-resize` ran. In this way, percent escapes are evaluated on the spot.
