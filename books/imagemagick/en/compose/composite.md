# `-composite` / `-compose`: overlay images

You want to place a logo at the bottom right of a photo. Read the photo that goes underneath, then the logo you want to place on top, and add `-composite`.

```console
$ magick scene.png logo.png -gravity southeast -geometry +10+10 -composite watermark.png
$ magick identify watermark.png
watermark.png PNG 320x200 320x200+0+0 8-bit sRGB 7423B 0.000u 0:00.000
```

![A blue rounded-square logo overlaps the bottom right of the landscape image](../images/watermark.png)

The image read first goes on the bottom, and the next image is laid on top. The size of the result stays 320×200, the same as the bottom image.

![The first image, the landscape, goes on the bottom, and the second, the logo, is placed at the bottom right. The size of the result is the same as the first image](../images/compose-over.svg)

The position is set with `-gravity` and `-geometry`. `-gravity southeast` takes the bottom right as the reference, and `-geometry +10+10` leaves a margin of 10 pixels inward from that reference. **Both are settings, so write them before `-composite`** ([Option order: settings and operations](../cli/order.md)). Without `-gravity`, the top left is the reference.

## `-compose`: choose how to overlay

The default way of overlaying is `Over`, which places the top image only where it is opaque. With `-compose`, you can choose another way. `-compose` is also a setting, so write it before `-composite`.

```console
$ magick -list compose | wc -l
79
$ magick scene.png logo.png -gravity center -composite over.png
$ magick scene.png logo.png -compose dissolve -define compose:args=50 -gravity center -composite dissolve.png
$ magick scene.png logo.png -compose multiply -gravity center -composite multiply.png
$ magick over.png dissolve.png multiply.png +append -resize 50% compose.png
```

![From the left: the result of laying it on as is with Over, laying it on semi-transparently with Dissolve, and multiplying with Multiply. The left has a strong blue, the middle a pale one, and the right a dark color](../images/compose.png)

We pick the ones that are used often. The full list is in [`-compose` operators](../appendix/compose.md).

| Operator | Result |
|---|---|
| `Over` | Places the top image as it is. The default |
| `Dissolve` | Places the top image semi-transparently. You set the ratio as in `-define compose:args=50` |
| `Multiply` | Multiplies the colors to darken. Used for shadows and for blending into a background |
| `Screen` | Inverts the colors and multiplies them, which lightens the result |
| `Difference` | Takes the absolute value of the difference in color. For identical images, the result is almost completely black |
| `Plus` | Adds the colors. It easily saturates to white |
| `CopyAlpha` | Sets the alpha of the bottom image from the top image: its brightness if the top image has no alpha, or its alpha if it has one |

## Decide the mix with a mask

If you line up three images before `-composite`, the third becomes a mask that decides the mix. Where the mask is white, the second image shows, and where it is black, the first image shows. Gray parts mix in proportion to the shade of gray.

```console
$ magick -size 320x200 gradient:white-black mask.png
$ magick scene.png -size 320x200 xc:'#ffd23f' mask.png -composite masked.png
```

![The upper part of the landscape image is yellow, and it returns to the original landscape toward the bottom](../images/masked.png)

The top of the mask is white, so the top edge becomes yellow, and the bottom edge stays as the original landscape.

## Make an image's transparency from another image

You can also use a mask that captures a shape to give an image of another color that shape. `-alpha extract` turns the logo's transparency into a gray image, and `CopyAlpha` copies it into the transparency of a yellow image.

```console
$ magick logo.png -alpha extract logo-mask.png
$ magick -size 128x128 xc:'#ffd23f' logo-mask.png -compose CopyAlpha -composite yellow-logo.png
$ magick yellow-logo.png -format 'corner=%[pixel:p{0,0}] center=%[pixel:p{64,64}]\n' info:
corner=srgba(0,0,0,0) center=srgba(255,210,63,1)
```

The corner is transparent and the center is yellow. The result is a yellow image in the same shape as the logo.

The `composite` command from ImageMagick 6 can still be used in 7. However, the arguments come in the opposite order: `composite TOP-IMAGE BOTTOM-IMAGE OUTPUT` ([Migrating from ImageMagick 6](../appendix/migration.md)).
