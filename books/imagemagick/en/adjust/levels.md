# `-level` / `-gamma` / `-brightness-contrast`: brightness and contrast

A photo that is washed out and dull overall has dark parts that are not dark enough and bright parts that are not bright enough. For the experiment, we prepare an image made by deliberately lowering the contrast of `photo.jpg`.

```console
$ magick photo.jpg +level 20%,80% flat.png
$ magick flat.png -auto-level fixed.png
$ magick flat.png fixed.png +append levels.png
$ magick identify -format '%f: min=%[fx:minima] max=%[fx:maxima]\n' photo.jpg flat.png fixed.png
photo.jpg: min=0.0588235 max=1
flat.png: min=0.235294 max=0.8
fixed.png: min=0 max=1
```

![A photo with lowered contrast (left) and the photo fixed with -auto-level (right). On the right, the dark parts are darker and the bright parts are brighter](../images/levels.png)

`%[fx:minima]` and `%[fx:maxima]` return the darkest and the brightest values in the image, in the range of 0 to 1. `+level 20%,80%` shrank the range of values to 0.24 to 0.8. `-auto-level` stretches that range to 0 through 1.

## `-level`: stretch a range you specify

`-level BLACK,WHITE` turns everything at or below the black point to black and everything at or above the white point to white, and stretches what lies between. `+level` does the opposite and shrinks the range.

```console
$ magick flat.png -level 20%,80% level.png
$ magick identify -format '%f: min=%[fx:minima] max=%[fx:maxima]\n' level.png
level.png: min=0.0588235 max=1
```

The range that `+level 20%,80%` shrank was restored to the original range by `-level 20%,80%`. `-auto-level` automatically picks the minimum and maximum values of the image as the black point and the white point. It is a quick fix when a photo has no true black or white.

After the black point and the white point, you can write a gamma as a third value (`-level 10%,90%,1.2`).

## `-gamma`: move only the midtones

`-gamma` changes only the brightness of the midtones, without moving black and white. A value above 1 makes the image brighter, and a value below 1 makes it darker.

```console
$ magick photo.jpg -gamma 1.5 up.png
$ magick photo.jpg -gamma 0.7 down.png
$ magick photo.jpg up.png down.png +append gamma.png
$ magick identify -format '%f: mean=%[fx:mean]\n' photo.jpg up.png down.png
photo.jpg: mean=0.617125
up.png: mean=0.714298
down.png: mean=0.520972
```

![From the left: the original photo, the photo brightened with -gamma 1.5, and the photo darkened with -gamma 0.7](../images/gamma.png)

`%[fx:mean]` is the average brightness of all the pixels. `up.png`, whose value increased, is brighter, and `down.png`, whose value decreased, is darker.

**`+gamma` only writes a gamma value into the image, without changing the pixels.** If you use it by mistake when you want to change the brightness, nothing happens.

## `-brightness-contrast`: set brightness and contrast directly

You set brightness and contrast with values in the range of `-100` to `100`. 0 means no change. You pass them in the form `BRIGHTNESSxCONTRAST`.

```console
$ magick photo.jpg -brightness-contrast 20x0 bright.png
$ magick photo.jpg -brightness-contrast 0x30 contrast.png
$ magick photo.jpg bright.png contrast.png +append bc.png
$ magick identify -format '%f: min=%[fx:minima] max=%[fx:maxima] mean=%[fx:mean]\n' bright.png contrast.png
bright.png: min=0.258824 max=1 mean=0.797484
contrast.png: min=0 max=1 mean=0.655495
```

![From the left: the original photo, the photo with brightness raised by 20, and the photo with contrast raised by 30](../images/bc.png)

Inside the operation, brightness is an addition and contrast is a slope. A result whose values go beyond the range of 0 to 1 is clamped to the range when written to a file.

## Other adjustments

| Operation | Effect |
|---|---|
| `-auto-level` | Stretches the minimum value of the image to 0 and the maximum to 1 |
| `-normalize` | Saturates 2% on the dark side and 1% on the bright side and stretches. The same as `-contrast-stretch 2%x1%` |
| `-sigmoidal-contrast 5x50%` | Raises the contrast without saturating highlights and shadows. `+sigmoidal-contrast` lowers it |
| `-modulate BRIGHTNESS,SATURATION,HUE` | 100 means no change. `-modulate 100,0` sets the saturation to 0 and makes the image gray |
| `-negate` | Inverts the colors |

The meaning of the numbers is based on the official explanation. `-negate` changes `#3f7bdc` into `#c08423` (the color you get by subtracting each value from 255).
