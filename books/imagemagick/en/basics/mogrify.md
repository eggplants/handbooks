# `magick mogrify`: process many images at once

You want to make all the photos in a folder the same width. Instead of calling `magick` once per image, give `magick mogrify` a list of files, and it applies the same processing to all of them.

```console
$ mkdir shots
$ cp scene.png photo.jpg shots/
$ magick mogrify -resize 50% shots/*.png shots/*.jpg
$ magick identify shots/scene.png shots/photo.jpg
shots/scene.png PNG 160x100 160x100+0+0 8-bit sRGB 7148B 0.000u 0:00.000
shots/photo.jpg JPEG 160x100 160x100+0+0 8-bit sRGB 4809B 0.000u 0:00.000
```

The usage is the same as `magick`, but you do not write an output file name. The processed result is written back to the original file.

**`magick mogrify` overwrites the original files without asking.** There is no way to undo it, so make a copy first when you are trying it out.

## `-path`: write to another directory

When you want to keep the original files, set the output directory with `-path`.

```console
$ mkdir small
$ magick mogrify -path small -resize 25% scene.png photo.jpg
$ magick identify scene.png small/scene.png
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
small/scene.png PNG 80x50 80x50+0+0 8-bit sRGB 3560B 0.000u 0:00.000
```

`scene.png` stayed at 320×200, and `small/scene.png` was written at 80×50. Create the directory you give to `-path` beforehand. If it does not exist, writing fails.

```console
$ magick mogrify -path no-such-dir -resize 25% scene.png
mogrify: unable to open image 'no-such-dir/scene.png': No such file or directory @ error/blob.c/OpenBlob/3727.
mogrify: WriteBlob Failed `no-such-dir/scene.png' @ error/png.c/MagickPNGError/1308.
```

## `-format`: write in a different format

If you set the output format with `-format`, the command writes new files with the changed extension and leaves the original files as they are.

```console
$ magick mogrify -format webp -quality 80 scene.png photo.jpg
$ ls scene.* photo.*
photo.jpg
photo.webp
scene.png
scene.webp
```

Combined with `-path`, it can write to another directory in another format.

```console
$ magick mogrify -path small -format png photo.jpg
$ ls small
photo.jpg
photo.png
scene.png
```

## How it differs from processing one image at a time

`magick mogrify` does not let you choose the output file names freely. When you want to rename the output, such as making `photo-small.jpg` from `photo.jpg`, call `magick` one image at a time in a shell loop.

```console
$ for f in scene.png photo.jpg; do magick "$f" -resize 25% "small-$f"; done
$ ls small-*
small-photo.jpg
small-scene.png
```

If the processing is the same, the result is the same as with `magick mogrify`. Choose by how you want to name the files.

File name patterns and the ways to specify which image to read (such as `photo.jpg[0]` and `'*.png'`) are collected in [Input and output file names](../cli/filenames.md).
