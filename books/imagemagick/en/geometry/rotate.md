# `-rotate` / `-flip` / `-flop`: rotate and mirror

The operations that turn an image fall into two kinds: `-rotate`, which takes an angle, and `-flip` and `-flop`, whose direction is fixed.

```console
$ magick scene.png -rotate 90 -format '%wx%h\n' info:
200x320
$ magick scene.png -rotate -90 -format '%wx%h\n' info:
200x320
```

The angle is given in degrees, clockwise. Rotating by 90 degrees makes 320×200 into 200×320, and a negative value rotates counterclockwise.

## Angles that are not multiples of 90

If you rotate by an angle such as 45 degrees, the four corners are left empty, so the image grows. The empty areas are painted with the color of `-background`.

```console
$ magick logo.png -rotate 45 -format '%wx%h %[pixel:p{0,0}]\n' info:
184x184 srgba(255,255,255,1)
$ magick logo.png -background none -rotate 45 -format '%wx%h %[pixel:p{0,0}]\n' info:
184x184 srgba(0,0,0,0)
```

In the first, the empty areas are white, and in the second they became transparent because of `-background none`. For formats that can hold transparency, such as PNG, making them transparent is more common.

After rotating, the page geometry can end up as a value shifted from the original canvas.

```console
$ magick scene.png -rotate 45 -format '%wx%h %g\n' info:
370x370 370x370-25-85
```

The size is 370×370, and the page geometry became `370x370-25-85`. When you go on to overlay or line up images, erase the record with `+repage` ([`-crop` / `-trim` / `+repage`: crop an image](crop.md)).

## `>` / `<`: rotate only landscape or portrait images

If you add `>` to the angle of `-rotate`, it rotates only when the width is greater than the height (a landscape image). If you add `<`, it rotates only when the width is less than the height (a portrait image).

```console
$ magick scene.png -rotate '90>' -format '%wx%h\n' info:
200x320
$ magick logo.png -rotate '90>' -format '%wx%h\n' info:
128x128
```

The landscape `scene.png` was rotated and became 200×320, and the square `logo.png` was not rotated, because its width is not greater than its height. Use this when you want photos with mixed orientations to all end up portrait.

## `-flip` / `-flop`: mirror

`-flip` swaps top and bottom, and `-flop` swaps left and right, as if reflected in a mirror.

```console
$ magick scene.png -resize 160x \( -clone 0 -flip \) \( -clone 0 -flop \) +append flip-flop.png
```

![From the left: the original landscape, the landscape flipped top to bottom, and the landscape flopped left to right](../images/flip-flop.png)

`-flip` is the vertical swap, and `-flop` is the horizontal one. The `-clone 0` inside the parentheses copies item 0 (the original image) of the outer list, so both operations apply to the original image ([The image list and parentheses](../cli/image-list.md)).

## `-auto-orient`: rotate to match the EXIF orientation

A smartphone photo is stored with its pixels in landscape, and the EXIF `Orientation` records how many degrees to rotate it to view it. `-auto-orient` rotates the pixels as that record says and sets `Orientation` back to `TopLeft` (no rotation).

```console
$ magick phone.jpg -format '%wx%h %[orientation]\n' info:
200x150 RightTop
$ magick phone.jpg -auto-orient -format '%wx%h %[orientation]\n' info:
150x200 TopLeft
```

`phone.jpg`, 200×150, became a 150×200 portrait. When you stack other processing such as shrinking after `-auto-orient`, write `-auto-orient` near the beginning. Orientation is explained in detail in [EXIF and orientation](../meta/exif.md).
