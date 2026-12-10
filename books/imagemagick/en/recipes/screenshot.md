# Add a shadow and margin to a screenshot

A screen capture left as it is blends into the background of an article, and it is hard to tell where the image begins. If you round the corners, cast a shadow, and leave a margin around it, the outline of the image becomes clear. Here we check the three steps one at a time and then put them together into one script. Instead of a screenshot, we use the sample `scene.png` (320×200).

## Round the corners

We draw a white rectangle with rounded corners as a mask and use it as the opacity of the original image. The mask is made by cloning the original image, filling it with black, and drawing a white rounded rectangle on top of it. The size of the rectangle is decided from the width and height of the image with `%[fx:w-1]` and `%[fx:h-1]`.

```console
$ magick scene.png \( +clone -fill black -colorize 100 -fill white -draw 'roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 14,14' \) -alpha off -compose CopyAlpha -composite rounded.png
$ magick rounded.png -format 'corner %[pixel:p{0,0}], center %[pixel:p{160,100}]\n' info:
corner srgba(0,0,0,0), center srgba(165,199,217,1)
```

`-composite` with `-compose CopyAlpha` copies the brightness of the second image (the mask) into the opacity of the first. White parts become opaque and black parts become transparent. The top-left corner became transparent (alpha 0) and the center became opaque (alpha 1). The `copy_opacity` you see in older material is another name for the same operator. The last two numbers in `roundrectangle 0,0 319,199 14,14` are the radii of the rounded corners.

## Cast a shadow

`-shadow` makes a blurred shadow from the opacity of the image. The value is `OPACITY-PERCENTxBLUR-SIZE+X-OFFSET+Y-OFFSET`.

**The color of the shadow is decided by `-background`.** We have a clone of the image make the shadow, move the shadow underneath with `+swap`, and overlay them with `-layers merge` ([The image list and parentheses](../cli/image-list.md)).

```console
$ magick rounded.png \( +clone -background '#2b3a67' -shadow 50x8+0+8 \) +swap -background none -layers merge +repage shadowed.png
$ magick identify -format '%f: %wx%h\n' rounded.png shadowed.png
rounded.png: 320x200
shadowed.png: 352x232
```

The image grew by the amount of the shadow's blur (320×200 became 352×232). For the color of the shadow, we use a dark blue that suits the background, not pure black.

## Add a margin and a background

We add a transparent margin around the image with `-border`, and finally put it over the background color to fill the transparent parts.

```console
$ magick shadowed.png -bordercolor none -border 40 -background '#eef2f8' -alpha remove -alpha off framed.png
$ magick identify -format '%f: %wx%h\n' framed.png
framed.png: 432x312
```

## When joining them breaks the image

We join the three steps so far into one command.

**`-compose` is a setting, so once you write it, it keeps affecting the operations after it.** If you join them without returning it with `-compose over`, even the `-layers merge` that overlays the shadow follows `CopyAlpha`, and the image breaks.

```console
$ magick scene.png \( +clone -fill black -colorize 100 -fill white -draw 'roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 14,14' \) -alpha off -compose CopyAlpha -composite \( +clone -background '#2b3a67' -shadow 50x8+0+8 \) +swap -background none -layers merge +repage broken.png
$ magick broken.png -format 'center %[pixel:p{160,100}]\n' info:
center graya(0,1)
```

The center of the image became black (`graya(0,1)`) instead of the original light blue. Write `-compose over` right after the operation that uses the mask.

```console
$ magick scene.png \( +clone -fill black -colorize 100 -fill white -draw 'roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 14,14' \) -alpha off -compose CopyAlpha -composite -compose over \( +clone -background '#2b3a67' -shadow 50x8+0+8 \) +swap -background none -layers merge +repage fixed.png
$ magick fixed.png -format 'center %[pixel:p{160,100}]\n' info:
center srgba(159,196,218,1)
```

The order of settings and operations was covered in [Option order: settings and operations](../cli/order.md).

## Make it a script

With `%[fx:w-1]`, you do not have to look up the size of the image in the shell. We make a script that takes the input and output file names. To make it usable for portrait photos too, we put `-auto-orient` first.

```console
$ cat > frame.sh <<'EOF'
#!/bin/sh
# Usage: frame.sh INPUT OUTPUT
magick "$1" -auto-orient \
  \( +clone -fill black -colorize 100 -fill white -draw 'roundrectangle 0,0 %[fx:w-1],%[fx:h-1] 14,14' \) \
  -alpha off -compose CopyAlpha -composite -compose over \
  \( +clone -background '#2b3a67' -shadow 50x8+0+8 \) +swap -background none -layers merge +repage \
  -bordercolor none -border 40 -background '#eef2f8' -alpha remove -alpha off \
  "$2"
EOF
$ sh frame.sh scene.png frame-landscape.png
$ sh frame.sh phone.jpg frame-portrait.png
$ magick identify -format '%f: %wx%h\n' frame-landscape.png frame-portrait.png
frame-landscape.png: 432x312
frame-portrait.png: 262x312
$ magick frame-landscape.png frame-portrait.png -background '#eef2f8' +append frames.png
```

![On a very pale bluish background, a landscape image with rounded corners and a portrait image side by side. Both have a soft shadow cast underneath](../images/frames.png)

The size of the mask is decided from the image after `-auto-orient`, so even a portrait photo whose orientation was fixed gets rounded corners at all four corners.

## Keep the background transparent

When the background of the article is not decided, remove the final `-background … -alpha remove -alpha off`. The shadow stays semi-transparent, and the image can be used on any background.

```console
$ magick shadowed.png -bordercolor none -border 40 transparent-frame.png
$ magick transparent-frame.png -format 'corner %[pixel:p{2,2}]\n' info:
corner srgba(0,0,0,0)
```

The corner pixel stays transparent, with alpha 0.
