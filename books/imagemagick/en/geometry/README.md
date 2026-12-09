# Size and shape

Shrinking, cropping, rotating, adding a margin: every operation that changes the "shape" of an image rearranges the order of the pixels. Besides its pixels, each image carries one more thing, a coordinate frame called the canvas.

```console
$ magick scene.png -crop 100x80+110+60 crop.png
$ magick identify crop.png
crop.png PNG 100x80 320x200+110+60 8-bit sRGB 179c 1410B 0.000u 0:00.000
```

The image was cut out at 100×80, but `identify` also prints `320x200+110+60`. This is the page geometry, a record that the image was cut out at position `+110+60` of the original 320×200 canvas. Each time you shrink, rotate, or crop an image, the canvas record may be updated or may be left as it was. The record is used when you overlay the image on another one or place the frames of an animation.

![An image sits on a canvas, and cropping leaves a record of the canvas size and position](../images/canvas.svg)

Each section of this chapter checks both the size of an operation's result and the canvas record. When the record produces an unexpected result, the fix is almost always `+repage` ([`-crop` / `-trim` / `+repage`: crop an image](crop.md)).
