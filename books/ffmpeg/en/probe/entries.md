# `-show_entries` / `-of`: extract only the fields you need

You want to put the length of a video into a variable in a shell script. You could cut it out of the `-show_format` output with `grep` and `cut`, but it is more reliable to have `ffprobe` print only the value you need in the first place. `-show_entries` decides what to print, and `-of` decides in what form.

## `-show_entries`: choose fields

Give `-show_entries` "level name=item names". Separate items with `,` and levels with `:`.

```console
$ ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height input.mp4
[STREAM]
codec_name=h264
width=1280
height=720
[/STREAM]
[STREAM]
codec_name=aac
[/STREAM]
[FORMAT]
duration=10.000000
size=4069123
[/FORMAT]
```

The level names are `format`, `stream`, `packet`, and `frame`. For item names, use the name on the left of the `name=value` pairs displayed by `-show_format` and `-show_streams`, exactly as it appears.

Select tags with `format_tags` and `stream_tags`, and marks with `stream_disposition`.

```console
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language:stream_disposition=default movie.mkv
[STREAM]
index=0
codec_type=video
DISPOSITION:default=1
[/STREAM]
[STREAM]
index=1
codec_type=audio
DISPOSITION:default=1
TAG:language=jpn
[/STREAM]
[STREAM]
index=2
codec_type=audio
DISPOSITION:default=0
TAG:language=eng
[/STREAM]
[STREAM]
index=3
codec_type=subtitle
DISPOSITION:default=0
TAG:language=jpn
[/STREAM]
```

## `-select_streams`: choose streams

When you want information only about the video, give `-select_streams` a stream specifier. `v:0` is the first video stream.

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height input.mp4
[STREAM]
codec_name=h264
width=1280
height=720
[/STREAM]
```

## `-of`: choose the output format

Choose the output format with `-of`. It is the short form of `-output_format`.

| Format | Shape |
|---|---|
| `default` | `name=value` lines enclosed in `[STREAM]` |
| `csv` | One comma-separated line |
| `flat` | Lines with the levels joined by `.`, such as `streams.stream.0.width=1280` |
| `json` | JSON |
| `xml` | XML |

Options for each format follow the format name after an `=` and are separated by `:`.

### Extract a single value

With the `default` format, specify `noprint_wrappers=1`, which removes the enclosing lines, and `nokey=1`, which removes the names, and only the value remains. They can be shortened to `nw=1` and `nk=1`.

```console
$ ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4
10.000000
```

To put the value into a shell variable, write the following.

```console
$ duration=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4); echo "$duration seconds"
10.000000 seconds
```

### Put several values on one line

The `csv` format puts the values on one line. `p=0` removes the level name that would otherwise start the line. You can change the separator, as in `s=x`, so you can extract the resolution in the form `1280x720`.

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x input.mp4
1280x720
```

**The values come out in the order `ffprobe` decides, not the order you wrote in `-show_entries`.** Even if you write `stream=height,width`, the output is in the order width, height.

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=height,width -of csv=p=0:s=x input.mp4
1280x720
```

If you do not want to risk mixing up the order, use `default=nw=1`, which keeps the names, or the JSON below.

### Get JSON output

JSON is easy to handle when there are many items or when you pass the output to another program.

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate -of json input.mp4
{
    "streams": [
        {
            "codec_name": "h264",
            "width": 1280,
            "height": 720,
            "r_frame_rate": "30/1"
        }
    ]
}
```

Combined with `jq`, you can extract values subject to conditions. `jq` is a command that picks values out of JSON. The following example prints all the information as JSON and extracts the resolution and codec from the video stream.

```console
$ ffprobe -v error -show_format -show_streams -of json input.mp4 | jq -r '.streams[] | select(.codec_type=="video") | "\(.width)x\(.height) \(.codec_name)"'
1280x720 h264
```

## Show values in readable units

By default, values are printed as numbers in seconds, bytes, and bits per second. For human reading, you can add units.

```console
$ ffprobe -v error -show_entries format=duration,size,bit_rate -sexagesimal -unit -prefix -of default=nw=1 input.mp4
duration=0:00:10.000000
size=4.069123 Mbyte
bit_rate=3.255298 Mbit/s
```

`-sexagesimal` puts times in the form `hours:minutes:seconds`, `-unit` adds units, and `-prefix` adds prefixes such as M and K to scale the numbers. There is also `-pretty`, which combines the three. When you use the values as numbers in a script, leave them off.

## Commonly used fields

| Item | Meaning |
|---|---|
| `format=duration` | Length (seconds) |
| `format=size` | File size (bytes) |
| `format=bit_rate` | Overall bitrate (bits per second) |
| `format=format_name` | Container format |
| `stream=codec_name` | Codec |
| `stream=codec_type` | Type (`video`, `audio`, `subtitle`) |
| `stream=width,height` | Resolution |
| `stream=pix_fmt` | Pixel format |
| `stream=r_frame_rate` | Frame rate. Shown as a fraction such as `30/1` |
| `stream=sample_rate,channels` | Sample rate and channel count |
| `stream=nb_frames` | Number of frames. `N/A` if the container does not record it |

## When there is an error

If `ffprobe` cannot read a file, it returns a nonzero exit code. You can use this to find broken files.

```console
$ ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 missing.mp4; echo "exit=$?"
missing.mp4: No such file or directory
exit=1
```
