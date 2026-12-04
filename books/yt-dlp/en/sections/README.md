# Working with parts of a video

Out of a two-hour lecture, you need only the ten minutes of questions and answers. Downloading the whole thing and then cutting those minutes out wastes time and bandwidth. yt-dlp can download just part of a video, split it into files by chapter, or remove segments you do not need.

![On the timeline of one video, take only the specified section, split by chapter, or remove a part](../images/timeline.svg)

There are three ways to specify a segment, and each gives a different result.

| What you want | Option | What is downloaded |
|---|---|---|
| Take only a part | `--download-sections` | Only the specified section |
| Split into files by chapter | `--split-chapters` | The whole video |
| Remove a part | `--remove-chapters`, `--sponsorblock-remove` | The whole video |

All of them use ffmpeg.

## `--download-sections`: specify by time

If you pass `--download-sections` a time in the form `*START-END`, only that section is downloaded. The `*` at the start shows that you are specifying by time.

```console
$ yt-dlp -f 18 --download-sections '*1:00-1:20' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[info] _cMxraX_5RE: Downloading 1 time ranges: 60.0-80.0
[download] Sleeping 3.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
...
[download] 100% of    1.00MiB in 00:00:00 at 1.66MiB/s
$ ffprobe -v error -show_entries format=duration -of csv=p=0 *.mp4
20.041992
```

Only 20 seconds were downloaded from a video that is 10 minutes 30 seconds long. The download was 1 MiB, far smaller than the 23.82 MiB of the whole video.

ffmpeg does the section download. The part omitted as `...` contains several dozen lines of ffmpeg log. **This log shows the URL of the video data as is. A YouTube URL contains the IP address you connected from.** When you show the output to someone or paste it into a bug report, remove this part.

Times are written as follows.

| Form | Section |
|---|---|
| `*1:00-1:20` | From 1 minute to 1 minute 20 seconds |
| `*90-120` | From 90 seconds to 120 seconds |
| `*10:15-inf` | From 10 minutes 15 seconds to the end |
| `*-30-inf` | The last 30 seconds |
| `*from-url` | Between the start and end times that the URL specifies (such as `?t=90`) |

A negative time counts from the end of the video.

## Specify by chapter name

Without the `*`, the value is treated as a regular expression matched against chapter titles. The sections of the chapters that match are downloaded.

```console
$ yt-dlp -f 18 --download-sections 'Campsite' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[info] _cMxraX_5RE: Downloading 1 time ranges: 74.0-154.0
...
$ ffprobe -v error -show_entries format=duration -of csv=p=0 *.mp4
80.125000
```

The chapter named `Campsite disruption` (74 to 154 seconds) was selected. You can check a video's chapters as follows.

```console
$ yt-dlp --print '%(chapters.:.{start_time,title})j' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
[{"start_time": 0, "title": "Arrival at the forest"}, {"start_time": 74, "title": "Campsite disruption"}, {"start_time": 154, "title": "Discovery of the sprites"}, {"start_time": 196, "title": "Forest defenders appear"}, {"start_time": 261, "title": "Nature fights back"}, {"start_time": 478, "title": "Restoring balance"}, {"start_time": 554, "title": "Credits"}]
```

## Download several sections

You can write `--download-sections` more than once. You can also separate sections with `,` inside one value, as in `*0:30-0:40,5:00-5:10`. With the default file name, however, the second and later sections are not saved.

```console
$ yt-dlp -f 18 --download-sections '*0:30-0:40' --download-sections '*5:00-5:10' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 2 time ranges: 30.0-40.0, 300.0-310.0
[download] Sleeping 6.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
...
[download] 100% of  755.23KiB in 00:00:00 at 3.16MiB/s
[download] Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4 has already been downloaded
[download] 100% of  755.23KiB
$ ls
Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
```

**The file name is the same even though the sections differ, so the second section is skipped as "already downloaded".** There is no error, and only one file is created.

When you download several sections, put fields that identify the section in the output template.

```console
$ yt-dlp -f 18 --download-sections '*0:30-0:40' --download-sections '*5:00-5:10' -o '%(title)s %(section_start)d-%(section_end)d.%(ext)s' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[download] Destination: Sprite Fright - Blender Open Movie 30-40.mp4
...
[download] Destination: Sprite Fright - Blender Open Movie 300-310.mp4
...
$ ls
Sprite Fright - Blender Open Movie 300-310.mp4
Sprite Fright - Blender Open Movie 30-40.mp4
```

There are four section fields: `section_start`, `section_end`, `section_title`, and `section_number`. When you select by chapter name, `section_title` holds the chapter's title.

## Accuracy of the cuts

A video is compressed relative to images called keyframes, which occur every few seconds. Data can be cut without re-encoding only at keyframe positions, so the start and end of a cut-out video can be off by a few seconds from the times you specified. The first frames may also look frozen for a moment.

With `--force-keyframes-at-cuts`, yt-dlp re-encodes the video so that keyframes fall on the cuts, and then cuts at exactly the times you specified. Re-encoding takes time and lowers the quality slightly. Use it only when you need accurate cuts.
