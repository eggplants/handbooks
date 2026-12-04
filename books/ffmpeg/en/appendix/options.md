# Commonly used options

This page collects the options covered in this book by where they are written. The rule about positions is explained in [Building a command line](../cli/README.md).

## Global options

They apply to the whole command. Write them first.

| Option | Meaning | Explained in |
|---|---|---|
| `-y` | Overwrites the output without asking | [`ffmpeg -i`: convert formats](../basics/convert.md) |
| `-n` | Exits without overwriting if the output already exists | Same as above |
| `-v`, `-loglevel` | How much of the log is displayed | [`-hide_banner` / `-loglevel` / `-stats`: read the log and progress output](../basics/log.md) |
| `-hide_banner` | Does not display the version and build configuration | Same as above |
| `-stats`, `-nostats` | Displays, or does not display, the progress line | Same as above |
| `-progress` | Writes the progress in a form that programs can read | Same as above |
| `-report` | Keeps the log in a file | Same as above |
| `-nostdin` | Does not read standard input | [Convert all the videos in a directory](../recipes/batch.md) |
| `-filter_complex` | A filtergraph with multiple inputs or outputs | [`-filter_complex`: connect multiple inputs and outputs](../filters/complex.md) |

## Input options

Written before `-i`, they apply to the input that follows.

| Option | Meaning | Explained in |
|---|---|---|
| `-i` | The input file or URL | [`ffmpeg -i`: convert formats](../basics/convert.md) |
| `-f` | The format of the input, such as `lavfi` or `concat` | [`-f lavfi`: generate test video and audio](../basics/lavfi.md) |
| `-ss` | The position to start reading | [`-ss` / `-t` / `-to`: cut out a range](../time/trim.md) |
| `-sseof` | The position to start reading, counted from the end | Same as above |
| `-t`, `-to` | The length to read, and the position to stop reading | Same as above |
| `-itsoffset` | Shifts the timestamps | [`-c:s`: add and extract subtitles](../meta/subtitles.md) |
| `-framerate` | The frame rate when reading a numbered image sequence | [`-framerate` / `-pattern_type`: make a video from numbered images](../stills/sequence.md) |
| `-loop 1` | Reads an image repeatedly | Same as above |
| `-r` | Ignores the recorded timestamps and reads the input as having this frame rate | [`-r` / `-fps_mode`: change the frame rate](../video/fps.md) |
| `-safe 0` | Allows absolute paths in the concat demuxer | [`concat`: join multiple files](../time/concat.md) |
| `-display_rotation` | Overwrites the rotation information | [`-metadata` / `-map_metadata` / `-disposition`: rewrite tags](../meta/metadata.md) |
| `-hwaccel` | Decodes in hardware | [Hardware encoders](../video/hardware.md) |

## Output options

Written before an output file name, they apply to the output that follows.

### Stream selection and codecs

| Option | Meaning | Explained in |
|---|---|---|
| `-map` | Chooses the streams that go into the output | [`-map`: choose the streams for the output](../cli/map.md) |
| `-vn`, `-an`, `-sn` | Keep video, audio, or subtitles out of the output | Same as above |
| `-c`, `-c:v`, `-c:a`, `-c:s` | The encoder, or `copy` | [`-c copy`: repackage without re-encoding](../basics/copy.md) |
| `-f` | The format of the output | [`ffmpeg -i`: convert formats](../basics/convert.md) |

### Time

| Option | Meaning | Explained in |
|---|---|---|
| `-ss` | The position to start writing. Frames before it are discarded | [`-ss` / `-t` / `-to`: cut out a range](../time/trim.md) |
| `-t`, `-to` | The length to write, and the position to stop writing | Same as above |
| `-shortest` | Ends the output when the shortest stream ends | [`-f lavfi`: generate test video and audio](../basics/lavfi.md) |
| `-frames:v` | The number of video frames to write | [`-frames:v` / `-update`: extract still images](../stills/extract.md) |

### Video

