# `--split-chapters` / `--remove-chapters`: split or cut by chapter

Lecture videos and videos that hold a whole album often have chapters. A chapter is a heading placed on the video's timeline. yt-dlp reads a site's chapters, and you can use them to split the video or to remove particular chapters.

## `--split-chapters`: make one file per chapter

After downloading a video, `--split-chapters` splits it into one file per chapter.

```console
$ yt-dlp -f 18 --split-chapters 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Sleeping 5.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 24.62MiB/s
[SplitChapters] Splitting video by chapters; 7 chapters found
[SplitChapters] Chapter 001; Destination: Sprite Fright - Blender Open Movie - 001 Arrival at the forest [_cMxraX_5RE].mp4
[SplitChapters] Chapter 002; Destination: Sprite Fright - Blender Open Movie - 002 Campsite disruption [_cMxraX_5RE].mp4
[SplitChapters] Chapter 003; Destination: Sprite Fright - Blender Open Movie - 003 Discovery of the sprites [_cMxraX_5RE].mp4
[SplitChapters] Chapter 004; Destination: Sprite Fright - Blender Open Movie - 004 Forest defenders appear [_cMxraX_5RE].mp4
[SplitChapters] Chapter 005; Destination: Sprite Fright - Blender Open Movie - 005 Nature fights back [_cMxraX_5RE].mp4
[SplitChapters] Chapter 006; Destination: Sprite Fright - Blender Open Movie - 006 Restoring balance [_cMxraX_5RE].mp4
[SplitChapters] Chapter 007; Destination: Sprite Fright - Blender Open Movie - 007 Credits [_cMxraX_5RE].mp4
```

Each chapter file is named `TITLE - NUMBER CHAPTER_TITLE [ID].EXT`. **The whole file from before the split is also left in place, not deleted.**

```console
$ ls
Sprite Fright - Blender Open Movie - 001 Arrival at the forest [_cMxraX_5RE].mp4
Sprite Fright - Blender Open Movie - 002 Campsite disruption [_cMxraX_5RE].mp4
...
Sprite Fright - Blender Open Movie - 007 Credits [_cMxraX_5RE].mp4
Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
```

If you do not need the whole file, clean it up with `--exec` or delete it by hand later.

You can change the names of the chapter files with the output template's `chapter:` prefix. The fields you can use are `section_number`, `section_title`, `section_start`, and `section_end`.

```console
$ yt-dlp --split-chapters -o 'chapter:%(title)s/%(section_number)02d %(section_title)s.%(ext)s' URL
```

For a video that holds a whole album, you can combine this with `-x` to make an audio file for each song.

Unlike `--download-sections`, `--split-chapters` downloads the whole video and then splits it. If you want only one chapter, `--download-sections` in [Working with parts of a video](README.md) uses less bandwidth.

For a video with no chapters, `[SplitChapters] Chapter information is unavailable` is shown and the file is not split.

## `--remove-chapters`: remove chapters

`--remove-chapters` cuts out of the video the chapters whose titles match a regular expression.

```console
$ yt-dlp -f 18 --remove-chapters 'Credits' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Sleeping 4.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 37.11MiB/s
[ModifyChapters] Removing chapters from Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
Deleting original file Sprite Fright - Blender Open Movie [_cMxraX_5RE].uncut.mp4 (pass -k to keep)
```

The final `Credits` chapter is removed, and the rest becomes one continuous video. The video from before the cut is kept for the time being under a name with `.uncut` inserted, and is deleted when processing finishes.

As with `--download-sections`, the cuts snap to keyframe positions, and you add `--force-keyframes-at-cuts` to cut accurately. If you write the option more than once, all the matching chapters are removed.

## Specifying by time does not work

The help says `--remove-chapters` takes the same form as `--download-sections`. Writing `*START-END` should let you specify by time, but the version this book covers has two bugs.

**If you specify only a time, nothing is removed.** There is no error or warning, and the video stays 630 seconds long.

```console
$ yt-dlp -f 18 --remove-chapters '*0:00-0:10' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 29.80MiB/s
$ ffprobe -v error -show_entries format=duration -of csv=p=0 *.mp4
629.841270
```

There is no `[ModifyChapters]` line; the removal step itself did not run. If you write it together with a specification by chapter name, an exception is raised right at startup.

```console
$ yt-dlp -f 18 --remove-chapters 'Credits' --remove-chapters '*0:00-0:10' 'https://www.youtube.com/watch?v=_cMxraX_5RE' 2>&1 | tail -1
TypeError: cannot use 'list' as a set element (unhashable type: 'list')
```

To remove a section you specified by time, download the video first and cut it with ffmpeg, or download the sections you want to keep with `--download-sections`.

## Embed chapters

When you want to keep the chapters inside the video file without splitting or removing anything, use `--embed-chapters` ([`--embed-thumbnail` / `--embed-metadata`: embed thumbnails and tags](../meta/embed.md)). In a player that supports chapters, the breaks appear on the seek bar.

If you give it together with `--remove-chapters`, the embedded chapters are shifted to match the times after the removal.

```console
$ yt-dlp -f 18 --remove-chapters 'Campsite' --embed-chapters 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[ModifyChapters] Removing chapters from Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
Deleting original file Sprite Fright - Blender Open Movie [_cMxraX_5RE].uncut.mp4 (pass -k to keep)
[Metadata] Adding metadata to "Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4"
$ ffprobe -v error -show_entries chapter=start_time,end_time:chapter_tags=title -of csv=p=0 *.mp4
0.000000,74.000000,Arrival at the forest
74.000000,116.000000,Discovery of the sprites
116.000000,181.000000,Forest defenders appear
181.000000,398.000000,Nature fights back
398.000000,474.000000,Restoring balance
474.000000,550.000000,Credits
```

The second chapter, which was 80 seconds long, is gone, and the later chapters have each moved 80 seconds earlier.
