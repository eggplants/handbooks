# `-I`: download part of a playlist

If you know which positions in a playlist you want, specify the numbers with `-I` (`--playlist-items`). Narrowing by number can be decided from the list alone, so yt-dlp does not access the videos that are not selected. When you want a few videos from a playlist of hundreds, this is the fastest method.

The playlist used in the examples in this section contains the following 18 videos.

```console
$ yt-dlp --flat-playlist --print '%(playlist_index)s %(id)s %(duration_string)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
01 39h7ZJbRcsw 1:22 OVERGROWN - Blender Feature Film (Teaser)
02 l5OZu-IrXpw 6:31 SINGULARITY - Painterly Space Adventure
03 nV_awXI9XJY 4:21 Project Gold - Blender Stylized Rendering Showcase
04 u9lj-c29dxI 3:58 WING IT! - Blender Open Movie
05 UXqq0ZvbOnk 4:23 CHARGE - Blender Open Movie
06 _cMxraX_5RE 10:30 Sprite Fright - Blender Open Movie
07 PVGeM40dABA 3:05 Coffee Run - Blender Open Movie
08 WhWc3b3KhnY 7:45 Spring - Blender Open Movie
09 apiu3pTIwuY 1:01 The Daily Dweebs - 8K UHD Stereoscopic 3D
10 mN0zPOpADL4 3:52 Agent 327: Operation Barbershop
11 SkVqJ1SGeL0 2:31 Caminandes 3: Llamigos
12 lqiN98z6Dak 3:14 Glass Half - Blender animated cartoon
13 Y-rmzh0PI3c 12:11 Cosmos Laundromat - First Cycle. Official Blender Foundation release.
14 Z4C82eyhwgU 2:27 "Caminandes 2: Gran Dillama" - Blender Animated Short
15 R6MlUcmOul8 12:15 Tears of Steel - Blender VFX Open Movie
16 eRsGyueVLvQ 14:48 Sintel - Open Movie by Blender Foundation
17 YE7VzlLtp-4 9:57 Big Buck Bunny
18 TLkA0RELQ1g 10:55 Elephants Dream
```

The length in the list can differ by one second from the value obtained by extracting each video.

## Numbers and ranges

Pass `-I` numbers or ranges, separated by `,`. Numbering starts at 1.

```console
$ yt-dlp --flat-playlist -I 1:3,9,-2: --print '%(playlist_index)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
01 OVERGROWN - Blender Feature Film (Teaser)
02 SINGULARITY - Painterly Space Adventure
03 Project Gold - Blender Stylized Rendering Showcase
09 The Daily Dweebs - 8K UHD Stereoscopic 3D
17 Big Buck Bunny
18 Elephants Dream
```

Write a range in the form `START:END:STEP`; each part can be omitted.

| Form | Videos selected |
|---|---|
| `5` | The 5th |
| `1:3` | The 1st through the 3rd |
| `10:` | The 10th through the last |
| `:5` | The first through the 5th |
| `-2:` | The last 2 |
| `::2` | Every other video (1, 3, 5, ...) |
| `::-1` | All of them, in reverse order from the last |

The end number is included in the range. It resembles a Python slice, but this is a difference. A negative number counts from the end.

If you write a negative number as the step, the videos are processed in reverse order.

```console
$ yt-dlp --flat-playlist -I ::-6 --print '%(playlist_index)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
18 Elephants Dream
12 Glass Half - Blender animated cartoon
06 Sprite Fright - Blender Open Movie
```

## Save with numbers

Even if you select only some videos with `-I`, `playlist_index` stays the original number within the playlist. If you use it in the output template, the numbers do not shift when you download the rest later.

```console
$ yt-dlp -f 18 -I 11,14 -o '%(playlist)s/%(playlist_index)s - %(title)s.%(ext)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
[youtube:tab] Extracting URL: https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz: Downloading webpage
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz: Redownloading playlist API JSON with unavailable videos
[download] Downloading playlist: Blender Open Movies
[youtube:tab] Playlist Blender Open Movies: Downloading 2 items of 18
[download] Downloading item 1 of 2
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
[download] Destination: Blender Open Movies/11 - Caminandes 3： Llamigos.mp4
[download] 100% of    6.41MiB in 00:00:00 at 31.46MiB/s
[download] Downloading item 2 of 2
[youtube] Extracting URL: https://www.youtube.com/watch?v=Z4C82eyhwgU
...
[info] Z4C82eyhwgU: Downloading 1 format(s): 18
[download] Destination: Blender Open Movies/14 - ＂Caminandes 2： Gran Dillama＂ - Blender Animated Short.mp4
[download] 100% of    8.41MiB in 00:00:03 at 2.74MiB/s
[download] Finished downloading playlist: Blender Open Movies
```

`%(playlist_index)s` is padded with zeros so that the digits line up. **The number of digits is decided not by the number of videos in the playlist but by the largest number among those selected at that time.**

```console
$ yt-dlp --flat-playlist -I 1:2 --print '%(playlist_index)s | %(playlist_index)03d | %(playlist_autonumber)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
1 | 001 | 1
2 | 002 | 2
```

If you download with `-I 1:2`, the numbers are `1` and `2`; if you then download the rest with `-I 3:18`, they run from `03` to `18`. One-digit and two-digit numbers end up mixed in the same directory, so sorting by file name does not give playlist order. If you plan to download in several runs, decide the number of digits yourself, as in `%(playlist_index)03d`.

The second column of the example above shows that form. The third, `playlist_autonumber`, is a running number among the selected videos. When you download with `-I 11,14`, `playlist_index` is `11` and `14`, and `playlist_autonumber` is `1` and `2`.

## Playlists in newest-first order

Some lists, such as a channel's "Videos" tab, put the newest video first. In such a list, the numbers shift every time a video is added. `-I :10` means "the latest 10", and it points to different videos each time you run it.

If you use the numbers in names, they collide with the numbers of videos downloaded later. For a newest-first list, you should put the upload date in the name instead of the number (`-o '%(upload_date)s %(title)s.%(ext)s'`).

## Other orders and cutoffs

| Option | Behavior |
|---|---|
| `--playlist-random` | Downloads in random order |
| `--max-downloads NUMBER` | Finishes after downloading the specified number of videos |
| `--skip-playlist-after-errors NUMBER` | Skips the rest of the playlist when the number of errors reaches the specified count |
| `--lazy-playlist` | Processes videos as they are read, before the whole list has been read |

When `--max-downloads` cuts a run off, the exit code is 101. It can be told apart from the error code 1, so a script can use it to decide what happened.

`--lazy-playlist` is useful when you want only the beginning of a list of thousands. However, it proceeds without knowing the total number of videos, so the `n_entries` field, which holds that number, and `--playlist-random` cannot be used.
