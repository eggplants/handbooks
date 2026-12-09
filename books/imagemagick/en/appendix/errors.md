# Reading error messages

When something fails or looks off, ImageMagick prints a message to standard error. The messages are in English and look long, but they follow a fixed form. Once you know the form, you know where to read.

## The form of a message

```console
$ magick missing.png out.png
magick: unable to open image 'missing.png': No such file or directory @ error/blob.c/OpenBlob/3727.
```

A message is made of four parts.

| Part | Example | Meaning |
|---|---|---|
| Program name | `magick:` | The command that printed the message. For `identify` or `mogrify`, it is that name |
| Content and target | ``unable to open image 'missing.png': No such file or directory`` | What happened and what it happened to. The target is often enclosed in quotation marks |
| Kind | `@ error/` | `error` is a failure, `warning` is a warning, and `fatal` is a fatal failure |
| Location | `blob.c/OpenBlob/3727` | The source file name, function name, and line number. It changes with the version, so when you search, use the file name and function name as clues |

A warning (`warning`) does not stop processing. The image is written, and the exit status is 0. A failure (`error`) ends with exit status 1. When you pass an option that does not exist, it becomes a fatal failure (`fatal`), and the exit status was 11.

## It cannot be read

When the input file cannot be read, the message changes with the cause.

```console
$ echo 'not an image' > fake.png
$ magick fake.png out.png
magick: improper image header `fake.png' @ error/png.c/ReadPNGImage/3961.
$ echo x > data.unknown
$ magick data.unknown out.png
magick: no decode delegate for this image format `data.unknown' @ error/constitute.c/ReadImageInternal/739.
```

When the file does not exist, you get `unable to open image`, as in the first example. When the extension is right but the contents are different, you get `improper image header`, and when the format cannot be determined, you get `no decode delegate for this image format`. `no decode delegate` is the message for when the component that reads the format (a decoder or an external program) is not found, and it also follows when `policy.xml` forbids the format ([`policy.xml`: decide what to allow](../config/policy.md)). Check the formats that can be read with `magick -list format`.

## The argument is wrong

```console
$ magick scene.png -resize abc out.png
magick: invalid argument for option '-resize' 'abc' at CLI arg 2 @ error/operation.c/CLISimpleOperatorImage/3277.
$ magick scene.png -foo out.png
magick: unrecognized option `-foo' at CLI arg 2 @ fatal/magick-cli.c/ProcessCommandOptions/658.
$ magick scene.png -filter Bessel -resize 50% out.png
magick: unrecognized image filter '-filter' 'Bessel' at CLI arg 2 @ error/operation.c/CLISettingOptionInfo/895.
$ magick scene.png -fx 'u+' out.png
magick: Expected operand after operator at '' @ error/fx.c/TranslateExpression/2868.
```

When an option's argument does not fit the syntax, you get `invalid argument for option`, and an option that does not exist gives `unrecognized option`. When an argument that selects a name is not in the list, the kind of list appears, as in `unrecognized image filter`. Check the names you can choose with `-list`, as in `magick -list filter`. When an `-fx` expression is incomplete, it points out the problem in the expression with `Expected operand after operator`.

The message for a wrong color name differs by option. `-background` accepts only colors, so it gives an `unrecognized color` warning. The same warning can appear several times in one run. `-fill` accepts, besides colors, the file name of an image to use as a pattern. If you get a color name wrong, it tries to read it as an image file name and gives `no decode delegate`.

```console
$ magick scene.png -background nocolor -rotate 10 out.png
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
$ magick scene.png -fill nocolor -draw 'point 1,1' out.png
magick: no decode delegate for this image format `nocolor' @ error/constitute.c/ReadImageInternal/739.
```

## Ending with a warning

A warning can appear after the result image has been written. The exit status is 0, so it looks like a success from a script.

```console
$ magick scene.png -font NoSuchFont -annotate +10+30 Hi out.png
magick: unable to read font `NoSuchFont' @ warning/annotate.c/RenderType/1027.
$ magick scene.png -crop 10x10+500+500 +repage out.png
magick: geometry does not contain image ("10x10+500+500") `scene.png' @ warning/transform.c/CropImage/637.
$ magick identify out.png
out.png PNG 1x1 1x1+0+0 8-bit Grayscale Gray 308B 0.000u 0:00.000
$ head -c 4000 photo.jpg > cut.jpg
$ magick cut.jpg out.png
magick: Premature end of JPEG file `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
magick: Corrupt JPEG data: premature end of data segment `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
$ magick -quiet cut.jpg -format '%wx%h top %[pixel:p{10,10}] bottom %[pixel:p{10,190}]\n' info:
320x200 top srgb(88,162,223) bottom srgb(128,128,128)
```

