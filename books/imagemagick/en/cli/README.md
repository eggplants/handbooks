# How the command line works

Take the same two operations, shrinking and cropping. If you swap their order, you get an image of a different size.

```console
$ magick scene.png -resize 50% -crop 100x100+0+0 +repage -format '%wx%h\n' info:
100x100
$ magick scene.png -crop 100x100+0+0 +repage -resize 50% -format '%wx%h\n' info:
50x50
```

The first command shrinks the image and then cuts out 100×100, so the result is 100×100. The second cuts out 100×100 first and then shrinks it by half, so the result is 50×50. ImageMagick reads the command line from left to right, one word at a time, and runs each word as soon as it reads it. The result of an operation is received by the next word.

If you do not know this mechanism, you cannot tell why swapping the order of options changes the result, and you struggle to adapt the examples you find in searches to your own case. This chapter works through, in turn, when a file name means reading and when it means writing, how settings differ from operations, and what happens when you split the image list with parentheses. How to write geometry and colors are parts shared by every operation, so they come at the end of the chapter.
