# `-draw`: draw shapes

We draw a few shapes on a white image. `-draw` draws on the image from a string that lists the type of shape and its coordinates.

```console
$ magick -size 480x240 xc:'#fffaf0' \
  -fill '#3f7bdc' -draw 'rectangle 20,20 140,100' \
  -fill '#ffd23f' -stroke '#d9a43a' -strokewidth 4 -draw 'roundrectangle 170,20 290,100 20,20' \
  -fill '#2f9e6e' -stroke none -draw 'circle 380,60 380,100' \
  -fill none -stroke '#3b3b3b' -strokewidth 3 -draw 'line 20,140 140,220' \
  -fill '#ffe3e3' -stroke '#d9534f' -draw 'polygon 170,220 230,140 290,220' \
  -fill none -stroke '#3f7bdc' -strokewidth 4 -draw 'path "M 330,220 C 330,120 450,120 450,220"' \
  shapes.png
```

![From the top left: a blue rectangle, a yellow rounded rectangle, and a green circle. In the lower row: a diagonal line, a red triangle, and a blue curve](../images/shapes.png)

The coordinates inside `-draw` have the origin `0,0` at the top left of the image, with x to the right and y downward. `-fill` is the fill color, `-stroke` is the color of the outline, and `-strokewidth` is the thickness of the outline. All of them are settings, so write them before `-draw`.

**If you draw without choosing colors, the shape is filled with black.** This is because the default of `-fill` is black and the default of `-stroke` is `none` (no line).

```console
$ magick -size 60x40 xc:white -draw 'rectangle 10,10 50,30' -format '%[pixel:p{30,20}]\n' info:
srgba(0,0,0,1)
```

## Kinds of shapes

`magick -list Primitive` lists the shapes `-draw` can draw.

```console
$ magick -list Primitive | tr '\n' ' '
Alpha Arc Bezier Circle Color Ellipse Image Line Matte Path Point Polygon Polyline Rectangle RoundRectangle Text
```

The commonly used ones are as follows.

| Shape | How to write it | Meaning |
|---|---|---|
| `rectangle` | `rectangle x0,y0 x1,y1` | Two opposite corners |
| `roundrectangle` | `roundrectangle x0,y0 x1,y1 rx,ry` | Rounded corners. `rx,ry` is the size of the rounding of the corners |
| `circle` | `circle cx,cy x,y` | The center and one point on the circumference |
| `ellipse` | `ellipse cx,cy rx,ry start-angle,end-angle` | The center, two radii, and the angles to draw (0 to 360 is the full circle) |
| `line` | `line x0,y0 x1,y1` | A line connecting two points |
| `polygon` | `polygon x0,y0 x1,y1 x2,y2 …` | A closed shape made by connecting the points in order |
| `path` | `path "M 10,10 L 50,50 …"` | The same syntax as an SVG path |
| `text` | `text x,y "text"` | Text (`-annotate` on the next page is easier to use) |

**For a circle, you give a point on the circumference, not the radius.** The `circle 380,60 380,100` in the example above gives the center (380,60) and the point (380,100) on the circumference, so the radius is 40.

```console
$ magick -size 100x100 xc:white -draw 'circle 50,50 50,10' -format 'top=%[pixel:p{50,11}] outside=%[pixel:p{50,8}]\n' info:
top=srgba(0,0,0,1) outside=srgba(255,255,255,1)
```

(50,10) is on the circumference, so (50,11), just inside it, is black, and (50,8), outside it, is white.

## Whether to smooth the edges

The edges of a shape are normally drawn blurred (antialiased). With `+antialias`, they are drawn jagged, without blurring.

```console
$ magick -size 100x100 xc:white -draw 'circle 50,50 50,10' -format '%k colors\n' info:
233 colors
$ magick -size 100x100 xc:white +antialias -draw 'circle 50,50 50,10' -format '%k colors\n' info:
2 colors
```

The circle drawn with blurring has 233 colors, and the one drawn without it has the 2 colors of white and black. Use `+antialias` for pixel art and for images where you do not want to increase the number of colors.

A shape drawn later overlaps the shapes before it. Repeat `-draw` as many times as you need and draw them in order.
