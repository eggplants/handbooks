# JPEG

JPEG is a lossy format for saving photos in a small size. `-quality` decides the image quality.

```console
$ for q in 30 60 80 92 100; do magick scene.png -quality $q q$q.jpg; printf 'q%s: %s bytes, PSNR ' $q $(wc -c < q$q.jpg); magick compare -metric PSNR scene.png q$q.jpg null: 2>&1 | cut -d' ' -f1; done
q30: 2580 bytes, PSNR 30.9735
q60: 3874 bytes, PSNR 32.6954
q80: 5349 bytes, PSNR 34.4129
q92: 11476 bytes, PSNR 42.8204
q100: 29575 bytes, PSNR 54.2155
```

`-quality` runs from 1 to 100, and the larger it is, the better the quality and the larger the file. PSNR is the closeness to the original image, in dB, and the larger it is, the closer to the original. In the sample above, from 92 to 100 the file became more than 2.5 times larger, and the PSNR went from 42.8 to 54.2. Which value to pick depends on the content of the picture and how you use it. If you do not specify the quality, it is decided as described in the next section.

## Quality when you do not specify it

**If you do not specify the quality and the input is a JPEG, the estimated quality of the input is used.** If the input is not a JPEG, it is 92.

```console
$ magick q60.jpg resaved.jpg
$ magick scene.png frompng.jpg
$ magick identify -format '%f: estimated quality %Q\n' q60.jpg resaved.jpg frompng.jpg
q60.jpg: estimated quality 60
resaved.jpg: estimated quality 60
frompng.jpg: estimated quality 92
```

When we saved the quality-60 JPEG again without `-quality`, it was saved at quality 60. `frompng.jpg`, made from a PNG, is 92. `%Q` is the quality estimated from the JPEG quantization tables, and it has meaning only for JPEG files.

## `-sampling-factor`: color subsampling

A JPEG often holds color information at a coarser resolution than brightness. This is called color subsampling (chroma subsampling). `4:2:0` thins the color to half in both directions, and `4:4:4` does not thin it.

```console
$ magick scene.png -quality 92 -sampling-factor 4:2:0 s420.jpg
$ magick scene.png -quality 92 -sampling-factor 4:4:4 s444.jpg
$ ls -l s420.jpg s444.jpg | awk '{print $5, $9}'
8253 s420.jpg
11476 s444.jpg
$ magick identify -format '%f: %[jpeg:sampling-factor]\n' s420.jpg s444.jpg q80.jpg q92.jpg
s420.jpg: 2x2,1x1,1x1
s444.jpg: 1x1,1x1,1x1
q80.jpg: 2x2,1x1,1x1
q92.jpg: 1x1,1x1,1x1
```

`4:2:0` made the file about 30% smaller. `%[jpeg:sampling-factor]` is `4:2:0` when it is `2x2,1x1,1x1` and `4:4:4` when it is `1x1,1x1,1x1`. When nothing was specified, quality 80 became `4:2:0` and 92 became `4:4:4`. The rule is that when the quality is 90 or higher, the color is not thinned.

## Progressive

With `-interlace Plane`, you get a progressive JPEG, which starts as a blurry picture of the whole and becomes sharper little by little. On a slow connection, the partial display is easier to follow.

```console
$ magick scene.png -interlace Plane prog.jpg
$ magick identify -format '%f: %[interlace]\n' prog.jpg q92.jpg
prog.jpg: JPEG
q92.jpg: None
$ ls -l prog.jpg q92.jpg | awk '{print $5, $9}'
11608 prog.jpg
11476 q92.jpg
```

If `%[interlace]` is not `None`, the image is progressive (for JPEG it shows `JPEG`). The file size hardly changes.

## Upper limit on the file size

If you pass a file size to `-define jpeg:extent=`, it picks the highest quality that fits within that size.

```console
$ magick scene.png -define jpeg:extent=8KB ext.jpg
$ magick identify -format '%f: estimated quality %Q, %b\n' ext.jpg
ext.jpg: estimated quality 88, 6904B
```

## It degrades every time you save again

JPEG loses a little quality every time you save it. We save again 10 times and measure how close it is to the original image.

```console
$ cp q92.jpg gen0.jpg
$ for i in 1 2 3 4 5 6 7 8 9 10; do magick gen$((i-1)).jpg -quality 92 gen$i.jpg; done
$ magick compare -metric PSNR scene.png q92.jpg null:
42.8204 (0.356836)
$ magick compare -metric PSNR scene.png gen10.jpg null:
42.3745 (0.353121)
```

`compare` exits with status 1 when the images differ ([`magick compare`: measure the difference between images](../meta/compare.md)). The PSNR went down from 42.8 to 42.4. The change per save is small. While you are editing, keep the image in a lossless format such as PNG, and make a JPEG only once for publication.

## Removing extra information

You can remove metadata such as shooting information with `-strip` ([EXIF and orientation](../meta/exif.md)).

```console
$ magick phone.jpg -strip stripped.jpg
$ ls -l phone.jpg stripped.jpg | awk '{print $5, $9}'
7779 phone.jpg
7390 stripped.jpg
```
