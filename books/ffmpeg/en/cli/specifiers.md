# Stream specifiers: reading the `:v` in `-c:v`

`-c:v`, `-b:a`, `-metadata:s:a:0`. Many `ffmpeg` options have a few characters attached after a colon. They look like part of the option name, but they are not. What follows the colon specifies which streams the option applies to. This part is called the stream specifier.

`-c:v libx264` is the option `-c` with the specifier `v` attached, and you read it as "set the encoder of the video streams to libx264". `-c copy`, with no specifier, applies to all streams.

## Forms of specifiers

| Specifier | Selected streams |
|---|---|
| None | All streams |
| `v` | All video streams |
| `a` | All audio streams |
| `s` | All subtitle streams |
| `1` | The stream numbered 1 |
| `a:1` | The second audio stream |
| `m:language:eng` | Streams whose `language` metadata is `eng` |

All numbers count from 0. The `1` in `a:1` is a number counted among the audio streams only. Checking with `movie.mkv` gives the following.

```console
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 movie.mkv
0,h264,video
1,aac,audio,jpn
2,aac,audio,eng
3,ass,subtitle,jpn
```

The English audio is number 2 overall but number 1 among the audio streams. The specifiers `2` and `a:1` select the same stream. The overall number varies from one input to another, so counting by type, as in `a:1`, is easier to reuse with other files.

`ffprobe` accepts the same specifiers. Pass one to `-select_streams` and it displays only the selected streams.

```console
$ ffprobe -v error -select_streams a:1 -show_entries stream=index,codec_name:stream_tags=language -of csv=p=0 movie.mkv
2,aac,eng
```

## The later setting wins

If you write the same option several times with different specifiers, then for each stream the last one that matches it is used. "Copy everything, except that the second audio stream becomes Opus" can be written as follows.

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy -c:a:1 libopus mixed.mkv
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 mixed.mkv
0,h264,video
1,aac,audio,jpn
2,opus,audio,eng
3,ass,subtitle,jpn
```

`-c copy` matches all streams, and `-c:a:1 libopus` matches only the English audio. Both match the English audio, so the later one, `libopus`, was used. If you reverse the order and write `-c:a:1 libopus -c copy`, `-c copy` comes last and everything is copied.

**In an output option, the specifier counts the streams of the output.** The `1` in `-c:a:1` is the second audio stream that goes into the output, not the second audio stream of the input. When you have reordered streams or selected only some of them with `-map`, you count in the order after the selection.

## Options that accept a specifier

A specifier can be attached to options that can hold a separate value for each stream. Here are the ones you will use most often.

| Option | What it sets |
|---|---|
| `-c` | The encoder, or `copy` |
| `-b` | Bitrate: `-b:v 2M`, `-b:a 128k` |
| `-q` | Quality. The meaning differs from encoder to encoder |
| `-filter` | Filters. `-filter:v` can be written `-vf`, and `-filter:a` can be written `-af` |
| `-frames` | Number of frames to write: `-frames:v 1` |
| `-metadata` | Metadata. As in `-metadata:s:a:0`, write the specifier after `s:` |
| `-disposition` | Marks such as the default stream |

`-metadata` alone is written a little differently. `-metadata title=...` applies to the whole file, and `-metadata:s:a:0 language=jpn` applies to the first audio stream. The `s:` means "of the stream" and is unrelated to the `s` of subtitles. This is explained in detail in [`-metadata` / `-map_metadata` / `-disposition`: rewrite tags](../meta/metadata.md).

Older forms such as `-vcodec`, `-acodec`, `-vf`, `-af`, and `-vframes` also remain, and they mean the same as `-c:v`, `-c:a`, `-filter:v`, `-filter:a`, and `-frames:v`, respectively. This book uses `-c:v`, `-c:a`, `-vf`, `-af`, and `-frames:v`.
