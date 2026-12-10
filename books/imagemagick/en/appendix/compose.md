# `-compose` operators

7.1.2-36 has 79 operators that you can pass to `-compose`. The name alone does not make clear what happens. Here we apply every operator to the same two images and line up the results. After that, we describe what each does briefly, group by group, following the six groups the official documentation uses. How to use `-composite` is explained in [`-composite` / `-compose`: overlay images](../compose/composite.md).

## Try them all

For the bottom image (destination), we use a blue square, and for the image laid on top (source), an orange circle. The circle overlaps the bottom-right corner of the square.

```console
$ magick -list compose | wc -l
79
$ magick -size 90x90 xc:none -fill '#3b7ddd' -draw 'rectangle 6,6 62,62' dst.png
$ magick -size 90x90 xc:none -fill '#e8a02f' -draw 'circle 56,56 56,24' src.png
$ mkdir ops
$ for op in $(magick -list compose); do magick dst.png src.png -compose $op -composite ops/$op.png; done
magick: invalid setting 'compose:args' '(null)' @ warning/composite.c/CompositeImage/1746.
$ magick montage -label '%t' $(ls ops/*.png | head -40) -tile 8x -geometry 90x90+4+4 -background '#fffaf0' -depth 8 compose1.png
$ magick montage -label '%t' $(ls ops/*.png | tail -n +41) -tile 8x -geometry 90x90+4+4 -background '#fffaf0' -depth 8 compose2.png
```

With `magick dst.png src.png -compose OPERATOR -composite`, the first image goes underneath and the second is the one laid on top. In the loop, only `Blur` printed a warning, because `Blur` is an operator that needs an argument (covered in a later section).

![The results of the 40 operators from Atop to Lighten, lined up in 8 columns, with the name below each one](../images/compose-ops-1.png)

![The results of the 39 operators from LightenIntensity to Xor, lined up in 8 columns, with the name below each one](../images/compose-ops-2.png)

## Naming rules

Operator names are case-insensitive, and `-` and `_` are ignored. There are also aliases.

```console
$ magick dst.png src.png -compose dst-over -composite a.png
$ magick dst.png src.png -compose DstOver -composite b.png
$ magick compare -metric AE a.png b.png null:
0 (0)
$ magick dst.png src.png -compose Add -composite add.png
$ magick dst.png src.png -compose ModulusAdd -composite modadd.png
$ magick compare -metric AE add.png modadd.png null:
0 (0)
```

`dst-over` and `DstOver` give the same result, and `Add` is an alias of `ModulusAdd`. The official documentation also lists other aliases, such as `Minus` (`MinusDst`), `Subtract` (`ModulusSubtract`), and `SrcOver` (`Over`).

## The 12 decided by alpha: Porter–Duff

These are the 12 basic operators that do not mix colors and decide the result from the shapes (alpha) of the two images alone.

| Operator | What it does |
|---|---|
| `Clear` | Erases both color and alpha. The result is completely transparent |
| `Src` | Replaces with the top image. The bottom image does not remain in the result |
| `Dst` | Keeps the bottom image as it is. Ignores the top image |
| `Over` (`SrcOver`) | Lays the top image over the bottom image. The default when you specify nothing |
| `DstOver` | Lays the bottom image over the top image. Suits adding a background or a shadow |
| `In` (`SrcIn`) | Keeps only the part of the top image that overlaps the shape of the bottom image |
| `DstIn` | Keeps only the part of the bottom image that overlaps the shape of the top image. Suits alpha masks |
| `Out` (`SrcOut`) | Keeps only the part of the top image that lies outside the shape of the bottom image |
| `DstOut` | Keeps only the part of the bottom image that lies outside the shape of the top image. The overlapping part is cut out |
| `Atop` (`SrcAtop`) | Keeps the shape of the bottom image and lays the top image only where they overlap |
| `DstAtop` | `Atop` with the roles swapped. Keeps the shape of the top image, and in the overlapping part the bottom image comes on top |
| `Xor` | Keeps only the parts that do not overlap. The overlapping part disappears |

## Decided by color calculation

The following operators mix the pixel values of the two images with a formula.

| Operator | What it does |
|---|---|
| `Multiply` | Multiplies them. The result is darker than either input. Black stays black, and white leaves the color unchanged |
| `Screen` | Inverts, multiplies, and inverts again. The result is lighter than either input. The opposite effect of `Multiply` |
| `Plus` | Adds. What exceeds the range is clamped to white |
| `ModulusAdd` (`Add`) | Adds like `Plus`, but what exceeds the range wraps around by modulo |
| `MinusDst` (`Minus`) | Subtracts the color of the top image from the color of the bottom image. Negative values are clamped to black |
| `MinusSrc` | Subtracts the color of the bottom image from the color of the top image |
| `ModulusSubtract` (`Subtract`) | Subtracts, and negative values wrap around by modulo |
| `Difference` | Takes the absolute value of the difference in color. The same color becomes black. White inverts the bottom image |
| `Exclusion` | Similar to `Difference`, but with lower contrast |
| `Darken` / `Lighten` | Picks the darker or the lighter one, channel by channel |
| `DarkenIntensity` / `LightenIntensity` | Compares the overall brightness of the pixels and picks the darker or the lighter pixel as it is. The hue is preserved |
| `DivideDst` | Divides the bottom image by the top image. The same color becomes white. Can be used to remove unevenness in a background |
| `DivideSrc` | Divides the top image by the bottom image |
| `Negate` | The opposite of `Difference`. Intermediate colors become lighter instead of darker |
| `Bumpmap` | Multiplies the colors of the bottom image by the brightness of the top image to add shading. Suits textures with bumps |
| `Interpolate` | Combines `Multiply` and `Screen` smoothly with cosine interpolation |
| `Reflect` | Close to `ColorDodge`. Suits adding glowing objects and bright areas |
| `Freeze` | Inverts the bottom and top images, applies `Reflect`, and inverts the result. Shadows get deeper |
| `Stamp` | Mixes in a way close to an average, adding an embossed-like texture while keeping the intermediate colors |

