# `-delay` / `-loop` / `-layers`: make an animated GIF

We make an animated GIF from six images of a moving circle. Line up the numbered images and add `-delay` and `-loop`.

```console
$ for i in 0 1 2 3 4 5; do x=$((20+i*16)); magick -size 120x80 xc:white -fill '#3f7bdc' -draw "circle $x,40 $x,55" step-$i.png; done
$ magick -delay 12 -loop 0 step-*.png anim.gif
$ magick identify anim.gif
anim.gif[0] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[1] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[2] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[3] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[4] GIF 120x80 120x80+0+0 8-bit sRGB 16c 0.000u 0:00.000
anim.gif[5] GIF 120x80 120x80+0+0 8-bit sRGB 16c 1833B 0.000u 0:00.000
$ magick montage step-*.png -tile 6x1 -geometry 96x64+3+3 -background '#fffaf0' -depth 8 strip.png
```

![Six frames in one row, in which a blue circle moves a little at a time from left to right](../images/anim-frames.png)

The image above lines up the six frames. In the GIF, these frames are shown in order. You can see the motion by opening `anim.gif` on your own machine.

The shell expands `step-*.png` in name order. With ten or more images, unless you pad the numbers to the same number of digits, as in `step-02.png`, `step-10.png` comes before `step-2.png`.

`-delay` sets the time each frame is shown, in units of 1/100 second. `-delay 12` is 0.12 seconds. `-loop 0` is the number of repeats, and 0 repeats forever.

```console
$ magick identify -format '%s: delay=%T\n' anim.gif | head -3
0: delay=12
1: delay=12
2: delay=12
$ magick -delay 50 step-0.png -delay 10 step-1.png step-2.png steps.gif
$ magick identify -format '%s:%T ' steps.gif
0:50 1:10 2:10
```

`%T` is the delay of a frame. `-delay` is a setting, so it takes effect from the images read after it. You can make the first frame 50 and the second and later frames 10.

## `-layers optimize`: make the file smaller

A frame of an animation only needs to hold its difference from the previous frame. `-layers optimize` cuts out only the part that differs and attaches the position information.

```console
$ magick anim.gif -layers optimize opt.gif
$ magick identify opt.gif
opt.gif[0] GIF 120x80 120x80+0+0 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[1] GIF 47x31 120x80+5+25 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[2] GIF 47x31 120x80+21+25 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[3] GIF 47x31 120x80+37+25 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[4] GIF 47x31 120x80+53+25 8-bit sRGB 32c 0.000u 0:00.000
opt.gif[5] GIF 47x31 120x80+69+25 8-bit sRGB 32c 1560B 0.000u 0:00.000
$ ls -l anim.gif opt.gif | awk '{print $5, $9}'
1833 anim.gif
1560 opt.gif
```

From the second frame on, the images became the small `47x31` ones, and each now carries where to place it on the original canvas, as in `120x80+5+25`. This example is a small image of a single color, so the file does not get much smaller. Animations whose background stays the same while only a part moves get smaller.

![When an animation made of complete frames is optimized, only the first frame stays whole, and the second and later frames hold only the differing part with a position](../images/animation.svg)

## `-coalesce`: restore the frames

In an optimized animation, each frame holds only the part that differs, and is meant to be laid over the previous frame. If you apply `-resize` or `-crop` as it is, each differing part is processed separately, and when the frames are laid over one another, the positions and edges shift.

```console
$ magick opt.gif -resize 50% -coalesce wrong.gif
$ magick opt.gif -coalesce -resize 50% right.gif
$ magick compare -metric AE 'right.gif[3]' 'wrong.gif[3]' null:
23.6484 (0.00985349)
```

The frame with index 3 (the fourth one) differed. `AE` is the total size of the differences, about 23.6; it is not a pixel count ([`magick compare`: measure the difference between images](../meta/compare.md)). `compare` exits with status 1 when the images differ.

**When you process an already optimized GIF, first restore all the frames to complete images with `-coalesce`.** After processing, optimize again with `-layers optimize`.

```console
$ magick opt.gif -coalesce -resize 50% -layers optimize small.gif
$ magick identify small.gif
small.gif[0] GIF 60x40 60x40+0+0 8-bit sRGB 128c 0.000u 0:00.000
small.gif[1] GIF 29x21 60x40+0+10 8-bit sRGB 128c 0.000u 0:00.000
small.gif[2] GIF 29x21 60x40+8+10 8-bit sRGB 128c 0.000u 0:00.000
small.gif[3] GIF 29x21 60x40+16+10 8-bit sRGB 128c 0.000u 0:00.000
small.gif[4] GIF 29x21 60x40+24+10 8-bit sRGB 128c 0.000u 0:00.000
small.gif[5] GIF 28x21 60x40+32+10 8-bit sRGB 128c 1986B 0.000u 0:00.000
```

When you write the frames out as still images, also put `-coalesce` first.

```console
$ magick anim.gif -coalesce frame-%02d.png
$ ls frame-*
frame-00.png
frame-01.png
frame-02.png
frame-03.png
frame-04.png
frame-05.png
```

## Limits of GIF

GIF has at most 256 colors. If you turn frames of a photo into a GIF, the colors are reduced ([`-depth` / `-colors` / `-dither`: bit depth and color reduction](../color/depth.md)). Transparency has no partial transparency: it is a binary choice between transparent and opaque.

`magick` can also convert to an animated WebP just by changing the extension.

```console
$ magick anim.gif anim.webp
$ magick identify anim.webp | wc -l
6
$ ls -l anim.gif anim.webp | awk '{print $5, $9}'
1833 anim.gif
2176 anim.webp
```

All six frames remained. In this small example, the WebP became larger than the GIF. WebP has no 256-color limit and can hold partial transparency ([WebP and AVIF](../formats/webp-avif.md)).
