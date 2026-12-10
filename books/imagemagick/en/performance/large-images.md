# Process large images quickly

You shrink hundreds of photos of tens of millions of pixels each. A small difference in the time per image makes a big difference in the total. This page measures and compares ways to process large images quickly. You can measure time with the shell's `time`. The numbers were measured once each in the execution environment of this book and change from machine to machine. Treat the seconds as a rough guide, and compare by ratio.

To compare, we make a 9600×6000 PNG and JPEG.

```console
$ magick scene.png -resize 3000% huge.png
$ magick huge.png -quality 92 huge.jpg
$ magick identify -format '%f: %wx%h, %b\n' huge.png huge.jpg
huge.png: 9600x6000, 1.60754MB
huge.jpg: 9600x6000, 1.11243MB
```

## Do not read the pixels: `-ping`

To find only the size, you do not need to read the pixels. With `-ping`, `identify` reads only the beginning of the file (the header).

```console
$ magick identify -ping -format '%wx%h\n' huge.png
9600x6000
```

An `identify` with `-format` reads the pixels too unless you add `-ping`. In this environment, `-format '%wx%h'` took about 0.8 seconds, and adding `-ping` took about 0.01 seconds. An `identify` without `-format` reads only the header to begin with, so it takes about 0.01 seconds.

**With `-ping`, the items computed from pixels do not get correct values.** `%k`, the number of colors, comes out as 0 with `-ping`.

```console
$ magick identify -ping -format '%k colors\n' huge.png
0 colors
$ magick identify -format '%k colors\n' huge.png
31590 colors
```

For items that need the pixels, remove `-ping`. `-verbose` also computes pixel statistics, so it took about 14 seconds on this image.

## For JPEG, shrink it at read time if you are going to shrink it a lot

When it decodes, JPEG can give you the image reduced in steps of one eighth of the size. If you give `-define jpeg:size=` a rough size to shrink to, ImageMagick reads at the smallest scale that still gives at least that size.

```console
$ magick huge.jpg -thumbnail 200x thumb1.jpg
$ magick -define jpeg:size=400x400 huge.jpg -thumbnail 200x thumb2.jpg
$ magick identify -format '%f: %wx%h, %b\n' thumb1.jpg thumb2.jpg
thumb1.jpg: 200x125, 6249B
thumb2.jpg: 200x125, 6171B
$ magick compare -metric RMSE thumb1.jpg thumb2.jpg null:
331.115 (0.00505249)
$ magick -define jpeg:size=400x400 huge.jpg -format 'loaded size: %wx%h\n' info:
loaded size: 1200x750
```

Both produced a 200×125 image, and the difference is about 0.5% of the pixel value. The time taken was about 0.6 seconds for the former and about 0.08 seconds for the latter, a difference of about eight times.

**Write `-define jpeg:size=` before the input file name.** If you write it after the input, the reading is already over, so it has no effect. In this environment, writing it afterward took the same time as not writing it at all.

There are two points to note. The first is that the image that is read has the shrunken size, so positions such as those for `-crop` are counted on the shrunken image. The second is that the scale moves in steps of one eighth, so the size that is read is not necessarily close to the size you gave. In the `400x400` above, an image 9600 pixels wide was read at a width of 1200.

## Cropping at read time does not make it faster

When you want only part of an image, writing `[300x300+0+0]` after the file name lets you set the range to read. Reading does not necessarily get faster, however.

```console
$ magick 'huge.jpg[300x300+0+0]' piece1.png
$ magick huge.jpg -crop 300x300+0+0 +repage piece2.png
$ magick 'huge.png[300x300+0+0]' piece3.png
$ magick huge.png -crop 300x300+0+0 +repage piece4.png
```

For both JPEG and PNG, the two ways of writing it took about the same time (about 0.5 seconds for JPEG and about 0.9 seconds for PNG). It is no different from reading the whole file and then cropping.

## Shrink first, do heavy processing after

Heavy processing such as blurring takes time in proportion to the number of pixels. If you shrink first, there is less for the later processing to work on.

```console
$ magick huge.png -resize 50% big.png
$ magick big.png -blur 0x8 -resize 25% a.png
$ magick big.png -resize 25% -blur 0x2 b.png
$ magick compare -metric RMSE a.png b.png null:
20.5082 (0.000312935)
```

`a.png` was blurred and then shrunk, and `b.png` was shrunk and then blurred. The `-blur` sigma is in pixel units, so after shrinking we changed 8 to 2 to match the shrink ratio (one quarter). The difference in the results is about 0.03% of the pixel value, which you cannot tell apart. The time taken was about 2.5 seconds for the former and about 0.4 seconds for the latter, a difference of about six times.

If you can fix the shrink ratio and set the strength of the processing to match it, shrink first.

## Threads and parallelism

When it processes one image, ImageMagick uses several threads. The CPU in this environment has 8 cores, and the upper limit on parallelism (`Thread`) is 7, which is 8 minus 1. We applied `-blur 0x4` to a 4800×3000 image and measured with different numbers of threads.

| `-limit thread` | Time |
|---|---|
| 1 | about 4.7 s |
| 2 | about 3.2 s |
| 7 (default) | about 2.4 s |

Even with seven times as many threads, the time only shrinks to about a half. This is because some parts, such as reading and writing the image, cannot be parallelized.

When you have many images, you can reduce the threads per image and run several commands at the same time. When applying `-blur 0x4` to eight 4800×3000 images, processing them one after another took about 20 seconds, and running eight at once with `xargs -P 8`, each with `-limit thread 1`, took about 15 seconds.

```console
$ for i in 1 2 3 4 5 6 7 8; do cp big.png b$i.png; done
$ ls b?.png | xargs -P 8 -I{} magick -limit thread 1 {} -blur 0x4 out-{}
$ ls out-*
out-b1.png
out-b2.png
out-b3.png
out-b4.png
out-b5.png
out-b6.png
out-b7.png
out-b8.png
```

The number to run at the same time is decided by the number of CPU cores and the total memory used. `-blur` makes a result image separate from the original, so processing a single 4800×3000 image needs twice that, about 350MB. Running eight at once comes to about 2.8GB ([`-limit`: set limits on memory and disk](limits.md)).
