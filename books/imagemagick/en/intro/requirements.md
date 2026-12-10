# Operating environment

Whether ImageMagick can run depends on three things: the combination of OS and CPU, the pixel precision, and the external programs.

## Supported OSes and CPUs

The executables distributed on the official release page are for the following environments. In any other environment, build from source.

| OS | CPU | Form of distribution |
|---|---|---|
| Linux | x86_64, arm64 (for glibc and for musl) | portable tarball |
| Linux | x86_64 | AppImage |
| macOS | arm64 | portable tarball |
| Windows | x86, x64, arm64 | installer, portable 7z |

## Pixel precision: Q8, Q16, and HDRI

The `Q8`, `Q16`, and `Q16-HDRI` in the names of the distributed files describe how ImageMagick holds pixels internally. The number after Q is the number of bits per channel, and HDRI means that values are held as floating-point numbers. The source defines them with the following types.

| Name | Type of one channel | Value range |
|---|---|---|
| Q8 | 8-bit integer | 0 to 255 |
| Q16 | 16-bit integer | 0 to 65535 |
| Q16-HDRI | 32-bit floating-point number | based on 0 to 65535, and can also hold negative and out-of-range values |

Most official builds and packages are Q16 or Q16-HDRI, and ImageMagick 7 enables HDRI by default. You can tell what you have from the `Version` line of `magick -version` (`Q16-HDRI`) and the `Features` line (`HDRI`).

HDRI has smaller calculation errors but uses more memory. The number of bytes one pixel needs is the number of channels multiplied by the size of the type of one channel. For an RGB image in Q16-HDRI, that is 3 channels and 12 bytes.

```console
$ magick -debug cache -size 4000x4000 xc:red null: 2>&1 | grep -o '(Heap Memory, 4000[^)]*)'
(Heap Memory, 4000x4000x3 183.105MiB)
```

`4000x4000x3` is the width, the height, and the number of channels. 183.105 MiB (4000 × 4000 × 3 × 4 bytes) is allocated for the pixels. Non-HDRI Q16 uses 2 bytes per channel, so the same image takes half as much.

Many image formats cannot store values outside the range of 0 to 65535 (for Q16). An HDRI build can hold out-of-range values during intermediate calculations, but it clamps them to the range before writing them. When you need out-of-range values, write to a format that can hold floating-point numbers, such as EXR.

## External programs

For some formats, ImageMagick calls an external program.

Ghostscript (`gs`) is needed to read PDF, PostScript, EPS, and Adobe Illustrator files. It is not needed just to write an image out as a PDF. If it is missing, the reading stage fails.

```console
$ magick scene.png doc.pdf
$ PATH=/usr/local/bin magick identify doc.pdf 2>&1 | sed 's/ -sstdout.*//'
sh: 1: gs: not found
identify: FailedToExecuteCommand `'gs'
```

Video formats are read and written by calling `ffmpeg`. Which program is used for which format is written in the configuration file `delegates.xml`.

Drawing text requires font files. ImageMagick reads fonts with FreeType, and if fontconfig is installed, it can look up the fonts installed on the OS by name. Fonts are explained in [`-font` / `-pointsize`: choose a font](../draw/fonts.md).
