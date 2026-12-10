# `magick compare`: measure the difference between images

After rewriting a script that processes images, you want to check whether the output is the same as before. `magick compare` shows differences you cannot see by eye, as numbers and as an image.

We make an image by drawing a red square on the landscape image and compare it with the original.

```console
$ magick scene.png -fill red -draw 'rectangle 100,60 140,90' edited.png
$ magick compare -metric PDC scene.png edited.png diff.png
1271 (0.0198594)
```

Give `-metric` the name of the method for measuring the difference. `PDC` is the number of pixels whose values differ, and it matched the 41×31 = 1271 pixels of the red square. The value in parentheses is the ratio to all the pixels of the image (320×200 = 64000).

**`compare` exits with status 1 if it finds a difference.** It exits with 0 when there is no difference, and 2 for an error such as a failure to read an image. In a script, you can use the exit status to decide "same or different". The decision uses the value inside the parentheses, normalized to 0 to 1, and a difference of 1/1,000,000 or less counts as the same (for `PSNR` and the like, a value close to 1 counts as the same). When we shifted a single pixel by 1/255 in a gray 320×200 image, `PDC` and `RMSE` gave exit status 1, and `AE` and `MAE` stayed at 0.

```console
$ magick compare -metric PDC scene.png scene.png null:
0 (0)
$ magick compare -metric PDC scene.png edited.png null:
1271 (0.0198594)
$ magick compare -metric PDC scene.png missing.png null:
compare: unable to open image 'missing.png': No such file or directory @ error/blob.c/OpenBlob/3727.
compare: missing an image filename `missing.png' @ error/compare.c/CompareImagesCommand/1169.
```

The last argument, `null:`, says to discard the difference image. If you give a file name, an image showing where the differences are is written.

![In the landscape image, the red-painted square is shown as the difference](../images/diff.png)

Pixels that differ turn red, and pixels that are the same turn pale. `-highlight-color` and `-lowlight-color` change the colors. When you want to see only where the differences are, without the original image laid underneath, add `-compose src`.

```console
$ magick compare -metric PDC scene.png edited.png -compose src -highlight-color blue diff-only.png
1271 (0.0198594)
```

![An image in which only the square with a difference is painted blue and the rest is white](../images/diff-only.png)

## Choose the measuring method

`magick -list metric` lists the methods you can pass to `-metric`.

```console
$ magick -list metric | tr '\n' ' '
AE DPC DSSIM Fuzz MAE MEPP MSE NCC PAE PDC PHASE PHASH PSNR RMSE SSIM
```

We line up the commonly used ones with the values measured on `edited.png`.

```console
$ for m in PDC AE MAE RMSE PSNR; do printf '%-5s ' $m; magick compare -metric $m scene.png edited.png null: 2>&1; echo; done
PDC   1271 (0.0198594)
AE    861.804 (0.0134657)
MAE   882.474 (0.0134657)
RMSE  6476.23 (0.0988209)
PSNR  20.103 (0.167525)
```

| `-metric` | What it measures | How to read it |
|---|---|---|
| `PDC` | The number of pixels whose values differ | If 0, all pixels are the same |
| `AE` | The total size of the differences | Not a pixel count (see below). 0 means the same |
| `MAE` | Mean absolute error | The smaller, the more similar |
| `RMSE` | Root mean square error | The smaller, the more similar. It weights large differences heavily |
| `PSNR` | Peak signal-to-noise ratio (dB) | The larger, the more similar. Used as a guide to loss from compression |

**`AE` is not the number of pixels that differed.** The `AE` of 7.1.2-36 is the size of each pixel's difference (the average over the channels), summed over the whole image. The 861.804 in the example above is smaller than the 1271 pixels of the red square. When you want the number of pixels that differed, use `PDC`.

Two numbers are printed, one outside the parentheses and one inside. For `PDC`, the number outside the parentheses is the pixel count, and the one inside is the ratio to all pixels. For `AE`, the number outside is the total size of the differences, and the one inside is that total divided by the number of pixels. For `MAE` and `RMSE`, the number outside is a value on a scale of 0 to 65535 (for a Q16 build), and the one inside is the value normalized to 0 to 1. For `PSNR`, the number outside is the value in dB, and the one inside is that value divided by 120. The `PSNR` of two identical images is printed as 120 instead of infinity.

```console
$ magick compare -metric PSNR scene.png scene.png null:
120 (1)
```

## `-fuzz`: ignore small differences

An image turned into a JPEG has slightly different pixel values even when it looks the same. `photo.jpg` is `scene.png` turned into a JPEG. If you compare them as they are, more than half of the pixels are judged to differ.

```console
$ for f in 0% 5% 15%; do printf 'fuzz %-3s ' $f; magick compare -metric PDC -fuzz $f scene.png photo.jpg null: 2>&1; echo; done
fuzz 0%  40262 (0.629094)
fuzz 5%  76 (0.0011875)
fuzz 15% 0 (0)
```

If you give `-fuzz` a percentage, differences within that range are treated as the same color. At 0%, 63% of all pixels are reported as different, but at 5% it was 76 pixels and at 15% it was 0 pixels. To compare images after compression, use `-fuzz`, or use a method that expresses a degree, such as `PSNR`.

## Check that the pixels are exactly the same

To check that only the format changed and the pixels did not, you can also print the signature computed from the pixels with `%#` and compare them.

```console
$ magick scene.png scene.tif
$ magick identify -format '%# %f\n' scene.png scene.tif edited.png | cut -c1-16,65-
90f04a10c11497c3 scene.png
90f04a10c11497c3 scene.tif
b9562307eeeecedb edited.png
```

`scene.png` and `scene.tif` have the same beginning of the signature even though their formats differ. `edited.png`, whose pixels differ, gets a different value. `%#` is 64 characters long, so here we printed only the first 16.

Images of different sizes should have their sizes matched first with `-resize` or `-extent` before you compare them.