| Option | Meaning | Explained in |
|---|---|---|
| `-crf` | Quality. The libx264 default is 23 | [`libx264` / `libx265`: set quality with `-crf` and `-preset`](../video/x264.md) |
| `-preset` | The balance between speed and compression | Same as above |
| `-tune` | Tuning to suit the kind of video | Same as above |
| `-b:v` | The video bitrate | [`-b:v` / `-pass`: specify the bitrate](../video/bitrate.md) |
| `-maxrate`, `-bufsize` | The bitrate ceiling and the interval over which it is judged | Same as above |
| `-pass` | Which pass of a two-pass encode this is | Same as above |
| `-pix_fmt` | The pixel format | [`-pix_fmt` / `-movflags +faststart`: make an MP4 that plays anywhere](../video/compat.md) |
| `-profile:v`, `-level` | The H.264 profile and level | Same as above |
| `-tag:v` | The codec identifier | Same as above |
| `-g` | The maximum keyframe interval | [Keyframes and `-c copy`: why cuts land in the wrong place](../time/keyframes.md) |
| `-r` | The output frame rate | [`-r` / `-fps_mode`: change the frame rate](../video/fps.md) |
| `-fps_mode` | How frame timestamps are handled | Same as above |
| `-vf` | Video filters | [Filters](../filters/README.md) |
| `-s` | The output size. Using the `scale` filter is better | [`scale` / `crop` / `pad`: change the size](../filters/scale.md) |
| `-q:v` | Quality. 2 to 31 for JPEG | [`-frames:v` / `-update`: extract still images](../stills/extract.md) |

### Audio

| Option | Meaning | Explained in |
|---|---|---|
| `-b:a` | The audio bitrate | [`aac` / `libopus` / `libmp3lame`: choose a codec and bitrate](../audio/codecs.md) |
| `-q:a` | Quality. The meaning differs from encoder to encoder | Same as above |
| `-ar` | The sample rate | [`-ar` / `-ac`: change the sample rate and channel count](../audio/resample.md) |
| `-ac` | The channel count | Same as above |
| `-af` | Audio filters | [`volume` / `loudnorm`: even out the volume](../audio/volume.md) |

### Metadata and container

| Option | Meaning | Explained in |
|---|---|---|
| `-metadata` | Adds tags | [`-metadata` / `-map_metadata` / `-disposition`: rewrite tags](../meta/metadata.md) |
| `-map_metadata` | The input to carry tags over from. `-1` carries nothing over | Same as above |
| `-disposition` | Marks such as the default stream | Same as above |
| `-movflags +faststart` | Puts the index of an MP4 at the front | [`-pix_fmt` / `-movflags +faststart`: make an MP4 that plays anywhere](../video/compat.md) |
| `-update 1` | Writes an image to a single file, not a numbered sequence | [`-frames:v` / `-update`: extract still images](../stills/extract.md) |
| `-hls_time` and others | HLS settings | [Split into HLS](../recipes/hls.md) |

## Filters covered in this book

| Filter | Meaning | Explained in |
|---|---|---|
| `scale`, `crop`, `pad` | Enlarging and shrinking, cutting out, margins | [`scale` / `crop` / `pad`: change the size](../filters/scale.md) |
| `transpose`, `hflip`, `vflip` | Rotation, flipping | Same as above |
| `fps` | Changes the frame rate | [`-r` / `-fps_mode`: change the frame rate](../video/fps.md) |
| `overlay` | Lays one video over another | [`overlay`: lay one video over another](../filters/overlay.md) |
| `drawtext`, `subtitles` | Burns in text and subtitles | [`drawtext` / `subtitles`: burn in text and subtitles](../filters/text.md) |
| `setpts`, `atempo` | Changes the speed of video and audio | [`setpts` / `atempo`: change the speed](../filters/speed.md) |
| `reverse`, `areverse` | Plays in reverse | Same as above |
| `split`, `asplit` | Duplicates video and audio | [`-filter_complex`: connect multiple inputs and outputs](../filters/complex.md) |
| `amix` | Mixes audio | Same as above |
| `concat` | Joins | [`concat`: join multiple files](../time/concat.md) |
| `hstack`, `vstack`, `xstack` | Arranges videos | [`hstack` / `xstack`: arrange videos side by side](../recipes/stack.md) |
| `tile`, `thumbnail` | Arranges in a grid; picks a representative frame | [Create thumbnails and contact sheets](../recipes/thumbnails.md) |
| `palettegen`, `paletteuse` | Makes a GIF palette; uses it | [`palettegen` / `paletteuse`: make a GIF](../stills/gif.md) |
| `volume`, `loudnorm`, `volumedetect` | Changes the volume; evens it out; measures it | [`volume` / `loudnorm`: even out the volume](../audio/volume.md) |
| `pan` | Rearranges channels | [`-ar` / `-ac`: change the sample rate and channel count](../audio/resample.md) |
| `testsrc2`, `smptebars`, `color`, `sine`, `anullsrc` | Generate video and audio | [`-f lavfi`: generate test video and audio](../basics/lavfi.md) |
