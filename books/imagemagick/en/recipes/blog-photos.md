# Prepare photos for a blog

If you put a photo taken with a smartphone on a blog as it is, four things go wrong. Depending on the viewing environment it shows up sideways, it is larger than it needs to be, the place where it was taken is made public, and the file is heavy. A single command fixes all of them.

## Prepare the material

We have no photo at hand, so we enlarge the sample `phone.jpg` (200×150) 12 times, add noise, and make a 2400×1800 JPEG that resembles a smartphone photo.

```console
$ magick -seed 7 phone.jpg -resize 1200% -attenuate 0.3 +noise Gaussian -quality 95 shot.jpg
$ magick identify -format '%f: %wx%h, %b\n' shot.jpg
shot.jpg: 2400x1800, 2.89331MB
$ exiftool -s -Orientation -Model -GPSLatitude -GPSLongitude shot.jpg
Orientation                     : Rotate 90 CW
Model                           : Acme Phone 3
GPSLatitude                     : 35 deg 0' 0.00" N
GPSLongitude                    : 135 deg 0' 0.00" E
```

`shot.jpg` keeps its pixels as a landscape 2400×1800, and its EXIF records the orientation "rotate 90 degrees clockwise to display". The device that took it and the location information are attached as well. How to read EXIF is explained in [EXIF and orientation](../meta/exif.md).

## Tidy up with one command

```console
$ magick shot.jpg -auto-orient -resize '1200x>' -strip -interlace Plane -sampling-factor 4:2:0 -quality 82 web.jpg
```

The roles of the options are as follows.

| Option | Role |
|---|---|
| `-auto-orient` | Rotates the pixels to match the EXIF orientation and removes the orientation record |
| `-resize '1200x>'` | Shrinks only when the width exceeds 1200 pixels. Smaller images are left as they are |
| `-strip` | Removes EXIF (including location information), color profiles, and comments |
| `-interlace Plane` | Makes a progressive JPEG. While loading, a blurry version of the whole image shows first |
| `-sampling-factor 4:2:0` | Thins the color information to make the file smaller |
| `-quality 82` | Sets the quality. 82 is the value chosen for this example, and you adjust it to the photo |

The details of each are in [EXIF and orientation](../meta/exif.md), [`-resize`: change the size](../basics/resize.md), and [JPEG](../formats/jpeg.md).

We check whether it was fixed.

```console
$ magick identify -format '%f: %wx%h, orientation %[orientation], quality %Q, %b\n' shot.jpg web.jpg
shot.jpg: 2400x1800, orientation RightTop, quality 95, 2.89331MB
web.jpg: 1200x1600, orientation Undefined, quality 82, 131659B
$ exiftool -s -Orientation -Model -GPSLatitude web.jpg
$ magick identify -verbose web.jpg | grep Interlace
  Interlace: JPEG
```

`web.jpg` became a portrait image of 1200×1600, and the file shrank from 2.9MB to about 130KB. The orientation record is gone, and `exiftool` prints nothing. Neither the location information nor the device remains. The 130KB here is a value for a material made by enlarging and adding noise, and with a real photo it changes with the content of the picture.

```console
$ magick \( shot.jpg -resize x240 \) \( web.jpg -resize x240 \) -bordercolor white -border 8 -background white +append compare.png
```

![On the left, the original photo as seen in a viewing environment that does not read EXIF, lying sideways. On the right, the tidied photo, standing upright](../images/blog-compare.png)

## Process many at once

To apply the same processing to the photos in a folder, add `-path` to `magick mogrify`. With `-path`, the original files do not change, and the results are written with the same names in the folder you specify ([`magick mogrify`: process many images at once](../basics/mogrify.md)).

```console
$ mkdir -p src web
$ cp shot.jpg src/a.jpg
$ cp photo.jpg src/b.jpg
$ magick mogrify -path web -auto-orient -resize '1200x>' -strip -interlace Plane -sampling-factor 4:2:0 -quality 82 src/*.jpg
$ magick identify -format '%f: %wx%h, %b\n' src/*.jpg web/*.jpg
a.jpg: 2400x1800, 2.89331MB
b.jpg: 320x200, 11476B
a.jpg: 1200x1600, 131659B
b.jpg: 320x200, 5779B
```

`b.jpg` was only 320 pixels wide to begin with, so it was not shrunk, and only `-strip` and recompression were applied. With `-resize 1200x`, without the `>`, this image would be stretched to 1200 pixels.

## Convert the color profile before removing it

`-strip` also removes the color profile. For an sRGB photo, the colors do not change when you remove it, because on the web an image without a profile is normally treated as sRGB.

For a photo that has a profile for another color space, convert it to sRGB first and then remove the profile with `-strip`. As an example of a photo with a profile, we make a CMYK JPEG, process it in two orders, and compare the results with the original `photo.jpg`. How to get `sRGB.icm` and `cmyk.icm` is explained in [`-colorspace` / `-profile`: color spaces and profiles](../color/colorspace.md).

```console
$ magick photo.jpg -profile sRGB.icm -profile cmyk.icm -quality 92 cmyk.jpg
$ magick cmyk.jpg -profile sRGB.icm -strip ok.jpg
$ magick cmyk.jpg -strip -profile sRGB.icm bad.jpg
$ magick identify -format '%f: %[colorspace]\n' cmyk.jpg ok.jpg bad.jpg
cmyk.jpg: CMYK
ok.jpg: sRGB
bad.jpg: CMYK
$ magick compare -metric RMSE ok.jpg photo.jpg null:
1602.31 (0.0244497)
$ magick compare -metric RMSE bad.jpg photo.jpg null:
39304.3 (0.599745)
```

`ok.jpg`, converted first with `-profile sRGB.icm`, became sRGB and differs little from the original `photo.jpg` (the value in parentheses is normalized to 0 to 1, about 0.02). `bad.jpg`, to which `-strip` was applied first, tried to convert after the profile was gone, so it stayed CMYK and differs a lot (about 0.6). **Write `-strip` after the operations that convert colors.**
