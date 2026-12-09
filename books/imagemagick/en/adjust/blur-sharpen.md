# `-blur` / `-sharpen` / `-unsharp`: blurring and sharpening

You want to blur a background. Give `-blur` a radius and a standard deviation (sigma).

```console
$ magick scene.png -blur 0x2 blur2.png
$ magick scene.png -blur 0x6 blur6.png
$ magick scene.png blur2.png blur6.png +append -resize 60% blur.png
```

![From the left: the original landscape, the landscape blurred with sigma 2, and the landscape blurred with sigma 6](../images/blur.png)

In `-blur RADIUSxSIGMA`, the sigma decides the strength. The larger it is, the stronger the blur. The radius only decides the range used in the calculation, and **if you leave it at 0, ImageMagick picks the largest radius that makes sense.** When in doubt, write `0xSIGMA`.

`-blur` does a one-dimensional calculation in two passes, horizontal and vertical. `-gaussian-blur` does a two-dimensional calculation at once, so the result is almost the same and it takes longer. In the environment where we tried it on a 4000×3000 image, the CPU time of `-gaussian-blur` was more than twice that of `-blur`.

## `-sharpen` / `-unsharp`: tighten

A shrunken photo has soft outlines. Sharpening tightens them.

```console
$ magick scene.png -resize 50% small.png
$ magick small.png -unsharp 0x1 sharp.png
$ magick small.png -unsharp 0x1+3 strong.png
$ magick small.png sharp.png strong.png -crop 80x50+10+45 +repage +append -sample 300% sharpen.png
```

![From the left: the shrunken landscape, the landscape tightened with -unsharp 0x1, and the landscape tightened strongly with -unsharp 0x1+3. On the right, fringes appear around the outlines](../images/sharpen.png)

`-unsharp RADIUSxSIGMA+GAIN+THRESHOLD` adds the difference between the original image and the blurred image back to the original. The gain is the amount to add, and the default is 1.0. The threshold is the boundary below which a difference is left unchanged, and the default is 0.05.

If you increase the gain, white or black fringes (halos) appear around the outlines. As a guide, adding `-unsharp 0x1` after shrinking a photo is about right.

`-sharpen RADIUSxSIGMA` is an operation of the same family without the gain and the threshold, so the radius and the sigma alone decide the strength. When you want to set the amount precisely, use `-unsharp`.

Sharpening strengthens noise as well as outlines. If the purpose is to make up for outlines that went soft from shrinking, apply it after the shrinking.
