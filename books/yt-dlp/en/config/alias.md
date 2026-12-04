# `--alias` / `-t`: name a set of options

Options in the configuration file apply to every run. But some combinations you want to use only "for music" or only "when I want a small file". You could split the configuration files by purpose and have `--config-locations` read them, but an easier way is to give a set of options a name so that you can use it as a new option.

## `--alias`: create your own option

`--alias` takes two arguments: a name, and the string of options it expands to.

```console
$ yt-dlp --alias 'small,-s' '-S +size,+br -o %(id)s.%(ext)s' --small --print filename --print format_id 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
SkVqJ1SGeL0.mp4
160+139-drc
```

This creates a new option, `--small`, and uses it on the same line. `--small` expanded to `-S +size,+br -o %(id)s.%(ext)s`.

You can write several names, separated by `,`. A name that does not start with `-` gets `--` added, so `small` becomes `--small`. The example above also defined the short form `-s`.

**If you give an alias the same name as an existing option, the original option can no longer be used.** The `-s` in the example above is originally the short form of `--simulate`. In real use, choose names that do not collide with others.

You normally write `--alias` in the configuration file.

```sh
# Put this in ~/.config/yt-dlp/config
--alias small "-S +size,+br"
--alias music "-x --audio-format mp3 --embed-metadata --embed-thumbnail"
```

The aliases you define are listed near the end of the `--help` output.

```console
$ yt-dlp --alias small '-S +size,+br' --help | grep -A1 'Aliases:'
  Aliases:
    --small                         -S +size,+br
--
  Preset Aliases:
    Predefined aliases for convenience and ease of use. Note that future
```

## Aliases that take arguments

If you write `{0}` in the string it expands to, the alias takes an argument. The value you pass goes where `{0}` is.

```sh
# Put this in ~/.config/yt-dlp/config
--alias mp3-quality,-Q "-x --audio-format mp3 --audio-quality {0}"
```

Now `-Q 2` expands to `-x --audio-format mp3 --audio-quality 2`. The syntax is that of Python's `str.format`, and if you write `{0}` in several places, the same value goes into each.

You can also use another alias inside an alias. To prevent aliases from calling each other endlessly, a single alias is expanded at most 100 times.

## `-t`: the built-in presets

`-t` (`--preset-alias`) uses aliases that yt-dlp provides in advance. The `-t mp3` used in [`-x` / `-t`: extract only the audio](../basics/audio.md) is one of them. Each one expands as follows.

`-t mp3`

```text
-f 'ba[acodec^=mp3]/ba/b' -x --audio-format mp3
```

`-t aac`

```text
-f 'ba[acodec^=aac]/ba[acodec^=mp4a.40.]/ba/b' -x --audio-format aac
```

`-t mp4`

```text
--merge-output-format mp4 --remux-video mp4 -S vcodec:h264,lang,quality,res,fps,hdr:12,acodec:aac
```

`-t mkv`

```text
--merge-output-format mkv --remux-video mkv
```

`-t sleep`

```text
--sleep-subtitles 5 --sleep-requests 0.75 --sleep-interval 10 --max-sleep-interval 20
```

`-t mp3` and `-t aac` select audio in the target codec if the site has it, because that avoids compressing it again. If the site does not, they select the best audio and convert it.

The `-S` of `-t mp4` puts `vcodec:h264` at the front of the default sort order and `acodec:aac` at the end. Only the video codec comes before the resolution, so the resolution is not sacrificed ([`-S`: reorder the criteria for "best"](../format/sort.md)).

You can write `-t` more than once. You can combine presets, as in `-t mp4 -t sleep`.

After a preset expands, it is treated like ordinary options. If you write `-t mp4 -S res:720`, you get `mp4` with H.264 and AAC, limited to 720p.

```console
$ yt-dlp -t mp4 -S res:720 -O '%(format_id)s %(resolution)s %(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
136+140 1280x720 mp4
```

The `-S` written later is added in front, so in the sort the resolution takes priority over H.264.
