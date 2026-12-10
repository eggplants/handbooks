# `-crop` / `-trim` / `+repage`: crop an image

You want to use only a part of a photo. Give `-crop` the size of the region to cut out and the position of its top-left corner.

```console
$ magick scene.png -crop 100x80+110+60 crop.png
$ magick identify crop.png
crop.png PNG 100x80 320x200+110+60 8-bit sRGB 179c 1410B 0.000u 0:00.000
```

The image became 100×80, but `320x200+110+60` remains in the page geometry. It is a record that the region at `+110+60` of the original 320×200 canvas was cut out.

## `+repage`: erase the canvas record

A leftover record causes no trouble if you just look at the image as it is. The result changes when the next operation uses the canvas.

```console
$ magick scene.png -crop 100x80+110+60 -flatten flat.png
$ magick identify flat.png
flat.png PNG 320x200 320x200+0+0 8-bit sRGB 180c 1640B 0.000u 0:00.000
```

`-flatten` places the image on the canvas at the canvas's size and merges everything into one image. It put the cut-out 100×80 on a 320×200 canvas at its original position, so the image you meant to crop floats within a wide canvas.

![The cut-out 100×80 region sits at its original position on a 320×200 canvas](../images/flat.png)

**After `-crop`, erase the canvas record with `+repage`.** The record is updated to a 100×80 canvas.

```console
$ magick scene.png -crop 100x80+110+60 +repage clean.png
$ magick identify clean.png
clean.png PNG 100x80 100x80+0+0 8-bit sRGB 179c 1382B 0.000u 0:00.000
```

`-rotate` and `-trim` also change the canvas record. When the size of the image after an operation is not what you expected, try `+repage`.

![When you crop an image on a canvas, the image gets smaller, but the size and position of the original canvas remain in the record](../images/canvas.svg)

## Cutting out a region

`-crop WIDTHxHEIGHT+X+Y` is the basic form. If you set `-gravity` first, the reference position changes from the top-left corner. To cut out the center, write the following.

```console
$ magick scene.png -gravity center -crop 160x160+0+0 +repage center.png
$ magick identify center.png
center.png PNG 160x160 160x160+0+0 8-bit sRGB 4065B 0.000u 0:00.000
```

If you omit the offset and write only `-crop 160x160`, it does not fix the position of a region. It splits the whole image into tiles of that size.

## Splitting into tiles

`-crop 100x100` cuts out 100×100 tiles in order from the top left. If the edge of the image leaves a remainder, the tile there is smaller.

```console
$ magick scene.png -crop 100x100 +repage tile-%d.png
$ magick identify -format '%f:%wx%h ' tile-*.png
tile-0.png:100x100 tile-1.png:100x100 tile-2.png:100x100 tile-3.png:20x100 tile-4.png:100x100 tile-5.png:100x100 tile-6.png:100x100 tile-7.png:20x100
```

Splitting 320×200 into 100×100 pieces gives 8 tiles, in 4 columns and 2 rows, and only the rightmost column is 20 pixels wide. The numbered file names are in the form explained in [Input and output file names](../cli/filenames.md).

## `-trim`: remove margins

`-trim` removes, from around the image, the region that has the same color as the four corners. You use it, for example, to take the transparent edge off a logo.

```console
$ magick logo.png -trim trim.png
$ magick identify trim.png
trim.png PNG 112x112 128x128+8+8 8-bit sRGB 1795B 0.000u 0:00.000
```

The 128×128 logo became 112×112. `128x128+8+8` is the record of the original canvas. When colors that are close to the edge color but not the same are mixed in, decide how much to allow with `-fuzz` ([Writing colors](../cli/colors.md)).

## `-shave` / `-chop`: cut off edges or bands

`-shave` cuts a fixed width from all four sides. `-chop` cuts rows or columns out of the middle of the image and joins the rest.

```console
$ magick scene.png -shave 10x20 -format '%wx%h\n' info:
300x160
$ magick scene.png -chop 20x0+100+0 -format '%wx%h\n' info:
300x200
```

The first cut 10 from the left and right and 20 from the top and bottom, and it became 300×160. The second removed a 20-wide column starting at position `+100` and became 300×200.
