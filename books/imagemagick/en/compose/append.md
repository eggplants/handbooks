# `-append` / `+append`: line up images

You want to line up two images side by side and make them one. Add `+append`.

```console
$ magick scene.png logo.png +append side.png
$ magick identify -format '%wx%h\n' side.png
448x200
```

The width became 320 + 128 = 448, and the height became 200, that of the taller image. To line them up vertically, use `-append`.

![+append lines images up horizontally from left to right, and -append lines them up vertically from top to bottom](../images/append.svg)

The difference between `+` and `-` is that `+append` is horizontal and `-append` is vertical.

## Line up images of different sizes

When you line up images of different sizes, margins appear around the smaller one. You set the color of the margin with `-background` and the position with `-gravity`.

```console
$ magick scene.png logo.png -background '#ffd23f' -gravity center +append center.png
```

![To the right of the landscape image, the logo is lined up, centered vertically. The margins above and below the logo are yellow](../images/center.png)

Without `-gravity`, the images are aligned to the top, and the margin takes the default color of `-background` (white).

## Attach text to an image

If you attach an image of text made with `label:` to the bottom of an image with `-append`, you get an image with a caption.

```console
$ magick scene.png \( -size 320x30 -background '#ffd23f' -fill '#3b3b3b' -font DejaVu-Sans-Bold -pointsize 18 -gravity center label:Caption \) -append captioned.png
$ magick identify -format '%wx%h\n' captioned.png
320x230
```

![Below the landscape image, there is a yellow band with the text Caption in the center](../images/captioned.png)

We wrote settings such as `-size` and `-background` inside the parentheses so that they do not affect the images outside the parentheses ([The image list and parentheses](../cli/image-list.md)).

The order of lining up is the order written on the command line. To put the caption on top, write `label:` first.
