# PNG

PNG is a format that does not lose image quality. What `-quality` decides is not the quality of the image but only how much effort goes into compression.

## `-quality`: set the compression effort

In PNG, the tens digit of `-quality` is the zlib compression level (0 to 9), and the ones digit is the type of per-row filter. If you specify nothing, it is 75, which means compression level 7 and the adaptive filter.

```console
$ for q in 10 75 95; do magick scene.png -quality $q pq$q.png; printf 'quality %s: %s bytes\n' $q $(wc -c < pq$q.png); done
quality 10: 7715 bytes
quality 75: 6606 bytes
quality 95: 6296 bytes
$ magick compare -metric AE pq10.png pq95.png null:
0 (0)
```

`-quality 95` means level 9 and the adaptive filter, and it gave the smallest file. `compare` printed 0, so the pixels match. The quality does not change.

When you want to set the compression level and the filter separately, use `-define`. The value of `-define` takes priority over `-quality`.

```console
$ magick scene.png -define png:compression-level=9 -define png:compression-filter=5 level9.png
$ magick scene.png -define png:compression-level=1 level1.png
$ ls -l level9.png level1.png | awk '{print $5, $9}'
7715 level1.png
6296 level9.png
```

Level 9 gives a smaller file than level 1, but in exchange it takes longer to write.

## Palette form and true color

PNG lets you choose among three ways of holding color. You decide with a prefix on the output file name.

| Specification | Contents |
|---|---|
| `png8:` | Palette form (up to 256 colors). Transparency has two levels: transparent or opaque |
| `png24:` | 8 bits each for red, green, and blue. Transparency has two levels: transparent or opaque |
| `png32:` | 8 bits each for red, green, blue, and alpha. It can hold partial transparency as it is |

`logo.png` has partially transparent pixels so that its edges look smooth. We count how many different alpha values the written images have.

```console
$ for t in png8 png24 png32; do magick logo.png $t:logo-$t.png; done
$ magick logo.png logo-auto.png
$ for f in logo.png logo-png8.png logo-png24.png logo-png32.png logo-auto.png; do printf '%s: ' $f; magick $f -alpha extract -format '%k values\n' info:; done
logo.png: 17 values
logo-png8.png: 2 values
logo-png24.png: 2 values
logo-png32.png: 17 values
logo-auto.png: 17 values
```

The original `logo.png` had 17 values. `png8:` and `png24:` went down to 2 values, and the partially transparent edges are lost. `png32:` keeps all 17. `logo-auto.png`, written without a prefix, also stayed at 17.

How color is held is expressed by a number defined in the PNG specification (`color_type`), and you can read it with `%[png:IHDR.color_type]` in `identify`. We check how color is held in the image written without a prefix, together with the case where we save the image written with `png32:` again.

```console
$ magick logo-png32.png logo-resave.png
$ magick identify -format '%f: %[png:IHDR.color_type], %b\n' logo-png8.png logo-png24.png logo-png32.png logo-auto.png logo-resave.png scene.png
logo-png8.png: 3 (Indexed), 1306B
logo-png24.png: 2 (Truecolor), 1968B
logo-png32.png: 6 (RGBA), 2564B
logo-auto.png: 3 (Indexed), 1815B
logo-resave.png: 3 (Indexed), 1815B
scene.png: 2 (Truecolor), 6394B
```

Without a prefix, `magick` writes an image with 256 colors or fewer that fits in 8 bits in palette form. A palette can also hold partial transparency values as part of its colors. For that reason, `logo-auto.png` kept the partially transparent edges and still came out smaller than `png32:` (1815 bytes against 2564 bytes). `logo-resave.png`, made by saving the RGBA PNG written with `png32:` again without a prefix, also became palette form. `scene.png`, which has 700 colors, has too many colors and is written as true color.

### Images written at 16 bits as they are

Images made with `gradient:` or `-draw` are held internally at 16 bits. Even if they have few colors, writing them as they are gives a 16-bit true-color PNG. Adding `-depth 8` makes them be written in palette form, and the file gets smaller.

```console
$ magick -size 64x64 gradient:red-blue -colors 16 g16.png
$ magick -size 64x64 gradient:red-blue -colors 16 -depth 8 g8.png
$ magick identify -format '%f: %z bits, %[png:IHDR.color_type], %b\n' g16.png g8.png
g16.png: 16 bits, 2 (Truecolor), 853B
g8.png: 4 bits, 3 (Indexed), 502B
```

`-define png:color-type=3` can also produce palette form. To `png:color-type` you pass the color type number from the PNG specification (0 is grayscale, 2 is true color, 3 is palette, 4 is grayscale with alpha, and 6 is true color with alpha).

## Removing extra information

Metadata such as EXIF is also written into PNG. For images that go on the web, removing it with `-strip` makes the file smaller.

```console
$ magick phone.jpg phone.png
$ magick phone.jpg -strip phone-strip.png
$ ls -l phone.png phone-strip.png | awk '{print $5, $9}'
12680 phone-strip.png
13981 phone.png
```
