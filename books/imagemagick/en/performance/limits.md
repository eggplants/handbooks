# `-limit`: set limits on memory and disk

How much memory does ImageMagick use when it reads a 4800×3000 image? And what happens when it is handed an image too large to fit in memory? The resource limits you set with `-limit` answer these questions.

We enlarge the small sample image to make a large one.

```console
$ magick scene.png -resize 1500% big.png
$ magick identify -format '%wx%h, file %b\n' big.png
4800x3000, file 544809B
```

## Memory used by pixels

ImageMagick puts the pixels of an image it has read in an area called the pixel cache. The ImageMagick in this book is a Q16-HDRI build, which holds each channel in 4 bytes. An image with the three channels red, green, and blue takes 12 bytes per pixel. An image with transparency has four channels and takes 16 bytes per pixel.

```console
$ echo $((4800 * 3000 * 3 * 4))
172800000
```

A 4800×3000 image uses about 173MB (172800000 bytes). That is more than 300 times the size of the PNG file (544809 bytes). Even if the file is small, the memory after reading is decided by the number of pixels.

## There are three places to keep them

![Pixels are kept in memory, then a memory map, then disk, in that order, and each has a limit. When one overflows, they move to the next place](../images/pixel-cache.svg)

Pixels are kept in memory (heap), then a memory map, then disk, in that order. Up to the amount set with `-limit memory`, they stay in memory. When that overflows, up to `-limit map` they go to a memory map, which maps a file into memory. When that overflows too, they go to a file on disk. `area` is the upper limit on the width × height of a single image. An image larger than that is not kept in memory.

`Pixel cache type` in `identify -verbose` tells you where they were put. Write `-limit` after `identify` and try making the limits smaller.

```console
$ magick identify -verbose big.png | grep 'Pixel cache type'
  Pixel cache type: Memory
$ magick identify -limit memory 1MiB -verbose big.png | grep 'Pixel cache type'
  Pixel cache type: Map
$ magick identify -limit area 1KP -verbose big.png | grep 'Pixel cache type'
  Pixel cache type: Map
$ magick identify -limit memory 1MiB -limit map 1MiB -verbose big.png | grep 'Pixel cache type'
  Pixel cache type: Disk
```

With no limits set, it is `Memory`. If you set `memory` to 1MiB, the pixels no longer fit in memory and go to `Map`. Setting `area` to 1KP (1000 pixels) also gives `Map`. If we also set `map` to 1MiB so that they do not fit in a memory map either, they go to `Disk`.

**Once the pixels are placed on disk, processing becomes much slower.** When we applied `-blur 0x2` to the 4800×3000 image and measured once each in this environment, it took about 2 seconds with everything in memory and about 32 seconds with the pixels on disk. If you make the memory limit too small, processing slows down even if it does not stop.

## Where temporary files go

ImageMagick creates the file it uses when pixels go to disk in the directory set with `MAGICK_TEMPORARY_PATH`. If you set nothing, the system's temporary directory is used. With `-debug cache`, the place and size of the files being created appear in the log.

```console
$ mkdir cache-dir
$ MAGICK_TEMPORARY_PATH=$PWD/cache-dir magick -debug cache -limit memory 1MiB -limit map 1MiB big.png -blur 0x2 out.png 2>&1 | grep extend | sed -E 's/magick-[^[]*\[[0-9]+\]/magick-XXXX/' | sort -u
  extend big.png[0] (/home/alice/work/cache-dir/magick-XXXX, disk, 172.8MB)
  extend out.png[0] (/home/alice/work/cache-dir/magick-XXXX, disk, 172.8MB)
$ ls cache-dir | wc -l
0
```

A 172.8MB file was created for each of `big.png` and the result of the processing, `out.png`. That 173MB is the size we calculated earlier. The file names change each time, so here we replaced them with `XXXX`. When the processing finishes, the files are deleted.

## Exceeding the disk limit

With `-limit disk`, you can also set a limit on disk usage. If it is exceeded, processing stops.

```console
$ magick -limit memory 1MiB -limit map 1MiB -limit disk 1MiB big.png -blur 0x2 out.png
magick: cache resources exhausted `big.png' @ error/cache.c/OpenPixelCache/4153.
```

`cache resources exhausted` is the error for running out of room for the pixel cache.

## Time limit

`-limit time` sets the number of seconds that processing may take. If it is exceeded, processing stops.

```console
$ magick -limit time 1 big.png -blur 0x30 out.png
magick: time limit exceeded `big.png' @ error/cache.c/GetImagePixelCache/1850.
magick: time limit exceeded `out.png' @ error/cache.c/GetImagePixelCache/1850.
```

`time limit exceeded` means that the time limit was exceeded. This prevents the accident of processing an image received from outside going on forever.

## How to set the limits

When you set nothing, the limits are decided from the amount of installed memory ([Environment variables](../config/environment.md)). When you put a memory limit on a container, set ImageMagick's `memory` and `map` so that they are smaller than that limit too. You can set limits for each command with `-limit`, or set them all at once with `policy.xml` or environment variables.

- `-limit`, set per command, takes priority over environment variables.
- Neither can exceed the limits in `policy.xml` ([`policy.xml`: decide what to allow](../config/policy.md)).
- When you process images received from outside, set `width`, `height`, `area`, and `time` in `policy.xml`.
