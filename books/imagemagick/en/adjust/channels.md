# `-channel` / `-evaluate` / `-fx`: channels and expressions

A color image is made of three channels, red, green, and blue, stacked together. `-separate` splits them into gray images, one for each.

```console
$ magick scene.png -separate +repage sep-%d.png
$ magick identify sep-0.png sep-1.png sep-2.png
sep-0.png PNG 320x200 320x200+0+0 8-bit Grayscale Gray 256c 3521B 0.000u 0:00.000
sep-1.png PNG 320x200 320x200+0+0 8-bit Grayscale Gray 256c 3191B 0.000u 0:00.000
sep-2.png PNG 320x200 320x200+0+0 8-bit Grayscale Gray 256c 3399B 0.000u 0:00.000
$ magick sep-0.png sep-1.png sep-2.png +append -resize 50% separate.png
```

![The red, green, and blue channels of the landscape, made gray and lined up. The blue of the sky is brightest in the blue channel](../images/separate.png)

From the left they are red, green, and blue. The sky is brightest in the blue channel.

`-combine` puts the separated images back into one.

```console
$ magick sep-0.png sep-1.png sep-2.png -combine comb.png
$ magick compare -metric AE scene.png comb.png null:
0 (0)
```

`compare` printed 0, so the pixels matched the original image.

## `-channel`: limit what an operation affects

`-channel` is a setting that decides which channels the following operations work on. `+channel` restores the default.

```console
$ magick scene.png -channel R -evaluate set 0 +channel nored.png
$ magick nored.png -format '%[pixel:p{5,5}]\n' info:
srgb(0,161,224)
$ magick scene.png -format '%[pixel:p{5,5}]\n' info:
srgb(83,161,224)
```

We set only the red channel to 0, so the red of the pixel at (5,5) changed from 83 to 0, and the green and blue did not change.

![Even if you apply an operation to only the red channel of an sRGB image, the green and blue do not change](../images/channels.svg)

What you can give `-channel` are the initials `R`, `G`, `B`, `A`, `C`, `M`, `Y`, and `K` lined up, and names such as `Red` and `RGB`.

## `-evaluate`: calculate pixel values

`-evaluate OPERATION VALUE` applies a calculation, such as one of the four arithmetic operations, to the pixel values.

```console
$ magick -list evaluate | tr '\n' ' '
Abs Add AddModulus And Cos Cosine Divide Exp Exponential GaussianNoise ImpulseNoise InverseLog LaplacianNoise LeftShift Log Max Mean Median Min MultiplicativeNoise Multiply Or PoissonNoise Pow RightShift RMS RootMeanSquare Set Sin Sine Subtract Sum Threshold ThresholdBlack ThresholdWhite UniformNoise Xor
$ magick photo.jpg -evaluate multiply 0.5 half.png
$ magick photo.jpg -evaluate add 10% add.png
$ magick identify -format '%f: mean=%[fx:mean]\n' photo.jpg half.png add.png
photo.jpg: mean=0.617125
half.png: mean=0.309693
add.png: mean=0.715538
```

`Multiply` makes the image darker, and `Add` makes it brighter. `Set`, `Threshold`, `GaussianNoise`, and others are also in the list. If you add `%` to the value, it becomes a ratio of the maximum value.

## `-fx`: calculate with an expression

`-fx` evaluates an expression string for each pixel. `u` is the first image, and `u.r` takes its red channel.

```console
$ magick photo.jpg -fx 'u*0.5' fx.png
$ magick photo.jpg -evaluate multiply 0.5 ev.png
$ magick compare -metric AE fx.png ev.png null:
0 (0)
$ magick photo.jpg -fx '(u.r+u.g+u.b)/3' average.png
$ magick identify -format '%f: mean=%[fx:mean]\n' photo.jpg average.png
photo.jpg: mean=0.617125
average.png: mean=0.617146
```

`-fx 'u*0.5'` gave the same result as `-evaluate multiply 0.5`. The expression that takes the average of red, green, and blue is the average brightness of each pixel, and it makes a gray image.

The `%[fx:mean]` and similar forms we have used so far are in the same expression language. Use another operation when it can express what you need, and use `-fx` when it falls short.

If an expression has an error, `magick` prints an error and exits with status 1.

```console
$ magick photo.jpg -fx 'u*' bad.png
magick: Expected operand after operator at '' @ error/fx.c/TranslateExpression/2868.
```

The expression syntax is documented on the FX page of the official website.
