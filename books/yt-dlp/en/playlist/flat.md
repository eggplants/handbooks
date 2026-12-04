# `--flat-playlist` / `-a`: get only the list, pass URLs in bulk

If all you want to know is what is in a playlist, there is no need to extract each video. Conversely, you may want to download many videos that are not gathered in a playlist.

## `--flat-playlist`: list without extracting

With `--flat-playlist`, yt-dlp stops after reading the playlist's list and does not extract each video. Combined with `--print`, it lets you pull out the list in whatever form you like.

```console
$ yt-dlp --flat-playlist -I 1:3 --print '%(id)s %(duration_string)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
39h7ZJbRcsw 1:22 OVERGROWN - Blender Feature Film (Teaser)
l5OZu-IrXpw 6:31 SINGULARITY - Painterly Space Adventure
nV_awXI9XJY 4:21 Project Gold - Blender Stylized Rendering Showcase
```

Only the playlist's pages are accessed, so it finishes in a few seconds for 18 videos or for 1,000.

The fields you can use are limited to the information the site puts in its list. On YouTube you can get the title, the length, the view count, and the video URL, but not the upload date or the list of formats. Fields that cannot be obtained become `NA`. If you add `--extractor-args "youtubetab:approximate_date"`, the YouTube upload date is filled in with an approximate value worked out backward from a display such as "3 weeks ago".

Combined with `-J`, the whole list becomes one JSON document. [Summarize a playlist with `jq`](../recipes/jq.md) has an example that uses this for tallying.

## Write the list to a file

`--print-to-file` appends the same content as `--print` to a file.

```console
$ yt-dlp -q --flat-playlist -I 1:3 --print-to-file '%(webpage_url)s' urls.txt 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
$ cat urls.txt
https://www.youtube.com/watch?v=39h7ZJbRcsw
https://www.youtube.com/watch?v=l5OZu-IrXpw
https://www.youtube.com/watch?v=nV_awXI9XJY
```

Since it appends, running the same command twice duplicates the lines.

## `-a`: read URLs from a file

`-a` (`--batch-file`) processes the URLs written in a file from top to bottom.

```console
$ cat urls.txt
# Blender short films
https://www.youtube.com/watch?v=SkVqJ1SGeL0
https://www.youtube.com/watch?v=Z4C82eyhwgU

; Archive
https://archive.org/details/BigBuckBunny_124
$ yt-dlp -a urls.txt --print '%(extractor)s %(id)s %(title)s'
youtube SkVqJ1SGeL0 Caminandes 3: Llamigos
youtube Z4C82eyhwgU "Caminandes 2: Gran Dillama" - Blender Animated Short
archive.org BigBuckBunny_124 Big Buck Bunny
```

Write one URL per line. Lines that start with `#`, `;`, or `]` are skipped as comments, and blank lines are ignored. You can mix URLs from different sites. If you write a playlist URL, its contents are expanded.

If you pass `-` instead of a file name, yt-dlp reads from standard input. You can feed it the output of other commands directly.

```console
$ grep -o 'https://www.youtube.com/watch?v=[A-Za-z0-9_-]*' notes.md | yt-dlp -a -
```

You can use URLs on the command line together with `-a`. The URLs in the file are processed first, and the command-line URLs come after.

## Get a list, then choose and pass

You can use a two-step approach: edit a list made with `--flat-playlist`, then pass it with `-a`. This suits cases where the conditions are so involved that they are hard to write with `--match-filters`.

```console
$ yt-dlp --flat-playlist --print '%(webpage_url)s %(title)s' URL > list.txt
$ $EDITOR list.txt
$ cut -d' ' -f1 list.txt | yt-dlp -a -
```

Here the unneeded lines are deleted in an editor before the list is passed on. If you keep the title after each URL, you can tell which line is which video.

## Multiple URLs and automatic numbers

When you download in bulk with `-a` or several URLs, there is no playlist, so `playlist_index` cannot be used. When you want a running number, use `autonumber`.

```console
$ yt-dlp -a urls.txt -o '%(autonumber)03d %(title)s.%(ext)s'
```

`autonumber` increases from 1 in the order of download in that run. It goes back to 1 on every run, so numbers collide if you download more later.
