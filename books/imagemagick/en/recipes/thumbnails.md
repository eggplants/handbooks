# Make thumbnails in bulk

You want the thumbnails lined up on a list page to be squares of the same size, even when the aspect ratios of the original images vary. We turn a landscape picture, a portrait photo, and a logo with transparent parts into 160×160 JPEGs with the same steps. After that, we try a way to make several sizes from one image and a way to process many images at the same time.

## Prepare the material

We put four images with different aspect ratios in `photos/`.

```console
$ mkdir photos thumbs
$ cp scene.png photos/landscape.png
$ cp phone.jpg photos/portrait.jpg
$ magick scene.png -crop 120x200+100+0 +repage photos/tall.png
$ cp logo.png photos/logo.png
$ magick identify -format '%f: %wx%h, orientation %[orientation]\n' photos/*
landscape.png: 320x200, orientation Undefined
logo.png: 128x128, orientation Undefined
portrait.jpg: 200x150, orientation RightTop
tall.png: 120x200, orientation Undefined
```

The pixels of `portrait.jpg` are a landscape 200×150, and only the EXIF orientation says it is portrait. Before shrinking, fix the orientation with `-auto-orient` ([EXIF and orientation](../meta/exif.md)).

## Crop to a square

`-thumbnail 160x160^` shrinks the image so that both sides are at least 160 pixels. With the `^`, the short side becomes 160 and the long side sticks out. The part that sticks out is cut off, keeping the center, with `-gravity center -extent 160x160` ([`-extent` / `-border` / `-gravity`: canvas and margins](../geometry/canvas.md)).

```console
$ magick photos/portrait.jpg -auto-orient -thumbnail 160x160^ -gravity center -extent 160x160 -quality 85 one.jpg
$ magick identify -format '%f: %wx%h\n' one.jpg
one.jpg: 160x160
```

Whether the image is portrait or landscape, the result is 160×160.

## Apply it to everything in the folder

When you write to JPEG, the transparent parts of the logo turn black unless you specify otherwise. With `-background white -alpha remove -alpha off`, we put it on a white background before writing ([`-alpha` / `-background` / `-flatten`: handle transparency](../color/alpha.md)).

```console
$ magick mogrify -path thumbs -format jpg -auto-orient -thumbnail 160x160^ -gravity center -extent 160x160 -background white -alpha remove -alpha off -quality 85 photos/*
$ magick identify -format '%f: %wx%h\n' thumbs/*
landscape.jpg: 160x160
logo.jpg: 160x160
portrait.jpg: 160x160
tall.jpg: 160x160
```

`-format jpg` changes the format that is written. Even files whose original extension is `.png` are written to `thumbs/` as `.jpg`. We check the result by making a contact sheet of it.

```console
$ magick montage -label '%f' thumbs/*.jpg -tile 4x1 -geometry +6+6 -background '#fffaf0' -depth 8 sheet.png
```

![Four thumbnails lined up in one row. In order: the landscape, the logo, the portrait photo, and the landscape cut into a tall strip; all are squares, with the file name below](../images/thumbs-sheet.png)

## Make several sizes from one image

Sometimes you want a smaller one and a larger one at the same time, besides the one for the list. Read the image only once, shrink a clone inside parentheses, and write it out with `-write` ([The image list and parentheses](../cli/image-list.md)).

```console
$ magick photos/landscape.png \( +clone -thumbnail 200x -write w200.jpg +delete \) \( +clone -thumbnail 100x -write w100.jpg +delete \) -thumbnail 50x w50.jpg
$ magick identify -format '%f: %wx%h\n' w200.jpg w100.jpg w50.jpg
w200.jpg: 200x125
w100.jpg: 100x63
w50.jpg: 50x31
```

Every size is shrunk from the original image. The 100-pixel image is not made by shrinking the 200-pixel image further. The last `-thumbnail 50x` applies to the original image itself and is written as `w50.jpg`.

## Process many images at the same time

When there are many images and the CPU has room to spare, you can run the per-image commands side by side with `xargs -P`. Make the processing of one image into a script that takes one argument.

```console
$ cat > thumb.sh <<'EOF'
#!/bin/sh
# Usage: thumb.sh INPUT-FILE (writes a .jpg with the same name to par/)
name=$(basename "${1%.*}")
magick "$1" -auto-orient -thumbnail 160x160^ -gravity center -extent 160x160 \
  -background white -alpha remove -alpha off -quality 85 "par/$name.jpg"
EOF
$ mkdir par
$ find photos -type f -print0 | xargs -0 -P 4 -n 1 sh thumb.sh
$ ls par
landscape.jpg
logo.jpg
portrait.jpg
tall.jpg
```

The combination of `find -print0` and `xargs -0` does not break even when file names contain spaces. `-P 4` is the number of commands run at the same time. The balance between the number run at the same time and the number of threads each command uses is measured in [Process large images quickly](../performance/large-images.md).
