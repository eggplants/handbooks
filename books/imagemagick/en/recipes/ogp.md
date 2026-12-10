# Make an OGP image with text

When you paste a link to an article into social media, an image carrying the article's title is sometimes displayed. Making this image (the OGP image) by hand for every article is hard to keep up. If you make a script that takes a title and produces the image, one line is enough each time you add an article. We make it 1200×630, a commonly used size.

## Do not pass the text as it is

Text passed to `caption:` or `label:` is reinterpreted by two rules. A string that starts with `@` is read as a file name, and the contents of the file are drawn. A symbol that starts with `%` is replaced with information about the image ([`-annotate` / `label:` / `caption:`: draw text](../draw/text.md)). If the title comes in from outside, neither can be overlooked.

```console
$ printf 'file-content\n' > secret.txt
$ magick -size 500x -font IPAPGothic -pointsize 32 caption:'@secret.txt' unsafe-at.png
$ magick -size 500x -font IPAPGothic -pointsize 32 caption:'w=%w' unsafe-percent.png
$ magick -define ogp:title='@secret.txt' -size 500x -font IPAPGothic -pointsize 32 caption:'%[ogp:title]' safe.png
$ magick unsafe-at.png unsafe-percent.png safe.png -background white -append titles.png
```

![From the top: an image that, although @secret.txt was passed, has the contents of the file, file-content, drawn; an image that, although w=%w was passed, has w=500 drawn; and an image where @secret.txt was drawn as it is by going through -define](../images/ogp-titles.png)

If you pass the text as a setting with `-define NAME=TEXT` and take it out with `caption:'%[NAME]'`, it is drawn as it is. The `ogp:` in the name is a prefix we chose ourselves. Write `-define` before the `caption:` that uses it.

If you run it on a server, the `path` rule `@*` in `policy.xml` can also stop the reading of files from `@` ([`policy.xml`: decide what to allow](../config/policy.md)). With this rule, writing something like `caption:'@secret.txt'` stops with an error. The way that goes through `-define` drew the text as it is even with the rule in place.

## Build the image

The image is made of the following parts.

- A pale yellow 1200×630 background and a dark yellow band 90 pixels thick at the bottom.
- The name of the site on the left of the band, and the logo on the right.
- The title in the center of the background. A long title is wrapped and shrunk to fit in the frame.

If you leave out the height and write `-size 1000x`, `caption:` makes an image that is just as tall as the text. In that case, depending on the font, the parts that descend below the line (`g` and `p`) are cut off.

```console
$ magick -size 1000x -background none -font IPAPGothic -pointsize 72 caption:'Image gpq' -trim +repage -format 'height omitted: %wx%h\n' info:
height omitted: 340x63
$ magick -size 1000x600 -background none -font IPAPGothic -pointsize 72 caption:'Image gpq' -trim +repage -format 'height 600: %wx%h\n' info:
height 600: 340x67
```

With the height left out, the same text gave an image that was 4 pixels shorter. That is the part that was cut off. So we give a height that is large enough and afterwards cut off the transparent area around it with `-trim +repage`. After trimming, we shrink it with `-resize '1000x340>'` only when it is larger than the frame.

```console
$ cat > ogp.sh <<'EOF'
#!/bin/sh
# Usage: ogp.sh TITLE OUTPUT-FILE (uses logo.png in the current directory)
magick -define ogp:title="$1" \
  -size 1200x630 xc:'#fffaf0' \
  -fill '#ffd23f' -draw 'rectangle 0,540 1199,629' \
  \( -size 1000x600 -background none -fill '#3b3b3b' -font IPAPGothic -pointsize 72 \
     caption:'%[ogp:title]' -trim +repage -resize '1000x340>' \) \
  -gravity west -geometry +100-45 -composite \
  \( logo.png -resize 72x72 \) -gravity southeast -geometry +100+9 -composite \
  -font DejaVu-Sans-Bold -pointsize 32 -fill '#3b3b3b' -gravity southwest \
  -annotate +100+27 'handbooks.example.com' \
  "$2"
EOF
```

The `-geometry +100-45` that places the title is, with `-gravity west`, 100 pixels from the left edge and 45 pixels above the vertical center of the image. Since the yellow band takes the bottom 90 pixels, we shift the title up by half the band to center it in the area above the band. The `+100+9` and `+100+27` in the band are distances from the bottom edge, because the reference of `southeast` and `southwest` is the bottom edge.

## Make it

We make images with a short title and with a long title that needs wrapping. The two titles in the commands are in Japanese, and the images show them in Japanese. The first means "How to use ImageMagick", and the second means "Tidy up photos for a blog, make thumbnails in bulk, add a shadow to a screenshot, and put everything, down to the OGP image, into one script". The third title is the tricky one from the start of this page.

```console
$ sh ogp.sh 'ImageMagick の使い方' ogp-short.png
$ sh ogp.sh 'ブログ用の写真を整えて、サムネイルを一括で作り、スクリーンショットに影を付けて、OGP 画像まで 1 本のスクリプトにまとめる' ogp-long.png
$ sh ogp.sh '@secret.txt 50% %w' ogp-tricky.png
$ magick identify -format '%f: %wx%h, %b\n' ogp-short.png ogp-long.png ogp-tricky.png
ogp-short.png: 1200x630, 69139B
ogp-long.png: 1200x630, 203180B
ogp-tricky.png: 1200x630, 66774B
$ magick ogp-short.png -resize 50% ogp-short-small.png
$ magick ogp-long.png -resize 50% ogp-long-small.png
```

![A one-line Japanese title meaning "How to use ImageMagick" in the center of a pale yellow background, with the site name and a blue logo on the dark yellow band at the bottom](../images/ogp-short.png)

![A long Japanese title wrapped onto four lines and fitted in the frame. The band at the bottom is the same](../images/ogp-long.png)

The short title fits on one line at 72 points, and the long title was wrapped onto four lines and shrunk to fit in the frame. The third, `@secret.txt 50% %w`, is also drawn as the text it is.

The font `IPAPGothic` is one that is available in this environment. On your own machine, check the names of the available fonts with `magick -list font` and substitute one.