## Light effects

These are operators that have the same names as the blend modes of image editing software.

| Operator | What it does |
|---|---|
| `LinearDodge` | Adds like `Plus`, but mixes alpha as in the ordinary `Over` |
| `LinearBurn` | Adds and subtracts 1 (white) from the whole. It darkens |
| `ColorDodge` | Divides the bottom image by the inverse of the top image. It lightens toward the color of the top image |
| `ColorBurn` | The opposite of `ColorDodge`. It darkens toward the color of the top image |
| `Overlay` | Becomes `Multiply` or `Screen` depending on the color of the bottom image. Bright and dark areas remain |
| `HardLight` | Becomes `Multiply` or `Screen` depending on the color of the top image. Below 0.5 it darkens, and above 0.5 it lightens |
| `HardMix` | Adds, and turns each channel into pure black or white |
| `LinearLight` | Similar to `HardLight`, but uses `LinearDodge` and `LinearBurn`. The contrast is strong |
| `SoftBurn` | A combination of `ColorBurn` and an inverted `ColorDodge`. It burns toward dark colors while lightening the bottom image a little |
| `SoftDodge` | A combination of `ColorDodge` and an inverted `ColorBurn`. It dodges toward bright colors while darkening the bottom image a little |
| `SoftLight` | Darkens or lightens depending on the color of the top image. It never becomes pure black or white |
| `PegtopLight` | A formula that removes the discontinuity of `SoftLight` at 0.5 |
| `VividLight` | A modified `LinearLight` that preserves primary and intermediate colors |
| `PinLight` | Adds sharp shading that imitates a needle-like light source |

## Copying channels and hue

Without mixing arithmetically, these transfer a channel, or one of hue, saturation, and brightness.

| Operator | What it does |
|---|---|
| `Copy` | The same as `Src`, but does not erase the bottom image where they do not overlap |
| `CopyRed` / `CopyGreen` / `CopyBlue` | Copies that channel of the top image to the bottom image |
| `CopyCyan` / `CopyMagenta` / `CopyYellow` / `CopyBlack` | Likewise copies a CMYK channel |
| `CopyAlpha` | Sets the alpha of the bottom image from the top image: its brightness if the top image has no alpha, or its alpha if it has one |
| `Hue` | Replaces the hue of the bottom image with the hue of the top image |
| `Saturate` | Replaces the saturation of the bottom image with the saturation of the top image |
| `Luminize` | Replaces the brightness of the bottom image with the brightness of the top image |
| `Colorize` | Replaces the hue and saturation of the bottom image with those of the top image. Suits coloring a gray image |

## Others

| Operator | What it does |
|---|---|
| `None` | Composites nothing |
| `ChangeMask` | Makes transparent the pixels of the bottom image that are close in color (within the `-fuzz` range) to the pixels of the top image |
| `Stereo` | Takes red from the top image and green and blue from the bottom image to make a red-blue stereoscopic image |

The official documentation has no explanation of `Replace`, `Intensity`, or `RMSE`.

## Operators that need arguments

The following operators take numeric arguments. You pass them with `-define compose:args=…` (`-set option:compose:args …` works the same).

| Operator | Argument | What it does |
|---|---|---|
| `Dissolve` | Ratio of the top image `[xBOTTOM-RATIO]` | Lowers the opacity of the top image by the ratio and overlays it |
| `Blend` | Ratio of the top image `[xBOTTOM-RATIO]` | Averages the two images according to the ratio and the transparency |
| `Mathematics` | `A,B,C,D` | Mixes with the formula `A*Sc*Dc + B*Sc + C*Dc + D` (`Sc` is the top image and `Dc` is the bottom image) |
| `Modulate` | `BRIGHTNESS[xSATURATION]` | Uses a gray image to change the brightness and saturation of the bottom image |
| `Displace` | `X-SCALE[xY-SCALE][!][%]` | Uses the top image as a map that displaces the bottom image |
| `Distort` | `X-SCALE[xY-SCALE[+X-CENTER+Y-CENTER]][!][%]` | Uses the top image as a map of absolute coordinates. The coordinates are relative to the center of the top image |
| `Blur` | `WIDTH[xHEIGHT[+ANGLE][+ANGLE2]]` | Uses the top image as a map and varies the size of the blur from place to place |
| `SeamlessBlend` | `MAX-ITERATIONSxDISTORTION` | Blends the top image in, using a mask, so that no seam shows. An HDRI build suits it |
| `SaliencyBlend` | `MAX-ITERATIONSxDISTORTION` | For each pixel, picks and mixes the image with more detail. A mask is needed |

We pass 50 to `Dissolve` and check that the opacity of the top image becomes half.

```console
$ magick dst.png src.png -compose Dissolve -define compose:args=50 -composite dissolve.png
$ magick dissolve.png -format 'overlap: %[pixel:p{70,70}]\n' info:
overlap: srgba(232,160,47,0.501961)
$ magick src.png -format 'original: %[pixel:p{70,70}]\n' info:
original: srgba(232,160,47,1)
```

The pixel of the original circle had alpha 1. After `Dissolve` it is about 0.5. If you use `Blur` without passing an argument, a warning `invalid setting 'compose:args'` appears and the bottom image is left unchanged.
