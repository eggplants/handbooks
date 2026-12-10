# `magick montage`: make a contact sheet

You want to put many images into one list, each with its file name as a label. `magick montage` is a command made for exactly this.

```console
$ magick rose: rose.png
$ magick montage -label '%f' scene.png photo.jpg logo.png rose.png -tile 2x2 -geometry 160x100+8+8 -background '#fffaf0' -depth 8 sheet.png
$ magick identify -format '%wx%h\n' sheet.png
352x274
```

![In 2 columns and 2 rows, four images, the landscape, the photo, the logo, and the rose, are lined up, each with its file name as a label below it](../images/sheet.png)

`-tile 2x2` is the number of columns and rows (`COLUMNSxROWS`). `-geometry 160x100+8+8` is the size of each tile and the margin around it, and it fits each image inside this frame while keeping its aspect ratio. `-label '%f'` is the text to show below each image, and `%f` is the file name.

**Write `-label` before you read the images that should get the label.** A setting affects the images read after it. In the example above, we put `-label '%f'` before the names of the images.

## Line up without margins

If you give only `-geometry +0+0`, the images line up at their original size with no margin. With `-tile` left out, the two images lined up in one row.

```console
$ magick montage scene.png photo.jpg -geometry +0+0 plain.png
$ magick identify -format '%wx%h\n' plain.png
640x200
```

## Add decoration

`-shadow` adds a shadow and `-frame` adds a frame.

```console
$ magick montage -label '%f' -shadow -frame 4 -background '#fffaf0' scene.png logo.png -tile 2x1 -geometry 160x100+12+12 -depth 8 frames.png
```

![The landscape and the logo are lined up side by side with frames and shadows, with file name labels below](../images/frames.png)

`magick montage` is a command that turns all the images you read into one image, and it suits cases where you want to set frames, labels, and margins in one go more than `-append` does. When there are many images, you can pass them with a shell wildcard, as in `magick montage *.png`.
