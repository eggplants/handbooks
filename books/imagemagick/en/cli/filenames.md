# Input and output file names

Of the file names you give `magick`, the last one is the output, and every one before it is an input. A file you wrote last thinking it was an input is overwritten.

```console
$ cp logo.png logo-copy.png
$ magick scene.png logo-copy.png
$ magick identify -format '%f %wx%h\n' logo-copy.png
logo-copy.png 320x200
```

**`magick scene.png logo-copy.png` reads `scene.png` as an input, not an output, and `logo-copy.png` as the output.** Even with no processing options, the last file is written as the output. `logo-copy.png`, which was 128×128, became a copy of `scene.png`.

## `FORMAT:`: name the format explicitly

If you put `FORMAT:` before a file name, you can decide the format without relying on the extension or the contents. When reading, you use it to read raw data that has no header. When writing, you use it to get a format different from the extension and to write to standard output.

```console
$ magick scene.png png:- | magick png:- -resize 50% half.png
$ magick identify half.png
half.png PNG 160x100 160x100+0+0 8-bit sRGB 7148B 0.000u 0:00.000
```

`-` stands for standard input and standard output. The first `magick` wrote a PNG to standard output, and the second `magick` read it from standard input as a PNG and shrank it by half.

Besides the prefixes for formats that read files, there are prefixes that generate images (`xc:`, `gradient:`, `label:`, and `pattern:`). They are explained in [`gradient:` / `xc:` / `pattern:`: generate images](../draw/generate.md).

## `[ ]`: choose the image or region to read

For a file with several images, you can choose which image to read by adding `[ ]` after the file name. The numbers count from 0.

```console
$ magick -size 8x8 xc:red xc:green xc:blue three.gif
$ magick 'three.gif[1]' -format '%[pixel:p{0,0}]\n' info:
srgb(0,128,0)
$ magick 'three.gif[0-1]' -format '%f ' info:
three.gif three.gif
```

`[1]` is the second image, and `[0-1]` is the first two. For a PDF, you use it to choose pages ([Read PDF and SVG](../frames/pdf-svg.md)).

If you write a geometry in `[ ]`, it cuts out a region when reading.

```console
$ magick 'scene.png[100x50+10+20]' -format '%wx%h %g\n' info:
100x50 320x200+10+20
```

It becomes a 100×50 image, but the page geometry `320x200+10+20` keeps a record of where in the original image it was cut out. [`-crop` / `-trim` / `+repage`: crop an image](../geometry/crop.md) shows how to erase it with `+repage`.

The shell sometimes treats `[` and `]` specially, so put them in quotation marks.

## Wildcards

The shell expands a file name that contains `*` or `?`. If you put it in quotation marks, the shell does not expand it, and `magick` expands it itself.

```console
$ magick -size 8x8 xc:red a1.png
$ magick -size 8x8 xc:blue a2.png
$ magick 'a*.png' +append -format '%wx%h\n' info:
16x8
```

`a1.png` and `a2.png` were placed side by side and became a 16×8 image. Letting `magick` do the expansion is useful when you have tens of thousands of files and the shell stops with `Argument list too long`.

## `@LIST`: read from a list of file names

A file name that starts with `@` is treated as a list of names written in that file. The names are separated by spaces and line breaks, so writing one per line is the safe way. Put a name that contains a space in quotation marks.

```console
$ printf 'scene.png\nlogo.png\n' > list.txt
$ magick @list.txt -format '%f\n' info:
scene.png
logo.png
```

The `policy.xml` that the Debian package installs forbids this `@` form ([`policy.xml`: decide what to allow](../config/policy.md)).

## Writing several images

If you write several images to a format that can hold only one, ImageMagick writes numbered files.

```console
$ magick three.gif out.png
$ ls out*
out-0.png
out-1.png
out-2.png
```

You set the form of the numbers by writing `%d` in the file name. You can specify the number of digits, as in `%03d`, and you can change the starting number with `-scene`.

```console
$ magick three.gif frame-%03d.png
$ magick three.gif -scene 5 s-%d.png
$ ls frame-* s-*
frame-000.png
frame-001.png
frame-002.png
s-5.png
s-6.png
s-7.png
```

When you write to a format that puts several images in one file (GIF, PDF, or TIFF) and want to split them into separate files, add `+adjoin`.

```console
$ magick three.gif +adjoin adj.gif
$ ls adj*
adj-0.gif
adj-1.gif
adj-2.gif
```

## `-set filename:`: put image information in the output name

You can put information about the image in the output file name. First make a value with `-set filename:NAME VALUE`, and then retrieve it with `%[filename:NAME]` in the file name.

```console
$ magick scene.png -set filename:size '%wx%h' 'scene-%[filename:size].png'
$ ls scene-*
scene-320x200.png
```

`%wx%h` is a percent escape for the width and the height, explained in [`-format`: extract information with percent escapes](escapes.md).
