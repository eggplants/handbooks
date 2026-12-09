# `-depth` / `-colors` / `-dither`: bit depth and color reduction

Making the colors of an image coarser can make the file smaller. There are two ways: `-depth`, which reduces the levels of each channel, and `-colors`, which sets the number of colors used in the whole image.

## `-depth`: set the levels per channel

The bit depth decides how many levels each of red, green, and blue is represented with. At 8 bits there are 256 levels, at 4 bits 16 levels, and at 1 bit 2 levels.

```console
$ magick -size 64x256 gradient:black-white grad.png
$ for d in 8 4 2 1; do magick grad.png -depth $d d$d.png; done
$ magick identify -format '%f: %k colors\n' d8.png d4.png d2.png d1.png
d8.png: 256 colors
d4.png: 16 colors
d2.png: 4 colors
d1.png: 2 colors
$ magick d8.png d4.png d2.png d1.png +append depth.png
```

![A gradient from black to white. From the left it is 8 bits, 4 bits, 2 bits, and 1 bit, and the coarser the levels, the more noticeable the stripes](../images/depth.png)

As the levels get coarser, a smooth gradient turns into stripes. An image with many tones, such as a photo, gets grainy around the outlines even at 4 bits.

## Reducing 16 bits to 8 bits

PNG and TIFF can also be saved at 16 bits per channel (65536 levels). They are used for developed photos and for images in the middle of a calculation. For the web, 8 bits is enough, so drop it with `-depth 8`.

```console
$ magick -size 40x1024 gradient:black-white -depth 16 g16.png
$ magick g16.png -depth 8 g8.png
$ magick identify -format '%f: %z bits, %k colors, %b\n' g16.png g8.png
g16.png: 16 bits, 1024 colors, 1508B
g8.png: 8 bits, 256 colors, 495B
```

The 1024 levels at 16 bits become 256 levels at 8 bits, and the file also gets smaller. What `-depth` sets is the number of levels of the image you write out. It is a separate matter from the Q8 and Q16 that ImageMagick uses internally, and in a Q8 build it cannot compute at 16 bits ([Operating environment](../intro/requirements.md)).

## `-colors`: set the number of colors

`-colors` replaces the colors of an image with a given number of representative colors. This is called color reduction.

```console
$ magick identify -format '%f: %k colors, %b\n' scene.png
scene.png: 700 colors, 6394B
$ magick scene.png -colors 64 c64.png
$ magick scene.png -colors 16 c16.png
$ magick identify -format '%f: %k colors, %b\n' c64.png c16.png
c64.png: 50 colors, 3195B
c16.png: 16 colors, 2801B
```

The number you give is an upper limit, and the actual number of colors can be smaller. An image with few colors can be saved compactly in the palette form of PNG. A GIF can hold only up to 256 colors, so when you turn a photo into a GIF, color reduction always happens.

## `-dither`: make it look smooth with few colors

If you reduce colors, stripes (banding) appear in gradients. Dithering is a technique that mixes two close colors in neighboring pixels so that the eye sees an in-between color.

```console
$ magick -size 320x60 gradient:'#3f7bdc-#ffd23f' sky.png
$ magick sky.png -dither None -colors 6 sky-none.png
$ magick sky.png -dither Riemersma -colors 6 sky-r.png
$ magick sky.png -dither FloydSteinberg -colors 6 sky-fs.png
$ magick sky-none.png sky-r.png sky-fs.png -append dither.png
$ magick identify -format '%f: %b\n' sky-none.png sky-r.png sky-fs.png
sky-none.png: 614B
sky-r.png: 1250B
sky-fs.png: 1701B
```

![A gradient from blue to yellow reduced to 6 colors. The top has no dithering and becomes 6 bands; the middle is Riemersma and the bottom is FloydSteinberg, where the boundaries between the bands are blurred by fine dots](../images/dither.png)

From the top: no dither, `Riemersma`, and `FloydSteinberg`. Dithering adds dots, so PNG compression works less well and the file gets larger.

If you do not specify `-dither`, `Riemersma` is used, and `+dither` is the same as `-dither None`.

```console
$ magick sky.png -colors 6 sky-default.png
$ magick compare -metric AE sky-default.png sky-r.png null:
0 (0)
$ magick sky.png +dither -colors 6 sky-plus.png
$ magick compare -metric AE sky-plus.png sky-none.png null:
0 (0)
```

`compare` printed 0, so the pixels matched in both pairs.

## `png8:`: write in palette form

If you put `png8:` before the output file name, it writes an 8-bit palette PNG. If the image has more than 256 colors, it reduces them before writing.

```console
$ magick scene.png png8:scene8.png
$ magick identify scene.png scene8.png
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
scene8.png PNG 320x200 320x200+0+0 8-bit sRGB 163c 4039B 0.000u 0:00.000
```

The `163c` on the `scene8.png` line is the number of colors in the palette ([`magick identify`: show information about an image](../basics/identify.md)). The original 700 colors became 163, and in exchange for the smaller file, the colors change a little.
