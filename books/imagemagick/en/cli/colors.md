# Writing colors

The `red` in `-fill red` is one of the formats ImageMagick reads as a color. Every option that takes a color, such as the fill color, the background color, and the border color, accepts the same formats.

```console
$ magick -size 60x40 xc:red xc:'#00ff00' xc:'rgb(0,0,255)' xc:'hsl(60,100%,50%)' xc:gray50 xc:'rgba(255,0,0,0.5)' +append swatches.png
```

![Six squares painted, from the left, with red, #00ff00, rgb(0,0,255), hsl(60,100%,50%), gray50, and rgba(255,0,0,0.5)](../images/swatches.png)

## List of formats

| Format | Example | Meaning |
|---|---|---|
| Color name | `red`, `skyblue` | Specify by name. You can list them with `magick -list color` |
| `#RGB`, `#RRGGBB` | `#0f0`, `#00ff00` | Hexadecimal, with one or two digits per channel |
| `#RRGGBBAA` | `#ff000080` | The last two digits are the opacity |
| `rgb(r,g,b)` | `rgb(0,0,255)` | Integers from 0 to 255. You can also write percentages, as in `rgb(0%,0%,100%)` |
| `rgba(r,g,b,a)` | `rgba(255,0,0,0.5)` | `a` is the opacity from 0 to 1 |
| `hsl(h,s,l)` | `hsl(60,100%,50%)` | Hue (in degrees), saturation, lightness |
| `gray(n)`, `grayN` | `gray(50%)`, `gray50` | Gray. `gray50` is about 50% |
| `transparent`, `none` | `none` | Fully transparent |

`#` and `(` `)` are treated specially by the shell, so put them in quotation marks.

`%[pixel:...]` shows what color was read.

```console
$ magick xc:'hsl(60,100%,50%)' -format '%[pixel:p{0,0}]\n' info:
srgb(255,255,0)
$ magick xc:gray50 -format '%[pixel:p{0,0}]\n' info:
gray(127)
$ magick xc:'#ff000080' -format '%[pixel:p{0,0}]\n' info:
srgba(255,0,0,0.501961)
$ magick xc:none -format '%[pixel:p{0,0}]\n' info:
srgba(0,0,0,0)
```

The 127 for `gray50` is the value written in the color-name table (50% of 255 is 127.5, so it looks like a truncated value). An image made from a color whose name starts with `gray` or `grey` gets the Gray color space, so it is printed in the form `gray(…)`, not `srgb(…)`. Even for the same gray, `#808080` (128) is printed as `srgb(128,128,128)`.

## List of color names

Color names are defined in a list compiled into ImageMagick (the source file `MagickCore/color.c`). `colors.xml` is an optional file for adding names, and the one that ships with the source is a template whose examples are all commented out. `magick -list color` lists the names and values.

```console
$ magick -list color | grep -E '^(SkyBlue|Tomato) '
SkyBlue               srgb(135,206,235)                             SVG X11 XPM
```

Names are not case-sensitive. `skyblue` and `SkyBlue` are the same color.

## `-fuzz`: allow nearby colors

Operations that find pixels by a given color (`-opaque`, `-transparent`, `-trim`, and others) by default target only colors that match exactly. With `-fuzz`, colors that are close are treated as the same color. You specify the value as a percentage of the distance within the color space.

```console
$ magick scene.png -fill red -opaque '#4f9fe0' exact.png
$ magick scene.png -fill red -fuzz 15% -opaque '#4f9fe0' fuzzy.png
$ magick exact.png fuzzy.png +append -resize 50% fuzz.png
```

![The landscape image with the blue of the upper sky painted red: on the left without -fuzz, on the right with -fuzz 15%](../images/fuzz.png)

The sky is a gradient whose color changes gradually from top to bottom. Very few pixels match `#4f9fe0` exactly, so the first image (on the left) hardly changes. In the second (on the right), with `-fuzz 15%`, a range of nearby colors became red.

`-fuzz` is a setting, so it affects every operation written after it, and it continues until you write `-fuzz 0%`.
