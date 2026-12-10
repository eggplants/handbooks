# Use ImageMagick from programs

Sometimes you want to call, from inside your own program, a process that a command could do. Instead of launching an external command, you can build the ImageMagick libraries into your program.

ImageMagick has three APIs. The official documentation positions them as follows.

| API | Language | Position |
|---|---|---|
| MagickCore | C | The low-level API. You can touch the members of structures directly. For experts |
| MagickWand | C | The API recommended for use from C. You use it with opaque types and get and set functions |
| Magick++ | C++ | The object-oriented API. You call methods on image objects |

The ImageMagick built in this environment includes all three. The headers and libraries are under `/usr/local`.

```console
$ ls /usr/local/include/ImageMagick-7
Magick++
Magick++.h
MagickCore
MagickWand
$ ls /usr/local/lib | grep -E '^libMagick.*\.so$'
libMagick++-7.Q16HDRI.so
libMagickCore-7.Q16HDRI.so
libMagickWand-7.Q16HDRI.so
```

On the next page, we check how to use Magick++ with a program that runs ([Magick++: use it from C++](magickpp.md)).
