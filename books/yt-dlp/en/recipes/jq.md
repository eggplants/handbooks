# Summarize a playlist with `jq`

How many hours does it take to watch a whole playlist? Which is the shortest video? Sometimes you want to know such things before downloading. yt-dlp can output information as JSON, so if you pass it to `jq`, a command for processing JSON, you can write summaries and sorting in one line.

With `--flat-playlist`, yt-dlp does not extract each video, so it finishes in seconds even for a playlist of hundreds.

## Get the total length

```console
$ yt-dlp -J --flat-playlist 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz' | jq '[.entries[].duration] | add / 60 | floor'
115
```

The 18 videos total 115 minutes.

- `-J` makes the whole playlist one JSON document. The list of videos is in `entries`.
- `[.entries[].duration]` pulls out the length of each video (in seconds) and makes an array.
- `add / 60 | floor` adds them up, converts to minutes, and rounds down.

If private or deleted videos are mixed in, the `duration` of those videos is `null`. `jq`'s `add` treats `null` as 0, so the total covers only the videos that could be read.

## Sort from shortest

```console
$ yt-dlp -J --flat-playlist 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz' | jq -r '.entries | sort_by(.duration) | .[:3][] | "\(.duration)\t\(.title)"'
61	The Daily Dweebs - 8K UHD Stereoscopic 3D
82	OVERGROWN - Blender Feature Film (Teaser)
147	"Caminandes 2: Gran Dillama" - Blender Animated Short
```

`sort_by(.duration)` sorts by length, `.[:3]` takes the first three, and the length and title are shown separated by a tab. `-r` outputs the result as raw characters, not as a JSON string.

If you output `"\(.url)"`, you get a list of video URLs. If you pass that to `yt-dlp -a -`, you can download only the videos chosen with `jq`.

```console
$ yt-dlp -J --flat-playlist URL | jq -r '.entries | sort_by(.duration) | .[:3][] | .url' | yt-dlp -a -
```

This lets you make selections that `--match-filters` cannot express, such as "the three shortest".

## Process them one at a time

`-J` outputs nothing until the whole thing has become one JSON document. `-j` outputs one line of JSON per video, so `jq` can process it line by line.

```console
$ yt-dlp -j --flat-playlist URL | jq -r 'select(.duration < 180) | .title'
```

`jq` receives individual objects, not an array, so `.entries[]` is not needed. `-J` suits processing that needs the whole, such as `sort_by`, and `-j` suits selecting and converting.

## Examine formats

The output of `-j` without `--flat-playlist` contains the list of formats as `formats`. You can pull out values that do not appear in the `-F` table from here too.

```console
$ yt-dlp -j 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | jq -r '.formats[] | select(.height == 720 and .protocol == "https") | "\(.format_id) \(.vcodec) \(.filesize)"'
136 avc1.4D401F 11586906
247 vp9 16833637
398 av01.0.05M.08 13425618
```

These are the codecs and exact byte counts of the three 720p formats. You can see that even at the same resolution, the size differs among H.264, VP9, and AV1.

## Without `jq`

If the output is simple, a `--print` template alone is often enough.

```console
$ yt-dlp --flat-playlist --print '%(duration)s %(title)s' URL | sort -n | head -3
```

You need `jq` for summaries such as totals and averages, and when you use values deep inside the JSON as conditions.

**When you save the output of `-j` or `-J` or hand it to someone, watch out for the URLs inside `formats`.** A YouTube URL contains the IP address from which it was obtained. Output with `--flat-playlist` has no `formats`, so there is nothing to worry about there.
