# `-f`: specify formats with selectors

The string you pass to `-f` is called a selector. Writing a single ID, as in `-f 18`, is the simplest selector, but IDs differ from video to video, so you cannot reuse one for other videos. Selectors also have names for writing "the best video" and "the best audio" without IDs, and symbols for combining them.

## The default selector

When you do not pass `-f`, the selector is `bv*+ba/b`. The following two commands select the same format.

```console
$ yt-dlp -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+251 1920x1080 webm
$ yt-dlp -f 'bv*+ba/b' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+251 1920x1080 webm
```

`bv*+ba/b` is made of three names and two symbols. Once you know how to read it, you can read other selectors the same way.

## Names: `b`, `bv`, `ba`

| Name | Long name | Format selected |
|---|---|---|
| `b` | `best` | The best of the formats that have video and audio together |
| `bv` | `bestvideo` | The best of the video-only formats |
| `bv*` | `bestvideo*` | The best of the formats that contain video. It may also contain audio |
| `ba` | `bestaudio` | The best of the audio-only formats |
| `b*` | `best*` | The best of the formats that contain video or audio |

**`b` is not "the best format".** It is the best among the formats that have video and audio together. On YouTube, the only such format is the 360p `18`.

```console
$ yt-dlp -f b -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18 640x360 mp4
```

Writing `-f best` looks as if it would give you the highest quality, but on YouTube it selects a low quality instead. If you want the highest quality, the right thing to do is to leave out `-f`.

Replacing `b` with `w` gives `w`, `wv`, and `wa` (`worst`, `worstvideo`, `worstaudio`), which select the worst format. The "worst" format is rarely what you want, though. If you want a small file, it is better to change the sort criteria, as in `-S +size` ([`-S`: reorder the criteria for "best"](sort.md)).

Adding `.2` after a name selects the second best. `bv.2` is the second-best video-only format.

## Symbols: `+`, `/`, `,`

!["+" merges, "/" tries from the left, "," saves separately](../images/selector-ops.svg)

`+` downloads the formats on both sides and merges them into one file. `bv+ba` merges the best video and the best audio. Merging requires ffmpeg.

`/` tries the alternatives from the left and uses the first one that can be found. Read `bv*+ba/b` as: try `bv*+ba` first, and use `b` if that cannot be selected. On sites where video and audio are not separate, `bv*+ba` does not work, so `b` is used.

```console
$ yt-dlp -f 999 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
ERROR: [youtube] SkVqJ1SGeL0: Requested format is not available. Use --list-formats for a list of available formats
$ yt-dlp -f 999/18 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18 640x360 mp4
```

There is no format with the ID `999`, so the first command fails. The second moves on to the `18` on the right of the `/`. When the available formats differ from video to video, as in a playlist, putting a broad specification such as `/b` as the last alternative means fewer videos stop with an error.

`,` saves the formats on both sides as separate files.

```console
$ yt-dlp -f 'bv,ba' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399 1920x1080 mp4
251 audio only webm
```

When you download several formats with `,`, put `%(format_id)s` in the output template so that the file names do not collide (`-o "%(title)s.f%(format_id)s.%(ext)s"`).

When the three symbols are mixed, `,` is outermost, `/` is next, and `+` is innermost. To change the order, group with `( )`. You can also apply a filter to a whole group, as in `(bv*+ba/b)[height<=720]`.

## Merge more than one video or audio stream

Even if you join three or more formats with `+`, by default only the first format that contains video and the first that contains audio are used. To make a file with two audio tracks, add `--audio-multistreams`.

```console
$ yt-dlp -f 'bv*+ba+ba.2' --audio-multistreams -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+251+140 1920x1080 mkv
```

Use this for a video that comes with audio in several languages when you want more than one language in the same file. To include more than one video, add `--video-multistreams`.

## Other forms

- Writing an extension, as in `-f mp4`, selects the best of the formats with that extension that have video and audio together. The extensions you can write are `3gp`, `aac`, `flv`, `m4a`, `mp3`, `mp4`, `ogg`, `wav`, and `webm`.
- `-f all` saves all formats as separate files.
- `-f -` asks for a selector interactively for each video.
