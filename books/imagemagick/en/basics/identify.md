# `magick identify`: show information about an image

When you want to know how many pixels and how many bytes an image for your blog has, you do not need to open it. Give `magick identify` a file name, and it answers with one line per image.

```console
$ magick identify scene.png photo.jpg phone.jpg
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
photo.jpg JPEG 320x200 320x200+0+0 8-bit sRGB 11476B 0.000u 0:00.000
phone.jpg JPEG 200x150 200x150+0+0 8-bit sRGB 7779B 0.000u 0:00.000
```

A line holds the following items, from left to right. Reading the `scene.png` line gives this:

| Item | Example | Meaning |
|---|---|---|
| File name | `scene.png` | For a file with several images, it carries `[NUMBER]`, as in `three.gif[0]` |
| Format | `PNG` | The format determined from the contents of the file |
| Size | `320x200` | Width × height, in pixels |
| Page geometry | `320x200+0+0` | The size of the canvas and the position of the image on it (used in [`-crop` / `-trim` / `+repage`: crop an image](../geometry/crop.md)) |
| Bit depth | `8-bit` | Bits per channel |
| Color space | `sRGB` | How colors are represented |
| File size | `6394B` | Bytes on disk |
| Time | `0.000u 0:00.000` | User CPU time and elapsed time |

The format is determined by the first bytes of the file, not by the extension. Even if you name a PNG file `fake.jpg`, `identify` answers `PNG`.

```console
$ cp scene.png fake.jpg
$ magick identify fake.jpg
fake.jpg PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
```

`phone.jpg` is 200×150, but it is a photo taken with the phone held upright. The orientation is stored not in the pixels but in the EXIF item called `Orientation`, and it is not reflected in the size that `identify` shows.

## `-format`: print only the items you need

One line of output is enough for a person to read, but to use it from a script you want only the items you need. If you give `-format` a string with specifiers that start with `%`, it prints in that form.

```console
$ magick identify -format '%f: %wx%h, %b\n' scene.png photo.jpg
scene.png: 320x200, 6394B
photo.jpg: 320x200, 11476B
$ magick identify -format '%[orientation]\n' phone.jpg
RightTop
```

`%f` is the file name, `%w` and `%h` are the width and the height, `%b` is the file size, and `%[orientation]` is the EXIF orientation. [`-format`: extract information with percent escapes](../cli/escapes.md) lists the specifiers you can use. A newline is not added to the end of the output automatically, so write `\n`.

## `-verbose`: print everything

With `-verbose`, tens to hundreds of lines come out, including color statistics, EXIF tags, and the settings of the file. The output is long, so you often narrow it to the lines you need with `grep`.

```console
$ magick identify -verbose phone.jpg | grep -E '^  (Format|Geometry|Colorspace|Orientation|Filesize):|exif:(Make|Model|DateTimeOriginal)'
  Format: JPEG (Joint Photographic Experts Group JFIF format)
  Geometry: 200x150+0+0
  Colorspace: sRGB
  Orientation: RightTop
    exif:DateTimeOriginal: 2026:11:03 14:21:05
    exif:Make: Acme
    exif:Model: Acme Phone 3
  Filesize: 7779B
```

Lines that start with `exif:` are shooting information that stays in the file unless you remove it with `-strip` ([EXIF and orientation](../meta/exif.md)).

## Unreadable files and the number of frames

If you give it a file that cannot be read as an image, it prints an error and exits with status 1.

```console
$ echo hello > notes.dat
$ magick identify notes.dat
identify: no decode delegate for this image format `notes.dat' @ error/constitute.c/ReadImageInternal/739.
```

For a file with several images, such as a GIF or a PDF, one line comes out for each.

```console
$ magick -size 40x30 xc:red xc:green xc:blue three.gif
$ magick identify three.gif
three.gif[0] GIF 40x30 40x30+0+0 8-bit sRGB 2c 0.000u 0:00.000
three.gif[1] GIF 40x30 40x30+0+0 8-bit sRGB 2c 0.000u 0:00.000
three.gif[2] GIF 40x30 40x30+0+0 8-bit sRGB 2c 213B 0.000u 0:00.000
```

`three.gif[0]` to `three.gif[2]` are the three frames, and the number inside `[` `]` counts from 0. The file size appears only on the line of the last frame. The `2c` after the color space is the size of the palette (the number of colors). It is attached to images that have a palette, such as GIFs, to PNGs saved with 256 colors or fewer, and to grayscale images, and it is not attached to ordinary color images with many colors.

**`magick identify` reads the pixels too, not just the header, when you add `-format`.** For a large image where you only want the width and the height, adding `-ping` makes it faster. [Process large images quickly](../performance/large-images.md) shows how to measure it.
