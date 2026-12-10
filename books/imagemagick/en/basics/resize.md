# `-resize`: change the size

An image for the body of a blog post needs to be no more than 160 pixels wide. The original image is 320×200, but if you specify only the width, the height is decided so as to keep the aspect ratio.

```console
$ magick scene.png -resize 160x half.png
$ magick identify half.png
half.png PNG 160x100 160x100+0+0 8-bit sRGB 7148B 0.000u 0:00.000
```

The argument of `-resize` is written in a format called geometry, which specifies a size with a combination of width and height. `160x` means "make the width 160", and the height became 200 × 160 ÷ 320 = 100.

![The landscape image shrunk to a width of 160 pixels](../images/half.png)

## Writing geometry

The following table shows the size you get when you give each specification to the 320×200 `scene.png`.

| Specification | Meaning | Result |
|---|---|---|
| `100x100` | The largest size that fits in a 100×100 box | 100x63 |
| `100x` or `100` | Set only the width to 100 | 100x63 |
| `x100` | Set only the height to 100 | 160x100 |
| `50%` | 50% in both directions | 160x100 |
| `100x100!` | Ignore the aspect ratio and make it 100×100 | 100x100 |
| `100x100^` | The smallest size that covers 100×100 | 160x100 |
| `400x400>` | Shrink only if larger than the box | 320x200 |
| `400x400<` | Enlarge only if smaller than the box | 400x250 |
| `5000@` | Shrink so that the area is at most 5000 pixels | 89x56 |

We confirmed these results with the following command.

```console
$ for g in 100x100 100x x100 50% '100x100!' '100x100^' '400x400>' '400x400<' 5000@; do printf '%-10s ' "$g"; magick scene.png -resize "$g" -format '%wx%h\n' info:; done
100x100    100x63
100x       100x63
x100       160x100
50%        160x100
100x100!   100x100
100x100^   160x100
400x400>   320x200
400x400<   400x250
5000@      89x56
```

**`-resize 100x100` is not a specification for making a 100×100 image.** It shrinks the image to fit the box you gave, keeping the aspect ratio. When you want to trim to a square, use `^` to get a size that covers the box, and then cut off the part that sticks out ([`-extent` / `-border` / `-gravity`: canvas and margins](../geometry/canvas.md)).

`!`, `^`, `>`, and `<` are characters the shell treats specially, so put quotation marks around the specification when you hand it to the shell. If you write `>` without quoting it, the shell reads it as a redirection and creates a file.

## `>`: shrink only the large images

When the images in a folder come in various sizes, a specification with `>` is easy to use. An image that already fits in the box is left as it is.

```console
$ magick scene.png -resize '200x200>' keep.png
$ magick logo.png -resize '200x200>' small.png
$ magick identify keep.png small.png logo.png
keep.png PNG 200x125 200x125+0+0 8-bit sRGB 8808B 0.000u 0:00.000
small.png PNG 128x128 128x128+0+0 8-bit sRGB 1815B 0.000u 0:00.000
logo.png PNG 128x128 128x128+0+0 8-bit sRGB 1589B 0.000u 0:00.000
```

`scene.png` shrank until it fit within 200, and the 128×128 `logo.png` did not change.

You can change the quality and the speed of shrinking with `-filter` and `-thumbnail` ([`-filter` / `-thumbnail` / `-sample`: choose the quality and speed of shrinking](../geometry/resize.md)). The whole geometry syntax is gathered in [Writing geometry](../cli/geometry.md).
