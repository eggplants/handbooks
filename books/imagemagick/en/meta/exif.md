# EXIF and orientation

A smartphone photo holds, besides the pixels, the date and time it was taken, the device model, the orientation, and location information. These live in an area of the file called EXIF, and you cannot notice them just by looking at the image. For a photo you put on a blog, you find out what is in it and decide what to keep and what to remove.

## Read the EXIF

If you pass `%[EXIF:*]` to `-format`, you get a list of the EXIF tags.

```console
$ magick identify -format '%[EXIF:*]' phone.jpg
exif:ColorSpace=65535
exif:ComponentsConfiguration=...
exif:DateTimeOriginal=2026:11:03 14:21:05
exif:ExifOffset=158
exif:ExifVersion=0232
exif:ExposureTime=1/250
exif:FlashPixVersion=0100
exif:FNumber=9/5
exif:GPSInfo=296
exif:GPSLatitude=35/1,0/1,0/1
exif:GPSLatitudeRef=N
exif:GPSLongitude=135/1,0/1,0/1
exif:GPSLongitudeRef=E
exif:GPSVersionID=....
exif:Make=Acme
exif:Model=Acme Phone 3
exif:Orientation=6
exif:PhotographicSensitivity=64
exif:ResolutionUnit=1
exif:XResolution=1/1
exif:YCbCrPositioning=1
exif:YResolution=1/1
```

Each line has the form `exif:TAG-NAME=VALUE`. The sample `phone.jpg` holds the device (`Make`, `Model`), the date and time it was taken (`DateTimeOriginal`), and the orientation (`Orientation`), as well as location information (`GPSLatitude`, `GPSLongitude`). The location values are made up, at 35 degrees north and 135 degrees east. The values are written as degrees, minutes, and seconds, each as a fraction.

When you want just one tag, specify the tag name, as in `%[exif:Model]`.

```console
$ magick identify -format '%[exif:Model], %[exif:DateTimeOriginal]\n' phone.jpg
Acme Phone 3, 2026:11:03 14:21:05
```

ImageMagick keeps the EXIF as one of its profiles. Its size appears in the output of `-verbose`.

```console
$ magick identify -verbose phone.jpg | grep 'Profile-'
    Profile-exif: 416 bytes
```

## Fix the orientation

`phone.jpg` is a landscape 200×150 image, but it is a photo taken with the smartphone held upright. The pixels are stored in landscape orientation, and the `Orientation` in the EXIF records the direction to turn it to view it.

```console
$ magick identify -format '%[orientation] (EXIF value is %[exif:Orientation]), %wx%h\n' phone.jpg
RightTop (EXIF value is 6), 200x150
```

`RightTop` is the name of the EXIF value 6. `magick -list orientation` lists the names of the values 1 to 8 in order as `TopLeft`, `TopRight`, `BottomRight`, `BottomLeft`, `LeftTop`, `RightTop`, `RightBottom`, and `LeftBottom`. 1, `TopLeft`, is the orientation in which you view it without turning it.

`-auto-orient` turns the pixels as recorded and sets `Orientation` back to `TopLeft` ([`-rotate` / `-flip` / `-flop`: rotate and mirror](../geometry/rotate.md)).

```console
$ magick phone.jpg -auto-orient upright.jpg
$ magick identify -format '%[orientation] (EXIF value is %[exif:Orientation]), %wx%h\n' upright.jpg
TopLeft (EXIF value is 1), 150x200
```

When you want to rewrite only the record without turning the pixels, use `-orient`. Use it on a file whose pixels are already in the right orientation but whose record is still the old one.

```console
$ magick phone.jpg -orient TopLeft recorded.jpg
$ magick identify -format '%[orientation], %wx%h\n' recorded.jpg
TopLeft, 200x150
```

The pixels stayed at 200×150, and only the orientation record became `TopLeft`.

## Remove the EXIF

When you want to remove the device and location information from a photo for the web, use `-strip`. It removes color profiles and comments along with the EXIF.

```console
$ magick phone.jpg -strip stripped.jpg
$ magick identify -format '%[exif:*]' stripped.jpg | wc -l
0
$ magick identify -verbose stripped.jpg | grep -c 'Profile-' || true
0
```

`stripped.jpg` has 0 lines of EXIF and no profiles either.

**`-strip` also removes the color profile.** For a photo whose color reproduction you want to keep, remove only the EXIF. Give `+profile` the name of the profile to remove.

```console
$ magick phone.jpg -profile sRGB.icm withicc.jpg
$ magick identify -verbose withicc.jpg | grep 'Profile-'
    Profile-exif: 416 bytes
    Profile-icc: 3212 bytes
$ magick withicc.jpg +profile exif noexif.jpg
$ magick identify -verbose noexif.jpg | grep 'Profile-'
    Profile-icc: 3212 bytes
```

`+profile exif` removes only the EXIF and keeps the color profile. How color profiles are handled is explained in [`-colorspace` / `-profile`: color spaces and profiles](../color/colorspace.md).

### Fix the orientation before removing it

A photo whose EXIF has been removed loses its orientation record as well. A photo whose pixels are stored sideways appears on its side after the removal. Before removing, turn the pixels with `-auto-orient`.

```console
$ magick phone.jpg -auto-orient -strip -resize 100x web.jpg
$ magick identify -format '%wx%h, orientation %[orientation], location %[exif:*]\n' web.jpg
100x133, orientation Undefined, location
```

The image became a portrait 100×133, and neither the orientation record nor the location information remains.

Even if you write `-strip` before `-auto-orient`, in 7.1.2-36 the pixels are still turned. This is because the orientation at the time of reading stays in the in-memory image after `-strip`. On the other hand, if you apply `-auto-orient` to a file that already has no EXIF, nothing happens, since there is no orientation record.

```console
$ magick phone.jpg -strip -auto-orient first.jpg
$ magick stripped.jpg -auto-orient again.jpg
$ magick identify -format '%f: %wx%h\n' first.jpg again.jpg
first.jpg: 150x200
again.jpg: 200x150
```

You can fix the orientation only when you read a file that still has its EXIF. Applying `-auto-orient` later to a file whose EXIF has been removed does not fix it. `-thumbnail` also removes the EXIF from the result, so fix the orientation first ([`-filter` / `-thumbnail` / `-sample`: choose the quality and speed of shrinking](../geometry/resize.md)).

## Rewrite the EXIF

A specification that names a tag and gives it a value, such as `-set exif:Artist`, is not reflected in the output.

```console
$ magick phone.jpg -set exif:Artist alice artist.jpg
$ magick identify -format '%[exif:*]' artist.jpg | grep -c Artist || true
0
```

When you want to rewrite a tag, use a dedicated tool for handling EXIF, such as `exiftool`.
