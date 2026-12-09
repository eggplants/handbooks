# The image list and parentheses

You want to place a shrunken image next to the original. An operation that shrinks the original applies to every image in the list, so the original shrinks too. Parentheses mark off the range an operation applies to.

```console
$ magick scene.png \( +clone -resize 50% \) +append side.png
$ magick identify side.png
side.png PNG 480x200 320x200+0+0 8-bit sRGB 14068B 0.000u 0:00.000
```

![A copy shrunk by half sits to the right of the original landscape image](../images/side.png)

`\(` to `\)` is one small list. When you open a parenthesis, the outer list is put aside, and the inside starts from an empty list. The `+clone` inside the parentheses copies the last image of the outer list (`scene.png`) and puts it in the inner list. `-resize 50%` applies only to the copy in the inner list. When you close the parenthesis with `\)`, the images of the inner list are added to the end of the outer list, and `+append` lines the two images up side by side.

![-resize is applied only to the list inside the parentheses, and when they close, it returns to the end of the original list](../images/image-list.svg)

The page geometry that `identify` shows in the output is still `320x200+0+0` from the original `scene.png`. It does not affect how the image looks, so if it bothers you, erase it with `+repage` ([`-crop` / `-trim` / `+repage`: crop an image](../geometry/crop.md)).

## Protect parentheses from the shell

`(` and `)` are special characters for the shell. Protect them with backslashes or quotation marks.

```console
$ magick scene.png \( +clone -resize 50% \) +append side.png
$ magick scene.png '(' +clone -resize 50% ')' +append side.png
```

In the Windows command prompt, you need neither backslashes nor quotation marks.

## How to check the list

Print each image with `info:` to see what is in the list.

```console
$ magick scene.png logo.png \( +clone -resize 50% \) -format '%p:%f %wx%h\n' info:
0:scene.png 320x200
1:logo.png 128x128
2:logo.png 64x64
```

`%p` is the position in the list (counted from 0). The third image is the copy of `logo.png` made with `+clone`, shrunk to 64×64.

## Settings changed inside parentheses stay outside

**A setting you change inside parentheses is not restored when you close them.** Parentheses mark off the range of operations, not the range of settings.

```console
$ magick logo.png \( +clone -background '#ffd23f' \) -delete 1 -extent 160x160 leak.png
$ magick leak.png -format '%[pixel:p{0,0}]\n' info:
srgb(255,210,63)
```

The `-background` set inside the parentheses was also used by the outer `-extent`, so the margin became yellow. If you write `-respect-parentheses` first, the settings are restored when the parentheses close.

```console
$ magick logo.png -respect-parentheses \( +clone -background '#ffd23f' \) -delete 1 -extent 160x160 keep.png
$ magick keep.png -format '%[pixel:p{0,0}]\n' info:
srgb(255,255,255)
```

## `-clone` / `-delete` / `-swap` / `-reverse`

Some operations change the order or contents of the list directly, without parentheses. `-clone`, `-delete`, and `-swap` point to positions in the list by number. The numbers count from 0, and negative numbers count from the end (`-1` is the last).

```console
$ magick scene.png logo.png photo.jpg -delete 1 -format '%f ' info:
scene.png photo.jpg
$ magick scene.png logo.png photo.jpg -reverse -format '%f ' info:
photo.jpg logo.png scene.png
$ magick scene.png logo.png photo.jpg +swap -format '%f ' info:
scene.png photo.jpg logo.png
$ magick scene.png logo.png photo.jpg -swap 0,2 -format '%f ' info:
photo.jpg logo.png scene.png
$ magick scene.png logo.png -clone 0 -format '%f ' info:
scene.png logo.png scene.png
```

| Operation | Effect |
|---|---|
| `-delete 1` | Removes the image numbered 1 |
| `-reverse` | Reverses the order of the list |
| `+swap` | Swaps the last two images |
| `-swap 0,2` | Swaps the images numbered 0 and 2 |
| `-clone 0` | Adds a copy of the image numbered 0 to the end of the list (inside parentheses, it copies an image of the outer list) |

`-insert` inserts the last image at a specified position, and `-duplicate` makes several copies.

To remove the last image, write `+delete` or `-delete -1`. You can also specify a range, as in `-delete 0-1`.