`unable to read font` is the warning for a font that cannot be found, and the text is drawn in the default font. When `-crop` points outside the image, a `geometry does not contain image` warning appears and the output becomes a 1×1 image. A truncated JPEG prints a `Premature end of JPEG file` warning, keeps its size, and only the top part that could be read becomes the image, with the rest filled with gray (128,128,128). With `-quiet`, warnings are not shown.

**Even with a warning, the exit status stays 0.** `-regard-warnings`, which sets the exit status to 1 on a warning, also took effect only on the color-name warning in what we tried. With the font warning, the `-crop` warning, and the truncated-JPEG warning, the exit status stayed 0. To pick up warnings reliably in a script, capture the standard error output and check whether it has any content.

```console
$ magick -regard-warnings scene.png -background nocolor -rotate 10 out.png
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
$ magick -regard-warnings cut.jpg out.png
magick: Premature end of JPEG file `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
magick: Corrupt JPEG data: premature end of data segment `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
$ magick cut.jpg out.png 2> warnings.txt
$ test -s warnings.txt && echo 'a warning appeared'
a warning appeared
```

## It cannot be written

```console
$ magick scene.png /nonexistent-dir/out.png
magick: unable to open image '/nonexistent-dir/out.png': No such file or directory @ error/blob.c/OpenBlob/3727.
magick: WriteBlob Failed `/nonexistent-dir/out.png' @ error/png.c/MagickPNGError/1308.
$ magick scene.png out.nosuchext
$ magick identify out.nosuchext
out.nosuchext PNG 320x200 320x200+0+0 8-bit sRGB 6606B 0.000u 0:00.000
$ magick scene.png nosuchfmt:out.png
$ ls 'nosuchfmt:out.png'
nosuchfmt:out.png
```

If the output directory does not exist, `unable to open image` is followed by `WriteBlob Failed`. When the extension does not determine the format, it is not an error, and the image is written in the format of the input (PNG here). If the `FORMAT:` prefix is an unknown name, the whole thing is treated as a file name.

## An external program fails

PDF and PostScript are read by Ghostscript. When Ghostscript fails, Ghostscript's own message comes first, followed by ImageMagick's `FailedToExecuteCommand`.

```console
$ printf 'not a pdf\n' > bad.pdf
$ magick bad.pdf out.png 2>&1 | grep -E '^(Error|GPL|magick)' | cut -c1-110
Error: /stackunderflow in --not--
GPL Ghostscript 10.02.1: Unrecoverable error, exit code 1
magick: FailedToExecuteCommand `'gs' -sstdout=%stderr -dQUIET -dSAFER -dBATCH -dNOPAUSE -dNOPROMPT -dMaxBitmap
```

## List

We also gather the messages covered in other chapters. The trailing `@ …` of each message is left out.

| Message | Meaning | Details |
|---|---|---|
| ``no images found for operation `-resize'`` | An operation option was written before reading an image | [Option order: settings and operations](../cli/order.md) |
| `attempt to perform an operation not authorized by the security policy` | A format, file name, or feature forbidden by `policy.xml` was used | [`policy.xml`: decide what to allow](../config/policy.md) |
| `width or height exceeds limit` | The width or height of an image exceeded the limit | [`policy.xml`: decide what to allow](../config/policy.md) |
| `cache resources exhausted` | There is not enough room for the pixel cache (memory, disk) | [`-limit`: set limits on memory and disk](../performance/limits.md) |
| `time limit exceeded` | Processing exceeded the time limit | [`-limit`: set limits on memory and disk](../performance/limits.md) |
| `FailedToExecuteCommand 'gs'` | Ghostscript failed. The PDF is broken, `gs` is missing, or it cannot be run | [Read PDF and SVG](../frames/pdf-svg.md) |
| `no decode delegate for this image format` | The format cannot be determined, there is no component to read the format, or `policy.xml` forbids the format | [Input and output file names](../cli/filenames.md) |
