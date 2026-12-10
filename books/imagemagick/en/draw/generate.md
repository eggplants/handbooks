# `gradient:` / `xc:` / `pattern:`: generate images

Even without an input file, you can generate an image of a color or pattern by writing `FORMAT:ARGUMENT` in place of a file name.

| Specification | What it makes |
|---|---|
| `xc:COLOR` (`canvas:COLOR`) | A solid-color image |
| `gradient:COLOR1-COLOR2` | A linear gradient |
| `radial-gradient:INNER-OUTER` | A circular gradient |
| `pattern:NAME` | A built-in pattern |
| `plasma:fractal` | A cloud-like pattern made from random numbers |
| `label:` / `caption:` | An image of text ([`-annotate` / `label:` / `caption:`: draw text](text.md)) |

In every case, write `-size`, which sets the size of the image, before the generator.

```console
$ magick -size 120x80 xc:'#3f7bdc' g1.png
$ magick -size 120x80 gradient:'#3f7bdc-#ffd23f' g2.png
$ magick -size 120x80 radial-gradient:white-'#3f7bdc' g3.png
$ magick -size 120x80 pattern:checkerboard g4.png
$ magick -seed 7 -size 120x80 plasma:fractal g5.png
$ magick g1.png g2.png g3.png g4.png g5.png +append generators.png
```

![From the left: a solid blue, a linear gradient from blue to yellow, a circular gradient from white to blue, a checkerboard, and a cloud-like pattern](../images/generators.png)

`gradient:` runs from top to bottom. To change the direction, give `-define gradient:direction=` a direction such as `East` or `NorthEast`.

```console
$ magick -size 160x60 -define gradient:direction=east gradient:'#3f7bdc-#ffd23f' east.png
$ magick east.png -format 'left=%[pixel:p{0,30}] right=%[pixel:p{159,30}]\n' info:
left=srgb(63,123,220) right=srgb(255,210,63)
```

The left side is close to the first color, and the right side is close to the second.

`plasma:` is made from random numbers, so you get a different image each time you run it. When you want the same image, set the seed of the random numbers with `-seed`.

```console
$ magick -seed 7 -size 100x60 plasma:fractal p1.png
$ magick -seed 7 -size 100x60 plasma:fractal p2.png
$ magick compare -metric AE p1.png p2.png null:
0 (0)
```

## Built-in patterns

The names you can give `pattern:` include `BRICKS`, `CHECKERBOARD`, `CIRCLES`, `CROSSHATCH`, `HEXAGONS`, `OCTAGONS`, and `FISHSCALES`, plus `GRAY0` through `GRAY100`, which express the darkness of the gray in steps of 5%. The names are not case-sensitive. You can check the full list in the table in the source file `coders/pattern.c`.

## Built-in sample images

When you have no image to try things on, `rose:`, `logo:`, `wizard:`, `granite:`, and `netscape:` can be used without any file.

```console
$ magick rose: rose.png
$ magick identify rose.png
rose.png PNG 70x46 70x46+0+0 8-bit sRGB 7011B 0.000u 0:00.000
```

The sizes are 70×46 for `rose:`, 640×480 for `logo:`, 480×640 for `wizard:`, 128×128 for `granite:`, and 216×144 for `netscape:`.
