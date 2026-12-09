# `-annotate` / `label:` / `caption:`: draw text

There are three ways to put text on an image.

| Method | When to use it |
|---|---|
| `-annotate +x+y TEXT` | Place text on an image you already have |
| `label:TEXT` | Make an image of one line of text. The size fits the text |
| `caption:TEXT` | Make an image of text only, wrapping it at a width you set |

## `-annotate`: place text on an image

We put white text below the landscape.

```console
$ magick scene.png -font DejaVu-Sans-Bold -pointsize 24 -fill white -stroke '#3b3b3b' -strokewidth 1 \
  -gravity south -annotate +0+10 'Hello, ImageMagick' annotate.png
```

![White text reading Hello, ImageMagick at the bottom center of the landscape image](../images/annotate.png)

`-gravity south` makes the bottom center of the image the reference position. `+0+10` is the position 10 pixels up from there. The color of the text is `-fill`, and the color of the outline is `-stroke`.

**Whether you add `-gravity` changes the meaning of `+x+y`.** Without it, `+x+y` is the position of the bottom left of the text (the baseline). With it, it is the margin from the edge of the image.

```console
$ magick -size 240x80 xc:white -font DejaVu-Sans -pointsize 24 -annotate +10+30 'Baseline' a1.png
$ magick -size 240x80 xc:white -font DejaVu-Sans -pointsize 24 -gravity northwest -annotate +10+30 'Margin' a2.png
$ magick a1.png a2.png +append gravity-annotate.png
```

![On the left, the bottom of the text Baseline is aligned at y=30. On the right, the top of the text Margin comes at 30 from the top, so it is drawn lower than the left one](../images/gravity-annotate.png)

To give the text a background color, use `-undercolor`.

```console
$ magick scene.png -font DejaVu-Sans-Bold -pointsize 24 -fill '#3b3b3b' -undercolor '#ffd23f' \
  -gravity north -annotate +0+8 ' Sample ' undercolor.png
```

![Dark gray text reading Sample on a yellow background at the top center of the landscape image](../images/undercolor.png)

## Text that contains `%`

In the text of `-annotate` and `label:`, percent escapes such as `%w` are expanded ([`-format`: extract information with percent escapes](../cli/escapes.md)). To draw a `%` itself, write `%%`.

```console
$ magick -size 360x40 xc:white -font DejaVu-Sans -pointsize 22 -annotate +10+28 'w=%w, 100%%' escape.png
```

![A white image 360 pixels wide with the text w=360, 100%](../images/escape.png)

## `label:`: make an image of only text

`label:` makes an image sized to fit the text. You set the background with `-background` and the text color with `-fill`.

```console
$ magick -background '#ffd23f' -fill '#3b3b3b' -font DejaVu-Sans-Bold -pointsize 36 label:'Hello' label.png
$ magick identify -format '%wx%h\n' label.png
105x44
```

If you set the size with `-size` and do not give `-pointsize`, the text is drawn at the largest size that fits.

```console
$ magick -size 300x60 -background '#ffd23f' -fill '#3b3b3b' -font DejaVu-Sans-Bold label:'Fit' fit.png
```

![A 300×60 yellow image with the text Fit drawn to fill the full height](../images/fit.png)

## `caption:`: make an image of text that wraps

`caption:` wraps at the width you set with `-size`. With `-size 200x`, which leaves out the height, the height is decided to fit the text. The second command wraps a Japanese sentence. Its meaning is "Japanese text, too, is wrapped to fit the width even when there are no spaces", and it stays in Japanese because the point of the example is how Japanese text wraps.

```console
$ magick -size 200x -background '#fffaf0' -fill '#3b3b3b' -font DejaVu-Sans -pointsize 16 \
  caption:'The quick brown fox jumps over the lazy dog.' caption.png
$ magick identify -format '%f: %wx%h, %z bits, %b\n' caption.png
caption.png: 200x40, 16 bits, 10197B
$ magick -size 200x -background '#fffaf0' -fill '#3b3b3b' -font IPAGothic -pointsize 16 -gravity center \
  caption:'日本語の文章も、スペースがなくても幅に合わせて折り返される。' caption-ja.png
$ magick caption.png caption-ja.png -background '#fffaf0' +append captions.png
```

![On the left, an English sentence wrapped at a width of 200 pixels. On the right, a Japanese sentence (Japanese text in the image) centered and wrapped](../images/captions.png)

`-gravity center` centers the lines. When a long word does not fit in the width, `-word-break BreakWord` lets it wrap in the middle of the word.

Note the `16 bits` on the `caption.png` line. In a Q16 build, `label:` and `caption:` write a 16-bit PNG. For the web, dropping it to 8 bits with `-depth 8` makes the file smaller.

```console
$ magick caption.png -depth 8 caption8.png
$ magick identify -format '%f: %z bits, %b\n' caption8.png
caption8.png: 8 bits, 3207B
```

## Text spacing

You can adjust spacing with `-kerning` (spacing between characters), `-interword-spacing` (spacing between words), and `-interline-spacing` (spacing between lines). The values are in pixels, and a negative value tightens the spacing.

```console
$ magick -size 360x40 xc:white -font DejaVu-Sans -pointsize 22 -kerning 6 -annotate +10+28 'Spaced letters' kerning.png
```

![A white image 360 pixels wide with the text Spaced letters drawn with wider letter spacing](../images/kerning.png)
