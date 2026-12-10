# Sample images

Every example in this book starts from a directory that holds the same five files. The `scene.png` and `phone.jpg` in the examples are files in that directory. When you try things on your own machine, you can make the same files with the commands in this appendix.

| File | Contents |
|---|---|
| `scene.png` | A picture of a landscape. 320×200, with no transparency, made of 700 colors |
| `photo.jpg` | `scene.png` made into a JPEG at quality 92 |
| `phone.jpg` | A part of `scene.png` (150×200), saved sideways (200×150) with the EXIF orientation set to 6. It contains a device model, shooting conditions, and location information (35 degrees north, 135 degrees east) |
| `logo.png` | A blue rounded badge with a white letter A drawn on a transparent background. 128×128 |
| `icon.svg` | A hand-written vector image. A blue rounded square of 128×128 with one yellow circle |

The device model and the location information in `phone.jpg` are made-up values added for the examples.

## Make the same files

Make a working directory and run the commands in order. `scene.png` is drawn by overlaying shapes on a gradient background. We assume that the font used here (`DejaVu-Sans-Bold`) and `exiftool` are also available on your machine.

```console
$ mkdir fx
$ cd fx
$ magick -size 320x200 gradient:'#4f9fe0-#fbeed2' \
  -fill white -draw 'ellipse 70,36 26,9 0,360' -draw 'ellipse 92,30 20,8 0,360' -draw 'ellipse 52,32 16,7 0,360' \
  -fill '#ffd23f' -draw 'circle 244,56 244,34' \
  -fill '#8fc9a0' -draw 'polygon 0,132 60,98 120,124 190,90 260,120 320,102 320,200 0,200' \
  -fill '#4f9a55' -draw 'polygon 0,164 80,136 150,154 230,130 320,152 320,200 0,200' \
  -fill '#f4efe6' -draw 'rectangle 58,132 112,170' \
  -fill '#c0392b' -draw 'polygon 52,132 85,106 118,132' \
  -fill '#7b4a2d' -draw 'rectangle 80,148 92,170' \
  -fill '#7ec8f0' -draw 'rectangle 64,140 74,150' -draw 'rectangle 98,140 106,150' \
  -fill '#6b4423' -draw 'rectangle 212,142 218,170' \
  -fill '#2f7d32' -draw 'circle 215,130 215,112' \
  -stroke '#5b3a1e' -strokewidth 1 \
  -draw 'line 126,152 126,172' -draw 'line 134,152 134,172' -draw 'line 142,152 142,172' \
  -draw 'line 150,152 150,172' -draw 'line 158,152 158,172' -draw 'line 166,152 166,172' \
  -draw 'line 124,158 168,158' -draw 'line 124,166 168,166' \
  -alpha off -depth 8 -strip scene.png
```

`photo.jpg` and `phone.jpg` are made from `scene.png`. For `phone.jpg`, the picture is laid on its side with `-rotate -90`, and then the orientation and the shooting information are written with `exiftool`.

```console
$ magick scene.png -quality 92 -strip photo.jpg
$ magick scene.png -crop 150x200+30+0 +repage -rotate -90 -quality 92 -strip phone.jpg
$ exiftool -q -overwrite_original -Orientation#=6 -Make=Acme -Model='Acme Phone 3' \
  -DateTimeOriginal='2026:11:03 14:21:05' -ExposureTime=1/250 -FNumber=1.8 -ISO=64 \
  -GPSLatitudeRef=N -GPSLatitude=35.0 -GPSLongitudeRef=E -GPSLongitude=135.0 phone.jpg
$ magick -size 128x128 xc:none -fill '#3f7bdc' -draw 'roundrectangle 8,8 119,119 24,24' \
  -font DejaVu-Sans-Bold -pointsize 84 -fill white -gravity center -annotate +0+4 'A' -depth 8 -strip logo.png
$ cat > icon.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <rect x="8" y="8" width="112" height="112" rx="24" fill="#3f7bdc"/>
  <circle cx="64" cy="64" r="30" fill="#ffd23f"/>
</svg>
EOF
```

We check byte by byte whether the files we made are the same as the files used in the examples of this book.

```console
$ for f in scene.png photo.jpg phone.jpg logo.png icon.svg; do cmp $f ../$f && echo "$f: same"; done
scene.png: same
photo.jpg: same
phone.jpg: same
logo.png: same
icon.svg: same
$ cd ..
```

## ICC profiles and policy templates

The following files are in the `config/` directory of the ImageMagick source. In the examples of this book, we copy them into the working directory and use them.

| File | Contents |
|---|---|
| `sRGB.icm` | The ICC profile for sRGB |
| `cmyk.icm` | The ICC profile for CMYK |
| `policy-open.xml`, `policy-limited.xml`, `policy-secure.xml`, `policy-websafe.xml` | Templates for `policy.xml` |

The profiles were used in the chapter on color ([`-colorspace` / `-profile`: color spaces and profiles](../color/colorspace.md)), and the templates in the chapter on configuration ([`policy.xml`: decide what to allow](../config/policy.md)).

## Built-in images and generated images

ImageMagick has images built in that you can use without any file. Put a `:` at the end of the name and write it as an input file name.

```console
$ magick montage rose: logo: wizard: granite: netscape: -tile 5x1 -geometry 120x120+6+6 -background '#fffaf0' -depth 8 builtin.png
$ for s in rose: logo: wizard: granite: netscape:; do magick $s -format "$s %wx%h\n" info:; done
rose: 70x46
logo: 640x480
wizard: 480x640
granite: 128x128
netscape: 216x144
```

![The five built-in images in one row. From the left: a photo of a red rose, the ImageMagick logo with a wizard and text, a wizard at a drafting table, a pattern like gray stone, and a grid of color swatches](../images/builtin.png)

The images above are, from the left, `rose:`, `logo:`, `wizard:`, `granite:`, and `netscape:`. The sizes are 70×46 for `rose:`, 640×480 for `logo:`, 480×640 for `wizard:`, 128×128 for `granite:`, and 216×144 for `netscape:`.

Images you make by specifying the size and color are covered in [`gradient:` / `xc:` / `pattern:`: generate images](../draw/generate.md) and [`-annotate` / `label:` / `caption:`: draw text](../draw/text.md).
