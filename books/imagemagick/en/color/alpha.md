# `-alpha` / `-background` / `-flatten`: handle transparency

The PNG of a logo is transparent outside its corners. This page looks at how to handle that transparency when you hand the image to another format, when you want to place it on a white background, and when you want to make a given color transparent.

The transparency of a pixel is held by a fourth channel added to red, green, and blue, the alpha channel. The maximum value is opaque, and 0 is fully transparent. `%[opaque]` tells you whether an image has any transparent part.

```console
$ magick identify -format '%f: opaque=%[opaque]\n' logo.png scene.png
logo.png: opaque=False
scene.png: opaque=True
```

`logo.png` has transparent pixels, so it is `False`, and `scene.png` is entirely opaque, so it is `True`.

## `-background` and `-flatten`: fill with the background color

To turn a transparent image into an opaque one placed on a white background, set the color with `-background` and use `-flatten`.

```console
$ magick logo.png -background white -flatten flat.png
$ magick flat.png -format '%[opaque] %[pixel:p{0,0}]\n' info:
True srgb(255,255,255)
```

`-flatten` lays the images in the list, in order, over the `-background` color and merges them into one. The transparent area outside the corners was filled with white.

![When the transparent logo is flattened with a white background, the area outside the corners becomes white. If you simply remove the transparency, the black that was under the transparency appears](../images/alpha-flatten.svg)

You can do the same with `-alpha remove`.

```console
$ magick logo.png -background white -alpha remove remove.png
$ magick compare -metric AE flat.png remove.png null:
0 (0)
```

`compare` printed 0, so the two results are the same. The difference shows when you apply them to a list that has several images. `-flatten` merges the images of the list into one, but `-alpha remove` fills each image with the background color and does not change the number of images.

**If you apply `-flatten` to an image with several frames, the frames are flattened into one.** When you want to keep the frames, as in an animated GIF, use `-alpha remove`.

```console
$ magick -size 40x30 xc:red xc:green xc:blue three.gif
$ magick three.gif -flatten flatten.gif
$ magick three.gif -background white -alpha remove remove.gif
$ magick identify flatten.gif remove.gif
flatten.gif GIF 40x30 40x30+0+0 8-bit sRGB 2c 74B 0.000u 0:00.000
remove.gif[0] GIF 40x30 40x30+0+0 8-bit sRGB 2c 0.000u 0:00.000
remove.gif[1] GIF 40x30 40x30+0+0 8-bit sRGB 2c 0.000u 0:00.000
remove.gif[2] GIF 40x30 40x30+0+0 8-bit sRGB 2c 213B 0.000u 0:00.000
```

With `-flatten`, the three frames of red, green, and blue were flattened into one frame, and with `-alpha remove`, the three frames remained.

## `-alpha off`: remove the transparency

`-alpha off` stops using the alpha channel. It does not rewrite the colors of the pixels, so the color that was under the transparent part appears.

```console
$ magick logo.png -alpha off off.png
$ magick off.png -format '%[pixel:p{0,0}]\n' info:
srgb(0,0,0)
```

Black was hidden under the transparent corner. This is the color that appears, which is why an image turns black when you write it to a JPEG, which cannot hold transparency ([`magick`: convert formats](../basics/convert.md)). When you want to place it on a white background, use `-background white -alpha remove` or `-background white -flatten`, not `-alpha off`.

## Values of `-alpha`

The following table lists the results of trying the values of `-alpha` on the logo. They are the values at the top-left corner (transparent) and at a blue pixel near the center (opaque).

| Value and effect | Top-left corner | Blue pixel |
|---|---|---|
| `set`: adds an opaque alpha channel if the image has none, and does nothing if it has one | `srgba(0,0,0,0)` | `srgba(63,123,220,1)` |
| `off`: stops using the alpha channel | `srgb(0,0,0)` | `srgb(63,123,220)` |
| `opaque`: makes every pixel opaque (the colors stay as they are) | `srgba(0,0,0,1)` | `srgba(63,123,220,1)` |
| `transparent`: makes every pixel transparent | `srgba(0,0,0,0)` | `srgba(0,0,0,0)` |
| `extract`: extracts the alpha values as a gray image | `srgb(0,0,0)` | `srgb(255,255,255)` |

The gray image extracted with `extract` is a mask in which white means opaque and black means transparent. How to cut out with a mask is explained in [`-composite` / `-compose`: overlay images](../compose/composite.md).

## `-transparent`: make a color transparent

From an image with a white background, you want to make only the background transparent. If you give `-transparent` a color, the pixels of that color become transparent. To include nearby colors, set the tolerance with `-fuzz`.

```console
$ magick flat.png -fuzz 5% -transparent white all.png
$ magick all.png -format 'corner=%[pixel:p{0,0}] A=%[pixel:p{64,40}]\n' info:
corner=srgba(0,0,0,0) A=srgba(0,0,0,0)
```

The corners became transparent, but the white letter `A` of the logo became transparent too. This is because every white in the image is treated the same. To make only the outer background transparent, use `-floodfill`, which fills from the edge.

```console
$ magick flat.png -alpha set -fill none -fuzz 5% -floodfill +0+0 white outer.png
$ magick outer.png -format 'corner=%[pixel:p{0,0}] A=%[pixel:p{64,40}]\n' info:
corner=srgba(0,0,0,0) A=srgba(255,255,255,1)
```

`-floodfill +0+0 white` paints, with the `-fill` color (`none` is transparent), only the connected range of colors close to white, starting from the top-left position. The letter `A` remains because it is not connected to the background. Compare the two results by placing them on a yellow background.

```console
$ magick all.png outer.png -background '#ffd23f' -alpha remove +append transparent.png
```

![Two logos on a yellow background. On the left, even the letter A became transparent and has a hole; on the right, the A remains white](../images/transparent.png)

The `none` in `-fill none` is the name of a color that means transparent ([Writing colors](../cli/colors.md)). We put `-alpha set` first so that transparency can be written even into an image that has no alpha channel.
