# `-font` / `-pointsize`: choose a font

Drawing text requires a font. `magick -list font` lists the fonts ImageMagick can use.

```console
$ magick -list font | grep -c 'Font:'
107
$ magick -list font | grep 'Font: \(DejaVu\|IPA\)' | tr '\n' ' '
  Font: DejaVu-Sans   Font: DejaVu-Sans-Bold   Font: DejaVu-Sans-Mono   Font: DejaVu-Sans-Mono-Bold   Font: DejaVu-Sans-Mono-Bold-Oblique   Font: DejaVu-Sans-Mono-Oblique   Font: DejaVu-Serif   Font: DejaVu-Serif-Bold   Font: IPAGothic   Font: IPAPGothic
```

A font name is the hyphen-joined form that follows `Font:`. One name corresponds to the location of a file (`glyphs:`) and information about the typeface.

```console
$ magick -list font | grep -A7 'Font: DejaVu-Sans$'
  Font: DejaVu-Sans
    family: DejaVu Sans
    style: Normal
    stretch: Normal
    weight: 400
    metrics: not defined
    glyphs: /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf
    index: 0
```

The environment used here has `DejaVu` and `IPA Gothic`. The number and the names differ by environment.

## `-font`: choose the font

Give `-font` a name from the list, or the path of a font file.

```console
$ magick -size 360x50 xc:white -font DejaVu-Sans-Bold -pointsize 30 -annotate +10+36 'Handbook' bold.png
$ magick -size 360x50 xc:white -font /usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf -pointsize 30 -annotate +10+36 'Handbook' serif.png
$ magick bold.png serif.png -append fonts.png
```

![The word Handbook in DejaVu Sans Bold at the top and in DejaVu Serif at the bottom](../images/fonts.png)

Specifying by name is short and easy to read, but if the fonts differ from environment to environment, the same name may not be found. If you specify by file path, it draws the same typeface in any environment, as long as the font file exists.

**`-font` is a setting that affects only the text drawing that follows, so write it before the drawing operation.** If you write `-annotate` first, the text is drawn in the default font.

## Japanese needs a Japanese font

If you draw Japanese in a font that has no Japanese glyphs, characters are missing. Specify a font that has Japanese glyphs.

```console
$ magick -size 360x50 xc:white -pointsize 28 -annotate +10+36 '日本語の見出し' default.png
$ magick -size 360x50 xc:white -font IPAGothic -pointsize 28 -annotate +10+36 '日本語の見出し' ja.png
$ magick default.png ja.png -append ja-fonts.png
```

![The top is a Japanese heading drawn in the default font, and the glyphs do not appear. The bottom is the same Japanese heading drawn in IPAGothic](../images/ja-fonts.png)

## A font that cannot be found gives a warning

If you give a name that does not exist, a warning appears. The exit status stays 0, and the text is drawn in the default font.

```console
$ magick -size 200x40 xc:white -font NoSuchFont -annotate +10+30 Hello a.png
magick: unable to read font `NoSuchFont' @ warning/annotate.c/RenderType/1027.
$ magick -size 200x40 xc:white -annotate +10+30 Hello b.png
$ magick compare -metric AE a.png b.png null:
0 (0)
```

The image is still made even with the warning, so it is easy to miss in a script. Look at the image to confirm that it has the typeface you intended.

## `-pointsize` and `-density`

`-pointsize` sets the size of the text in points. Unless you set `-density`, 1 point is 1 pixel.

```console
$ magick -pointsize 24 label:Hello size1.png
$ magick -density 144 -pointsize 24 label:Hello size2.png
$ magick identify size1.png size2.png
size1.png PNG 56x35 56x35+0+0 8-bit Grayscale Gray 256c 737B 0.000u 0:00.000
size2.png PNG 111x68 111x68+0+0 8-bit Grayscale Gray 256c 1173B 0.000u 0:00.000
```

With `-density 144`, the size of the image became about twice as large. `-density` is the number of pixels per inch, and at the default of 72, 1 point is 1 pixel.
