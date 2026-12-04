# `-f` filters: narrow formats by condition

When there are formats you want to exclude, such as "I do not need 1080p" or "my device cannot play AV1", write a condition in `[...]` after the selector's name. Formats that do not meet the condition drop out of that name's candidates.

```console
$ yt-dlp -f 'bv*[height<=480]+ba/b[height<=480]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
397+251 854x480 webm
```

`bv*[height<=480]` selects the best of the formats that contain video and have a height of 480 or less. `[` and `<` are special characters for the shell, so put the whole selector in quotes.

## Numeric conditions

Numeric fields are compared with `<`, `<=`, `>`, `>=`, `=`, and `!=`.

| Field | Meaning |
|---|---|
| `height`, `width` | The height and width of the video |
| `fps` | The frame rate |
| `filesize` | The file size, only when the site gives an exact value |
| `filesize_approx` | The approximate file size |
| `tbr`, `vbr`, `abr` | The average bitrate of the whole, the video, and the audio (kbps) |
| `asr` | The audio sampling rate (Hz) |
| `audio_channels` | The number of audio channels |

Sizes can take units, such as `10M` and `500k`.

## String conditions

String fields are compared with these operators.

| Operator | Meaning |
|---|---|
| `=` | Equals |
| `^=` | Starts with |
| `$=` | Ends with |
| `*=` | Contains |
| `~=` | Matches a regular expression |

Putting `!` before an operator reverses the condition (`!*=` means "does not contain"). The fields you can compare include `ext`, `vcodec`, `acodec`, `container`, `protocol`, `language`, `format_id`, `format_note`, and `resolution`. You can use the values shown in the `-F` table directly in conditions.

```console
$ yt-dlp -f 'bv[vcodec^=avc1]+ba[ext=m4a]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
137+140 1920x1080 mp4
```

This selects an H.264 video (`vcodec` starts with `avc1`) and `m4a` audio. You can chain conditions, as in `[height<=720][vcodec^=avc1]`. When you chain conditions, only the formats that satisfy all of them remain.

When a value contains spaces or symbols other than `._-`, put the value in quotes.

## Formats with unknown values

Some formats have values that the site does not report. **A format whose value is unknown is dropped as not meeting the condition.** This is a cause of unexpected errors.

```console
$ yt-dlp -f 'b[filesize<10M]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
ERROR: [youtube] SkVqJ1SGeL0: Requested format is not available. Use --list-formats for a list of available formats
```

The file size of `18` is about 6.4 MiB, which is smaller than 10 MiB. It is still not selected, because `18` has only an approximate size and no `filesize` value. In the `-F` table, the formats with `≈` or `~` before the size are of this kind.

Adding `?` after an operator keeps the formats whose value is unknown.

```console
$ yt-dlp -f 'b[filesize<?10M]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18 640x360 mp4
```

`<?` means "smaller than 10 MiB, or the size is unknown". Because it lets formats through even when their size is unknown, it is a poor fit when you must keep the size down. In that case, do not exclude formats with a condition; prefer small ones with `-S` ([`-S`: reorder the criteria for "best"](sort.md)).

## Download every format that matches

Filters can also be attached to `all`. The next example selects every audio-only format that can be downloaded over `https`.

```console
$ yt-dlp -f 'all[vcodec=none][protocol=https]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
251 audio only webm
140 audio only m4a
251-drc audio only webm
140-drc audio only m4a
250 audio only webm
249 audio only webm
139 audio only m4a
250-drc audio only webm
249-drc audio only webm
139-drc audio only m4a
```

A format with no video has the `vcodec` value `none`. Likewise, a format with no audio has `acodec` set to `none`. `bv` means the same as `b*[acodec=none]`, and `ba` means the same as `b*[vcodec=none]`.

## Combine filters with `/`

If no format meets the condition, the result is an error, so follow a selector that uses filters with looser alternatives, joined by `/`.

```console
$ yt-dlp -f 'bv*[height<=480]+ba/b[height<=480]/wv*+ba/w' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

If nothing is 480p or lower, this selects the lowest quality. A wish like this, "the closest one if there is no exact match", can be written more briefly with `-S` on the next page.
