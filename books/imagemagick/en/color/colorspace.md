# `-colorspace` / `-profile`: color spaces and profiles

You want to make a photo black and white. Adding `-colorspace Gray` changes the color space to grayscale.

```console
$ magick photo.jpg -colorspace Gray gray.jpg
$ magick identify -format '%f: %[colorspace]\n' photo.jpg gray.jpg
photo.jpg: sRGB
gray.jpg: Gray
```

A color space is the coordinate system for representing a color with numbers. In RGB, a color is represented by three values, red, green, and blue. In grayscale, it is one value, the brightness, and in CMYK it is four values, cyan, magenta, yellow, and black. `-colorspace` changes that coordinate system and recalculates the pixel values.

```console
$ magick -list colorspace | tr '\n' ' '
Adobe98 CAT02LMS CIELab CMY CMYK DisplayP3 Gray HCL HCLp HSB HSI HSL HSV HWB Jzazbz Lab LCH LCHab LCHuv LinearGray LMS Log Luv OHTA Oklab Oklch ProPhoto Rec601YCbCr Rec709YCbCr RGB scRGB sRGB Transparent xyY XYZ YCbCr YDbDr YCC YIQ YPbPr YUV
```

The color spaces ImageMagick knows are shown above. The ones you will use often are `sRGB`, `Gray`, and `CMYK`, plus `RGB`, which is explained later.

## `Gray`: make it black and white

The formula that `-colorspace Gray` uses is Rec709Luma, which mixes 21.3% red, 71.5% green, and 7.2% blue. The human eye is sensitive to green, so green carries the most weight.

```console
$ magick xc:'#ff8000' -colorspace Gray -format '%[pixel:p{0,0}]\n' info:
gray(57.1637%)
$ magick xc:'#ff8000' -grayscale Rec709Luma -format '%[pixel:p{0,0}]\n' info:
gray(57.1637%)
```

`-grayscale METHOD` does the same conversion and lets you choose the method. `-colorspace Gray` is the same as this `Rec709Luma`.

## `sRGB` and `RGB`: watch the names

Most of the values in image files are `sRGB`. They have a correction applied to the amount of light so that the steps in brightness look natural to the human eye. The values with that correction removed, proportional to the amount of light, are called `RGB` (linear RGB).

**In ImageMagick 7, `RGB` is the linear amount of light.** Going by the name alone, it looks like ordinary RGB, so be careful.

```console
$ magick xc:'gray(50%)' -colorspace RGB -format '%[pixel:p{0,0}]\n' info:
rgb(21.4041%,21.4041%,21.4041%)
$ magick xc:'gray(50%)' -colorspace RGB -colorspace sRGB -format '%[pixel:p{0,0}]\n' info:
srgb(50%,50%,50%)
```

`gray(50%)` is a mid-brightness gray in `sRGB`. Converted to linear, it has only about 21% of the amount of light. Returning to `-colorspace sRGB` gives back the original value.

![A 50% gray in sRGB corresponds to about 21% of the amount of light in linear RGB. The linear value is much smaller than the sRGB value](../images/linear-srgb.svg)

For operations that mix pixels together, such as shrinking and blurring, calculating on the linear values is the correct way to mix light. If you do not go linear, black-and-white stripes get too dark. [`-filter` / `-thumbnail` / `-sample`: choose the quality and speed of shrinking](../geometry/resize.md) showed an example that inserts `-colorspace RGB`.

## `CMYK`: colors for printing

A print shop may ask for an image in CMYK.

```console
$ magick photo.jpg -colorspace CMYK cmyk.tif
$ magick identify cmyk.tif
cmyk.tif TIFF 320x200 320x200+0+0 8-bit CMYK 256278B 0.000u 0:00.000
$ magick photo.jpg -format '%[pixel:p{10,10}]\n' info:
srgb(88,162,223)
$ magick cmyk.tif -colorspace sRGB -depth 8 -format '%[pixel:p{10,10}]\n' info:
srgb(88,162,223)
```

Returning to `sRGB` gave back the original pixel values (`-depth 8` rounds the values to 8-bit integers for output, and it is explained in [`-depth` / `-colors` / `-dither`: bit depth and color reduction](depth.md)). `-colorspace CMYK` is a mechanical conversion by formula, and the values return to the same numbers after a round trip. It does not consider how the ink of a printing press behaves, however, so the colors of the printed result do not match. To match printed colors, use the ICC profiles described next.

## `-profile`: convert with an ICC profile

An ICC profile is a file that records how colors appear on each device. With `-profile`, you can convert colors according to the profile. Here we put `sRGB.icm` (sRGB) and `cmyk.icm` (CMYK), public-domain files from the `config/` directory of the ImageMagick source, in the working directory and use them.

```console
$ magick photo.jpg -profile sRGB.icm -profile cmyk.icm print.tif
$ magick identify -verbose print.tif | grep -E '^  Colorspace|Profile-icc|icc:description'
  Colorspace: CMYK
    Profile-icc: 961644 bytes
    icc:description: Chemical proof
```

We wrote `-profile` twice. **When an image has no profile, the first `-profile` only attaches the tag "this image is sRGB", and it does not convert.** The second converts from the attached profile to the CMYK profile. `photo.jpg` has no profile, so you have to write it this way.

When you turn an sRGB image into CMYK, colors that CMYK cannot represent may appear. Check by a round trip.

```console
$ magick print.tif -profile cmyk.icm -profile sRGB.icm -depth 8 back.png
$ magick back.png -format '%[pixel:p{10,10}]\n' info:
srgb(94,159,205)
```

The pixel that was `srgb(88,162,223)` came back as another value. The range of colors CMYK can represent (the gamut) is narrower than sRGB, and colors that do not fit are moved to nearby colors. A conversion with ICC takes even this difference in gamut into the calculation.

## Removing profiles

A profile is embedded in the file and carried around with it. `cmyk.icm` is as large as 961,644 bytes, so with a small image the profile is larger than the image itself. For web images, you often remove it with `-strip`.

```console
$ magick print.tif -strip stripped.tif
$ magick identify -verbose stripped.tif | grep -c 'Profile-icc' || true
0
```

Once you remove the profile, however, how the colors are interpreted is left to the software that displays the image. For an `sRGB` photo, most software treats it as `sRGB`, so it is not a problem. For photos for printing or with a wide gamut, convert to `sRGB` first and then remove the profile.
