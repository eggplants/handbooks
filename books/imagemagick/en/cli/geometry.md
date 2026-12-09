# Writing geometry

The arguments of `-resize 50%`, `-crop 100x100+10+20`, `-extent 160x160`, `-size 320x200`, and `-thumbnail 200x200>` look much alike. All of them are written in a format called geometry.

```text
[scale%[xscale%]] | [width][xheight][{+|-}x][{+|-}y][flags]
```

You may write only one of the width and the height. `+x+y` is an offset, which gives a distance from the top-left corner of the image.

## Size

The size specification is easiest to understand if you look at the result with `-resize`. The following table shows the size you get when you give each specification to the 320×200 `scene.png`.

| Specification | Meaning | Result |
|---|---|---|
| `160` | Set the width to 160. The height follows from the aspect ratio | 160x100 |
| `x100` | Set the height to 100 | 160x100 |
| `160x160` | The largest size that fits in a 160×160 box | 160x100 |
| `50%` | 50% in both directions | 160x100 |
| `50%x25%` | 50% of the width, 25% of the height | 160x50 |
| `200%` | 200% in both directions | 640x400 |

```console
$ for g in 160 x100 160x160 50% 50%x25% 200%; do printf '%-9s' "$g"; magick scene.png -resize "$g" -format '%wx%h\n' info:; done
160      160x100
x100     160x100
160x160  160x100
50%      160x100
50%x25%  160x50
200%     640x400
```

## Flags

A symbol that you add after the size changes how the size is interpreted.

| Flag | Meaning | Result with `160x160` |
|---|---|---|
| `!` | Ignore the aspect ratio and use the size as given | 160x160 |
| `^` | The smallest size that covers the given size | 256x160 |
| `>` | Shrink only if larger than the given size | 160x100 |
| `<` | Enlarge only if smaller than the given size | 320x200 |
| `@` | Upper limit of the area (in pixels). Write the area before the `@` | 89x56 with `5000@` |

`<` stays at 320x200 because the 320×200 image is larger than the 160×160 box, so it is not a candidate for enlarging.

```console
$ for g in '160x160!' '160x160^' '160x160>' '160x160<' 5000@; do printf '%-10s' "$g"; magick scene.png -resize "$g" -format '%wx%h\n' info:; done
160x160!  160x160
160x160^  256x160
160x160>  160x100
160x160<  320x200
5000@     89x56
```

`!`, `^`, `>`, and `<` are characters the shell interprets, so always put them in quotation marks.

## Offsets

Depending on the operation, `+x+y` stands for the position to crop at, the position to put an image at, or the shift of a margin. Combined with `-gravity`, the reference position changes from the top-left corner ([`-extent` / `-border` / `-gravity`: canvas and margins](../geometry/canvas.md)).

```console
$ magick scene.png -crop 100x50+10+20 +repage -format '%wx%h\n' info:
100x50
```

## Which option takes what

Even with the same format, the meaning differs by operation.

| Option | Meaning of width and height | Meaning of `+x+y` |
|---|---|---|
| `-resize`, `-thumbnail`, `-sample`, `-scale` | The size after conversion (a box) | Not used |
| `-crop` | The size of the region to cut out | The position of the top-left corner of the region |
| `-extent` | The size of the new canvas | The position to shift the image to |
| `-size` | The size of an image about to be created, or a hint when reading | Not used |
| `-geometry` (a setting of `composite` and `montage`) | The size of the image, or the size of a tile | The position to place the image, the spacing of the tiles |
| `-page` | The size of the canvas | The position on the canvas |
