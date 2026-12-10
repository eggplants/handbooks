# Read PDF and SVG

PDF and SVG are vector formats that have no resolution, so when you read them you have to decide the size in pixels. `-density` decides that size.

## PDF

Reading a PDF requires Ghostscript. In case you have no PDF at hand, here we make a three-page PDF with Ghostscript.

```console
$ printf '%%!PS\n/Helvetica findfont 48 scalefont setfont\n20 60 moveto (One) show showpage\n20 60 moveto (Two) show showpage\n20 60 moveto (Three) show showpage\n' > pages.ps
$ gs -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sPAPERSIZE=a7 -sOutputFile=pages.pdf pages.ps
$ magick "pages.pdf[0]" page.png
$ magick identify page.png
page.png PNG 210x297 210x297+0+0 8-bit Grayscale Gray 3010B 0.000u 0:00.000
```

The `[0]` in `pages.pdf[0]` is the page number, counted from 0. An A7 sheet is 210×297 points, and at the default resolution of 72 it became 210×297 pixels as is. To read it larger, write `-density` before the input file name.

```console
$ magick -density 150 "pages.pdf[0]" page150.png
$ magick identify page150.png
page150.png PNG 438x619 438x619+0+0 8-bit Grayscale Gray 5316B 0.000u 0:00.000
```

Rounding 210 × 150 ÷ 72 = 437.5 and 297 × 150 ÷ 72 = 618.75 gives 438×619.

**If you write `-density` after the input, it only attaches a resolution value to the image after it has been read.** The size does not change.

```console
$ magick "pages.pdf[0]" -density 150 late.png
$ magick identify -format '%wx%h, resolution %x\n' late.png
210x297, resolution 150
```

The number of pixels stayed 210×297, and only the resolution value became 150.

### Specifying the page

**If you read a multi-page PDF without specifying a page, only the first page is read.** We confirmed this with ImageMagick 7.1.2-36 and Ghostscript 10.02.1. `magick pages.pdf out-%d.png` wrote only one file, `out-0.png`.

To write out all the pages, specify a page number and read them one by one. You find the number of pages with Ghostscript.

```console
$ gs -q -dNODISPLAY -dNOSAFER -c '(pages.pdf) (r) file runpdfbegin pdfpagecount = quit'
3
$ for n in 0 1 2; do magick -density 100 "pages.pdf[$n]" page-$n.png; done
$ ls page-*
page-0.png
page-1.png
page-2.png
```

### The background becomes transparent

The white background of a PDF page is read as transparent. If you write it to a PNG, you get an image with a transparent background.

```console
$ magick page.png -format '%[pixel:p{0,0}] opaque=%[opaque]\n' info:
graya(0,0) opaque=False
```

When you want a white background, set `-background white` before reading, and add `-alpha remove` after reading.

```console
$ magick -background white "pages.pdf[0]" -alpha remove page-white.png
$ magick page-white.png -format '%[pixel:p{0,0}] opaque=%[opaque]\n' info:
gray(255) opaque=True
```

![An image of an A7 sheet with the word One drawn on it. The background is white](../images/page-white.png)

## SVG

For SVG too, `-density` decides the size. The reference resolution of SVG is 96, so `-density 192` doubles it.

```console
$ magick identify icon.svg
icon.svg SVG 128x128 128x128+0+0 16-bit sRGB 215B 0.000u 0:00.000
$ magick -density 192 -background none icon.svg icon2x.png
$ magick identify icon2x.png
icon2x.png PNG 256x256 256x256+0+0 16-bit sRGB 9956B 0.000u 0:00.000
```

The 128×128 SVG became 256×256. If you change the size at which it is read with `-density`, the outlines stay sharp. If you instead turn it into a PNG and then enlarge it with `-resize 200%`, it gets blurry.

When you read an SVG, the background takes the `-background` color (white by default). To make it transparent, add `-background none` before reading.

```console
$ magick icon.svg -format '%[pixel:p{0,0}]\n' info:
srgba(255,255,255,1)
$ magick -background none icon.svg -format '%[pixel:p{0,0}]\n' info:
srgba(0,0,0,0)
```

To see which SVG renderer you are using, run `magick -list format | grep -i svg`.

```console
$ magick -list format | grep -i -E '^ *(SVG|MSVG|RSVG)\*? ' | cut -c1-90
     MSVG* rw+   ImageMagick's own SVG internal renderer
     RSVG* rw+   Librsvg SVG renderer (RSVG 2.58.0)
      SVG  rw+   Scalable Vector Graphics (RSVG 2.58.0)
```

There is ImageMagick's own `MSVG` and `RSVG`, which uses librsvg. In this environment the description of `SVG` shows `RSVG 2.58.0`, so it is rendered with librsvg.

PDF and SVG carry a risk when a malicious file is handed to you. When you handle untrusted input, restrict reading with `policy.xml` ([`policy.xml`: decide what to allow](../config/policy.md)).
