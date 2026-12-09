# Magick++: use it from C++

You want to build the process of shrinking and saving uploaded photos into a C++ server. If you use Magick++ instead of launching a command, you hold the image as an object called `Magick::Image` and can call operations such as `-resize` as methods.

## The first program

We write a program that turns a smartphone photo into a thumbnail 100 pixels wide. It fixes the orientation, removes the shooting information, and writes a JPEG at quality 80.

```console
$ cat > thumb.cpp <<'EOF'
#include <Magick++.h>
#include <iostream>

int main(int argc, char **argv)
{
  Magick::InitializeMagick(*argv);
  if (argc != 3) {
    std::cerr << "usage: thumb INPUT OUTPUT" << std::endl;
    return 2;
  }
  try {
    Magick::Image image;
    image.read(argv[1]);
    image.autoOrient();
    image.resize(Magick::Geometry("100x"));
    image.strip();
    image.quality(80);
    image.write(argv[2]);
    std::cout << image.columns() << "x" << image.rows() << std::endl;
  } catch (Magick::Exception &error) {
    std::cerr << "error: " << error.what() << std::endl;
    return 1;
  }
  return 0;
}
EOF
```

Call `Magick::InitializeMagick` once, first. Pass `*argv` along with it to give it the location of the executable. An image is a `Magick::Image` object: you read it with `read`, process it with methods, and write it with `write`. To `Magick::Geometry` you can pass a string in the same format as on the command line.

Have `Magick++-config` print the options for compiling.

```console
$ Magick++-config --cxxflags --libs
-I/usr/local/include/ImageMagick-7 -fopenmp -DMAGICKCORE_HDRI_ENABLE=1 -DMAGICKCORE_QUANTUM_DEPTH=16 -DMAGICKCORE_CHANNEL_MASK_DEPTH=32
-L/usr/local/lib -lMagick++-7.Q16HDRI -lMagickWand-7.Q16HDRI -lMagickCore-7.Q16HDRI
$ g++ -std=c++17 thumb.cpp -o thumb $(Magick++-config --cxxflags --libs)
$ ./thumb phone.jpg cpp.jpg
100x133
```

The `Q16HDRI` in the library names is the build configuration (Q16, 16 bits per channel, and HDRI). A different build changes the names, so do not write the options by hand; have `Magick++-config` print them. `pkg-config --cflags --libs Magick++-7.Q16HDRI` also gives the same options.

## It gives the same result as the command

We do the same processing with a command and compare the results.

```console
$ magick phone.jpg -auto-orient -resize 100x -strip -quality 80 cli.jpg
$ cmp cpp.jpg cli.jpg && echo 'identical byte for byte'
identical byte for byte
```

`cpp.jpg`, written by the C++ program, was identical byte for byte to `cli.jpg` from the command. The Magick++ methods call the same processing as the command's options. You can carry over the result of a process you tried with a command into a program as it is.

## Exceptions: warnings are exceptions too

Magick++ reports failures in reading and writing with exceptions. Of the exception classes, `Magick::Error` and `Magick::Warning` derive from the base class `Magick::Exception`. A failure such as a missing file is an `Error`, and a case where the image could be read but had a problem is a `Warning`.

We use a truncated JPEG to tell the two apart.

```console
$ head -c 4000 photo.jpg > cut.jpg
$ cat > check.cpp <<'EOF'
#include <Magick++.h>
#include <iostream>

int main(int argc, char **argv)
{
  Magick::InitializeMagick(*argv);
  Magick::Image image;
  try {
    image.read(argv[1]);
    std::cout << "read: no exception" << std::endl;
  } catch (Magick::Warning &warning) {
    std::cout << "warning: " << warning.what() << std::endl;
  } catch (Magick::Error &error) {
    std::cout << "error: " << error.what() << std::endl;
    return 1;
  }
  std::cout << "size: " << image.columns() << "x" << image.rows() << std::endl;
  Magick::Blob blob;
  image.magick("PNG");
  image.write(&blob);
  std::cout << "blob: " << blob.length() << " bytes" << std::endl;
  return 0;
}
EOF
$ g++ -std=c++17 check.cpp -o check $(Magick++-config --cxxflags --libs)
$ ./check photo.jpg
read: no exception
size: 320x200
blob: 23838 bytes
$ ./check cut.jpg
warning: check: Premature end of JPEG file `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670
size: 320x200
blob: 7097 bytes
$ ./check nofile.jpg
error: check: unable to open image 'nofile.jpg': No such file or directory @ error/blob.c/OpenBlob/3727
```

**When there is a warning, `read` throws `Magick::Warning` after it has read the image.** The truncated `cut.jpg` can still be used as a 320×200 image after the warning exception. Catch `Warning` before `Error`, and if it is only a warning, carry on. `Error` means the image could not be read.

The `magick` command also prints warnings for the same `cut.jpg`, but the exit status is 0 and the image is written.

```console
$ magick cut.jpg out.png
magick: Premature end of JPEG file `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
magick: Corrupt JPEG data: premature end of data segment `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
$ magick identify out.png
out.png PNG 320x200 320x200+0+0 8-bit sRGB 7097B 0.000u 0:00.000
```

## Write to memory: `Magick::Blob`

In the second half of `check.cpp`, we wrote a PNG image to a `Magick::Blob`. A `Blob` is a sequence of bytes in memory, and you use it when you want to send an image over the network without going through a file. You pass `write` a pointer to a `Blob` instead of a file name. You set the format first with `magick("PNG")`.

## Correspondence between options and methods

Many of the command's options are provided as methods of `Magick::Image`. Here are some of the correspondences for the options this book has covered.

| Command | Method |
|---|---|
| `-auto-orient` | `autoOrient()` |
| `-resize 100x` | `resize(Magick::Geometry("100x"))` |
| `-thumbnail 100x` | `thumbnail(Magick::Geometry("100x"))` |
| `-crop 300x300+0+0` | `crop(Magick::Geometry("300x300+0+0"))` |
| `-extent 400x400` | `extent(Magick::Geometry("400x400"))` |
| `-rotate 90` | `rotate(90)` |
| `-blur 0x2` | `blur(0, 2)` |
| `-strip` | `strip()` |
| `-quality 80` | `quality(80)` |
| `-depth 8` | `depth(8)` |
| `-density 150` | `density(Magick::Point(150, 150))` |
| `-colorspace Gray` | `colorSpace(Magick::GRAYColorspace)` |
| `-trim` | `trim()` |
| `-composite` | `composite(...)` |

The list of methods is in the source file `Magick++/lib/Magick++/Image.h`. We checked the names of the methods listed here in the header. Check the exact types of the arguments in the header or in the official documentation.
