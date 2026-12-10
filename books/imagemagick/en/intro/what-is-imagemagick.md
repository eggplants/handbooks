# What ImageMagick is

ImageMagick is a software suite for converting, editing, and compositing images. It can change formats, resize, overlay several images, and draw text, either from the command line or as a program library.

It is developed by ImageMagick Studio LLC, a nonprofit organization. The first version was released in 1990, and the core is written in C. The source is public at <https://github.com/ImageMagick/ImageMagick>.

The license is the ImageMagick License. It is free to use for individuals and companies, commercially or not. When you redistribute it, you must include a copy of the license and credit ImageMagick Studio LLC. It does not require you to publish source code, and the text of the license says it is compatible with GPL v3.

## Components

ImageMagick has several entry points on top of the same core.

![The magick command, MagickWand, MagickCore, the per-format coders, and external delegates are stacked in layers](../images/components.svg)

The core of the processing that reads, writes, and edits images is in MagickCore, a C library. MagickWand is a higher-level C library built on top of it, and the implementation of the command-line `magick` is also inside MagickWand. From C++ you use Magick++, and from Perl you use PerlMagick.

Reading and writing each format is handled by coders (C files under `coders/`). A format that uses an external library, such as PNG or JPEG, calls that library as a delegate. Some formats, such as PDF and PostScript, hand the work to an external program (Ghostscript). You can list the supported formats with `magick -list format`.

```console
$ magick -list format | head -n 8
   Format  Mode  Description
-------------------------------------------------------------------------------
      3FR  r--   Hasselblad CFV/H3D39II Raw Format (0.21.2-Release)
      3G2  r--   Media Container
      3GP  r--   Media Container
        A* rw+   Raw alpha samples
      AAI* rw+   AAI Dune image
       AI  rw-   Adobe Illustrator CS2
```

The three characters in the `Mode` column mean, from left to right, readable (`r`), writable (`w`), and able to hold several images in one file (`+`). A `*` after a format name means the format can read and write in-memory data directly, without a file.

## `magick` and the old command names

In ImageMagick 7, the commands are merged into `magick`. Up to ImageMagick 6, there was a separate command for each purpose. In 7, the old names such as `convert` and `identify` remain as symbolic links to `magick`. The name of the link decides which function it runs as.

```console
$ readlink "$(command -v identify)"
magick
$ identify scene.png
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
$ magick identify scene.png
scene.png PNG 320x200 320x200+0+0 8-bit sRGB 6394B 0.000u 0:00.000
```

Both ways of writing give the same result. Writing the subcommand name as the first argument to `magick` is the standard form in 7, and this book uses it.

| Command | Role |
|---|---|
| `magick` | Reads, edits, and writes images (the former `convert`) |
| `magick identify` | Shows information about an image |
| `magick mogrify` | Edits images and replaces the original files |
| `magick composite` | Overlays two images |
| `magick montage` | Lines up several images into one |
| `magick compare` | Measures the difference between two images |
| `magick stream` | Reads the pixels of an image row by row and writes them out as raw data |
| `magick conjure` | Runs a script in MSL (Magick Scripting Language) |
| `magick display` / `magick animate` / `magick import` | Display an image, play an animation, and capture the screen (they need an X server) |

`convert` is deprecated in ImageMagick 7. Running it prints a warning to standard error.

```console
$ convert scene.png converted.png
WARNING: The convert command is deprecated in IMv7, use "magick" instead of "convert" or "magick convert"

```

Only a warning is printed; the conversion itself still runs. A command from an article written for ImageMagick 6 often works if you replace the leading `convert` with `magick`. Some options give different results in 7, though ([Migrating from ImageMagick 6](../appendix/migration.md) in the appendix). Depending on the package your OS ships, the installed version may be ImageMagick 6, with no `magick` at all. To check the version you installed, use the steps in [Installing ImageMagick](install.md).
