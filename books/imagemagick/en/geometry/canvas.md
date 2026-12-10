# `-extent` / `-border` / `-gravity`: canvas and margins

You want to make all the website thumbnails 160×160 squares. The aspect ratios of the original images vary, and `-resize 160x160` only fits an image in a box, so it does not make a square. There are two ways: add margins to make it square, or cut off the part that sticks out.

```console
$ magick scene.png -resize 160x160 -background '#ffd23f' -gravity center -extent 160x160 pad.png
$ magick scene.png -resize '160x160^' -gravity center -extent 160x160 fill.png
$ magick pad.png fill.png +append square.png
```

![On the left, a square made by adding yellow margins; on the right, a square made by cutting off the sides that stick out](../images/square.png)

`pad.png` on the left shrinks the whole image to 160×100 and adds yellow margins at the top and bottom. `fill.png` on the right shrinks the image so that the short side is 160 (`^`) and cuts off the sides that stick out. Both use `-extent` to widen or narrow the canvas to 160×160.

## `-extent`: change the size of the canvas

`-extent` sets just the canvas to the given size, without enlarging or shrinking the image. If the canvas is larger than the image, margins appear, and if it is smaller, the excess is cut off. You set the color of the margins with `-background`.

```console
$ magick logo.png -background '#ffd23f' -gravity center -extent 200x200 -format '%wx%h top-left=%[pixel:p{0,0}]\n' info:
200x200 top-left=srgba(255,210,63,1)
$ magick scene.png -gravity center -extent 200x100 -format '%wx%h\n' info:
200x100
```

In the first, yellow margins were added around the logo. In the second, the size you gave was smaller than the image, so the central 200×100 remained.

`-background` is a setting, and you write it before `-extent` ([Option order: settings and operations](../cli/order.md)).

## `-gravity`: set the reference position

`-gravity` sets the reference position that the following operations use. It is used by `-extent`, `-crop`, `-composite`, and `-annotate`. For `-extent` it decides where on the canvas the image goes, and for `-crop` it decides where the region is measured from.

![The nine values of -gravity. North, South, East, West, their combinations, and Center each point to one of nine positions in the image](../images/gravity.svg)

```console
$ magick logo.png -background '#ffd23f' -gravity SouthEast -extent 200x200 -format '%[pixel:p{0,0}] %[pixel:p{199,199}]\n' info:
srgba(255,210,63,1) srgba(255,210,63,1)
```

With `-gravity SouthEast`, the logo was placed at the bottom right of the canvas, and the top left of the canvas became the yellow of the margin. The bottom-right corner (199,199) is also yellow because the transparent corner of the logo was filled with the yellow background.

**`-extent` also fills the transparent parts of the image with the color of `-background`.** When you want to keep the transparency, write `-background none` first.

```console
$ magick logo.png -background none -gravity SouthEast -extent 200x200 -format '%[pixel:p{0,0}] %[pixel:p{199,199}]\n' info:
srgba(0,0,0,0) srgba(0,0,0,0)
```

If you do not specify `-gravity`, the default is `NorthWest` (top left).

## `-border` / `-bordercolor`: add a frame

`-border` adds a frame to all four sides. You give the width to add as `WIDTHxHEIGHT` and the color with `-bordercolor`.

```console
$ magick logo.png -bordercolor '#3f7bdc' -border 10x20 -format '%wx%h\n' info:
148x168
$ magick scene.png -border 5 -format '%wx%h\n' info:
330x210
```

Adding 10 to the left and right and 20 to the top and bottom makes 128×128 into 148×168. If you write a single number, as in `-border 5`, the width is the same on all four sides.

`-extent` suits adding margins in only one direction or asymmetrically, and `-border` suits adding them evenly on all four sides.
