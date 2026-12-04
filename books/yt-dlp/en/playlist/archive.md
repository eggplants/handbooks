# `--download-archive`: download only new videos

If you keep up with a channel or a playlist, you end up passing the same URL again and again. yt-dlp skips the download when a file with the same name exists, but that requires extracting each video. With a 500-video playlist, 500 extractions run even if there is only one new video. If you have moved the file elsewhere or renamed it, it is not skipped and is downloaded again.

`--download-archive` records the IDs of the videos you have downloaded in a file. From then on, the videos in the record are skipped before extraction.

## Record and skip next time

Pass `--download-archive` a file name. If the file does not exist, it is created.

```console
$ yt-dlp -f 18 -I 9 --download-archive archive.txt 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[youtube:tab] Playlist Blender Open Movies: Downloading 1 items of 18
[download] Downloading item 1 of 1
[youtube] Extracting URL: https://www.youtube.com/watch?v=apiu3pTIwuY
...
[info] apiu3pTIwuY: Downloading 1 format(s): 18
[download] Destination: The Daily Dweebs - 8K UHD Stereoscopic 3D [apiu3pTIwuY].mp4
[download] 100% of    2.06MiB in 00:00:01 at 1.45MiB/s
[download] Finished downloading playlist: Blender Open Movies
$ cat archive.txt
youtube apiu3pTIwuY
```

The record has one video per line, with the extractor name and the video ID. File names and destinations are not recorded.

Widen the targets to the 9th and 11th videos and run again with the same record file.

```console
$ yt-dlp -f 18 -I 9:11:2 --download-archive archive.txt 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[youtube:tab] Playlist Blender Open Movies: Downloading 2 items of 18
[download] apiu3pTIwuY: The Daily Dweebs - 8K UHD Stereoscopic 3D has already been recorded in the archive
[download] Downloading item 2 of 2
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
...
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    6.41MiB in 00:00:00 at 30.33MiB/s
[download] Finished downloading playlist: Blender Open Movies
$ cat archive.txt
youtube apiu3pTIwuY
youtube SkVqJ1SGeL0
```

The 9th video was skipped with the single line `has already been recorded in the archive`. There is no `[youtube] Extracting URL` line, so the page of this video was not accessed.

Only videos whose download and post-processing finished without errors are recorded. A video that failed partway is not recorded, so it is tried again in the next run.

## The record and your files are separate things

**A video in the record is skipped even if you do not have its file.** Even if you delete the file, the video is never downloaded again as long as its line remains in the record. To download it again, delete that line from the record file.

This property can also be an advantage. Whether you move downloaded files to another disk or delete them after watching, the same video is not downloaded again as long as the record remains.

The record does not distinguish formats either. A video that was downloaded at 360p and recorded is skipped even if you specify 1080p later.

## `--break-on-existing`: stop at the first recorded video

In a newest-first list, once a recorded video appears, everything after it should already have been downloaded. `--break-on-existing` stops the whole run there.

```console
$ yt-dlp -f 18 -I 9:11 --download-archive archive.txt --break-on-existing 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[download] apiu3pTIwuY: The Daily Dweebs - 8K UHD Stereoscopic 3D has already been recorded in the archive
[info] Encountered a video that is already in the archive, stopping due to --break-on-existing
Aborting remaining downloads
```

Because the 9th video was already recorded, the run ended without examining the 10th and 11th. The 10th is a video that has not been downloaded yet, but it was not examined either. **If a list has a video you have not downloaded yet after a recorded one, `--break-on-existing` misses it.** You can use it only when the list is in newest-first order and the previous run finished completely.

When you check a channel with thousands of videos every day, getting the list itself takes time. If you add `--lazy-playlist`, yt-dlp reads the list from the start a little at a time and does not have to read the rest once it cuts off.

## Record in simulation mode too

In runs that do not download, such as with `-s` or `--print`, nothing is written to the record. With `--force-write-archive`, yt-dlp records videos even though it does not download them. Use it when you want to record videos you already have as "downloaded" without downloading them again.

```console
$ yt-dlp -s --flat-playlist --force-write-archive --download-archive archive.txt URL
```

If you run this once when you start following a channel, all the past videos become recorded, and from then on only new videos are downloaded.
