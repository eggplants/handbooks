# Option categories

ImageMagick has a great many options. `magick -help` lists them all under six headings. The following command counts the options under each heading.

```console
$ magick -help | awk '/^[A-Z][A-Za-z ]+:$/ {if (name) print n, name; name=$0; n=0; next} /^  [-+]/ {n++} END {print n, name}'
89 Image Settings:
136 Image Operators:
2 Image Channel Operators:
23 Image Sequence Operators:
6 Image Stack Operators:
7 Miscellaneous Options:
$ magick -help | grep -c '^  [-+]'
263
```

In the ImageMagick of this book (7.1.2-36), 263 lines are listed. But the `-write-mask` line in the source lacks its line break, so it prints joined to `-word-break` on one line; there are really 264 entries, and Image Settings has 90. `-alpha` and `-bordercolor` appear as both a setting and an operator, so there are 262 by name. This book covers about 110 of them. For the rest, check the name and syntax with `magick -help` and look up the meaning on the [Command-line Options](https://imagemagick.org/command-line-options/) page of the official site.

## The six categories

| Heading | What it does | Examples |
|---|---|---|
| Image Settings | Sets values used by later reads and operations. Most of them do not change the pixels of the image itself | `-quality` `-background` `-density` `-font` `-fill` `-define` |
| Image Operators | Changes the images currently in memory, one image at a time | `-resize` `-blur` `-rotate` `-border` `-strip` `-alpha` |
| Image Channel Operators | Operations that work on channels | `-separate` `-channel-fx` |
| Image Sequence Operators | Combines several images of the image list, changes how many there are, or writes them out | `-append` `-composite` `-flatten` `-crop` `-layers` `-write` |
| Image Stack Operators | Duplicates, deletes, or reorders what is in the image list | `-clone` `-delete` `-duplicate` `-insert` `-reverse` `-swap` |
| Miscellaneous Options | Anything that is none of the above. Help, listing, version, debugging | `-help` `-list` `-version` `-debug` `-log` |

The headings are a guide to how options work. `-quality` and `-background` are settings, just as the heading says, and do not change the pixels. `-colorspace` and `-depth`, on the other hand, change the image on the spot even though their heading is settings.

```console
$ magick scene.png -quality 50 -background red -format 'colors %k\n' info:
colors 700
$ magick scene.png -depth 4 -format 'colors %k\n' info:
colors 92
$ magick scene.png -colorspace Gray -format 'colorspace %[colorspace]\n' info:
colorspace Gray
```

The original `scene.png` has 700 colors. Adding `-quality` and `-background` leaves it at 700 colors, and adding `-depth 4` reduced the number of colors. Adding `-colorspace Gray` changed the color space on the spot. The reason the order of settings and operations affects the result is explained in [Option order: settings and operations](../cli/order.md).

## Index by purpose

We arranged the options explained in this book so that you can look them up by what you want to do.

### Size and shape

| What you want to do | Options | Details |
|---|---|---|
| Change the size of the image | `-resize` `-thumbnail` `-sample` `-scale` `-adaptive-resize` `-liquid-rescale` `-filter` | [`-resize`: change the size](../basics/resize.md), [`-filter` / `-thumbnail` / `-sample`: choose the quality and speed of shrinking](../geometry/resize.md) |
| Cut out or trim | `-crop` `-chop` `-shave` `-trim` `-repage` | [`-crop` / `-trim` / `+repage`: crop an image](../geometry/crop.md) |
| Add margins or a frame | `-extent` `-border` `-bordercolor` `-gravity` | [`-extent` / `-border` / `-gravity`: canvas and margins](../geometry/canvas.md) |
| Rotate or flip | `-rotate` `-flip` `-flop` `-auto-orient` | [`-rotate` / `-flip` / `-flop`: rotate and mirror](../geometry/rotate.md) |

### Color and transparency

| What you want to do | Options | Details |
|---|---|---|
| Color spaces and profiles | `-colorspace` `-profile` `-grayscale` `-strip` | [`-colorspace` / `-profile`: color spaces and profiles](../color/colorspace.md) |
| Number of colors and bit depth | `-depth` `-colors` `-dither` | [`-depth` / `-colors` / `-dither`: bit depth and color reduction](../color/depth.md) |
| Handle transparency | `-alpha` `-background` `-flatten` `-transparent` `-floodfill` `-fuzz` | [`-alpha` / `-background` / `-flatten`: handle transparency](../color/alpha.md) |

### Image quality

| What you want to do | Options | Details |
|---|---|---|
| Brightness and contrast | `-level` `-auto-level` `-gamma` `-brightness-contrast` `-contrast-stretch` `-sigmoidal-contrast` `-modulate` `-normalize` `-negate` | [`-level` / `-gamma` / `-brightness-contrast`: brightness and contrast](../adjust/levels.md) |
| Blurring and sharpening | `-blur` `-gaussian-blur` `-sharpen` `-unsharp` | [`-blur` / `-sharpen` / `-unsharp`: blurring and sharpening](../adjust/blur-sharpen.md) |
| Channels and expressions | `-channel` `-separate` `-combine` `-evaluate` `-fx` `-channel-fx` | [`-channel` / `-evaluate` / `-fx`: channels and expressions](../adjust/channels.md), [Option order: settings and operations](../cli/order.md) |

### Drawing and compositing

| What you want to do | Options | Details |
|---|---|---|
| Draw shapes | `-draw` `-fill` `-stroke` `-strokewidth` `-antialias` | [`-draw`: draw shapes](../draw/shapes.md) |
| Draw text | `-font` `-pointsize` `-annotate` `-kerning` `-interline-spacing` `-interword-spacing` `-undercolor` | [`-font` / `-pointsize`: choose a font](../draw/fonts.md), [`-annotate` / `label:` / `caption:`: draw text](../draw/text.md) |
| Make an image | `-size` `-seed` | [`gradient:` / `xc:` / `pattern:`: generate images](../draw/generate.md) |
| Overlay | `-composite` `-compose` `-geometry` `-gravity` | [`-composite` / `-compose`: overlay images](../compose/composite.md) |
| Line up | `-append` | [`-append` / `+append`: line up images](../compose/append.md) |

### Multiple images

| What you want to do | Options | Details |
|---|---|---|
| Animation | `-delay` `-loop` `-layers` `-coalesce` | [`-delay` / `-loop` / `-layers`: make an animated GIF](../frames/animated-gif.md) |
| PDF and SVG | `-density` `-background` | [Read PDF and SVG](../frames/pdf-svg.md) |
| Manipulate the image list | `-clone` `-delete` `-duplicate` `-insert` `-reverse` `-swap` `-respect-parentheses` | [The image list and parentheses](../cli/image-list.md) |
| Write out intermediate results | `-write` | [Option order: settings and operations](../cli/order.md) |

### Writing and information

| What you want to do | Options | Details |
|---|---|---|
| Settings for writing each format | `-quality` `-sampling-factor` `-interlace` `-depth` `-define` | [JPEG](../formats/jpeg.md), [PNG](../formats/png.md), [WebP and AVIF](../formats/webp-avif.md) |
| Extract information | `-format` `-verbose` `-ping` `-print` `-set` | [`-format`: extract information with percent escapes](../cli/escapes.md), [`magick identify`: show information about an image](../basics/identify.md) |
| Orientation and EXIF | `-orient` `-auto-orient` `-strip` `-profile` | [EXIF and orientation](../meta/exif.md) |
| Compare images | `-fuzz` `-compose` | [`magick compare`: measure the difference between images](../meta/compare.md) |

### Operation

| What you want to do | Options | Details |
|---|---|---|
| Resource limits and debugging | `-limit` `-debug` `-list` | [`-limit`: set limits on memory and disk](../performance/limits.md), [Environment variables](../config/environment.md) |
| Display of numbers | `-precision` | [Environment variables](../config/environment.md) |

## Options this book does not cover

This book does not explain the following options. The descriptions are taken from the one-line explanations in `magick -help`.

| Area | Options | Meaning |
|---|---|---|
| Distortion and deformation | `-distort` `-wave` `-swirl` `-implode` `-roll` `-shear` | Distort the image, make it wavy, make it swirl, shift it, and slant it |
| Convolution and morphology | `-convolve` `-morphology` `-edge` `-emboss` | Apply a kernel, morphological operations, detect edges, emboss |
| Noise removal | `-despeckle` `-median` `-kuwahara` `-bilateral-blur` `-wavelet-denoise` | Reduce speckles, a median filter, reduce noise while preserving edges |
| Detection and analysis | `-canny` `-hough-lines` `-connected-components` `-kmeans` `-statistic` | Detect edges and straight lines, label connected components, reduce colors with K-means, take neighborhood statistics |
| Color mapping | `-posterize` `-threshold` `-quantize` `-remap` `-clut` `-hald-clut` | Reduce the number of tones, make black and white with a threshold, reduce colors, match the specified colors, apply a color lookup table |
| Frequency domain | `-fft` `-ift` | The discrete Fourier transform and its inverse |
| Visual effects | `-charcoal` `-paint` `-sketch` `-polaroid` `-vignette` `-sepia-tone` `-solarize` | Add the effects of charcoal drawing, oil painting, sketch, a Polaroid photo, blurred edges, sepia tone, and solarization |
| Image list conversion | `-morph` `-mosaic` `-smush` | Connect images smoothly, combine them into a mosaic, join them without gaps |
