# Playlists and channels

If you pass the URL of a playlist, yt-dlp downloads every video in it. That is fine when the playlist has 18 videos. Do the same with a playlist of 500 videos, or a channel with ten years of uploads, and you run out of time and disk space. What you want is usually a part of it, such as "the first few", "this month's", or "what has been added since last time".

A video in a playlist passes several checkpoints before it is downloaded. The checkpoint at which a video is dropped greatly changes how many times yt-dlp accesses the site.

![Videos in a playlist are narrowed by number, by archive, and by condition, in that order, and the ones that remain are downloaded](../images/playlist-filter.svg)

1. Getting the list. yt-dlp gets a list of video IDs and titles from the playlist page. It does not read the pages of individual videos yet.
2. Narrowing by number (`-I`). This narrows by which positions in the list to take.
3. Checking against the archive (`--download-archive`). This removes the IDs that were recorded as already downloaded.
4. Extraction for each video. yt-dlp reads the page of each remaining video one by one and gets information such as the upload date and the list of formats.
5. Narrowing by condition (`--match-filters`, `--dateafter`). This narrows using the extracted information.
6. Download.

Steps 2 and 3 can be decided from the list alone, so yt-dlp never accesses the videos they drop. Step 5 comes after extraction when the condition uses information that is not in the list, such as the upload date, and then yt-dlp accesses even the videos that will be dropped, one by one. For large playlists, narrow with steps 2 and 3 as much as you can.

## Pass a playlist

First, look at the output when you pass a playlist without narrowing anything. `--flat-playlist` is an option that skips step 4 and everything after it, so it shows what happens up to getting the list.

```console
$ yt-dlp --flat-playlist 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
[youtube:tab] Extracting URL: https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz: Downloading webpage
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz: Redownloading playlist API JSON with unavailable videos
[download] Downloading playlist: Blender Open Movies
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz page 1: Downloading API JSON
[youtube:tab] Playlist Blender Open Movies: Downloading 18 items of 18
[download] Downloading item 1 of 18
[download] Downloading item 2 of 18
...
[download] Downloading item 18 of 18
[download] Finished downloading playlist: Blender Open Movies
```

`[youtube:tab]` is the extractor that reads YouTube playlists and channels. Without `--flat-playlist`, the output of extraction and download for each video follows each `Downloading item` line.

If an error occurs on a video partway through a playlist, yt-dlp does not stop but moves on to the next video. Even if some videos have become private, you can still download the rest. To stop on an error, add `--abort-on-error`.

## URLs that point to both a video and a playlist

When you open a video in a playlist on YouTube, the URL has both `v=` and `list=`. **If you pass this URL, yt-dlp downloads the whole playlist.**

```console
$ yt-dlp --flat-playlist -I 1:2 --print '%(playlist_index)s %(title)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0&list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
1 OVERGROWN - Blender Feature Film (Teaser)
2 SINGULARITY - Painterly Space Adventure
```

Processing starts from the beginning of the playlist, not from the video that `v=` points to. If you want only one video, add `--no-playlist`.

```console
$ yt-dlp -s --no-playlist 'https://www.youtube.com/watch?v=SkVqJ1SGeL0&list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
[youtube:tab] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0&list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz
[youtube:tab] Downloading just the video SkVqJ1SGeL0 because of --no-playlist
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
```

If you often copy URLs from the browser's address bar, putting `--no-playlist` in the configuration file keeps you from starting to download a whole playlist by accident. When you do want the playlist, cancel it with `--yes-playlist` or pass a URL of the form `playlist?list=`.

## Pass a channel

A channel URL is handled like a playlist. A YouTube channel, however, has the tabs "Videos", "Live", and "Shorts", and if you pass the channel URL, all the tabs are included.

```console
$ yt-dlp --flat-playlist -I 1:3 --print '%(playlist)s | %(title)s' 'https://www.youtube.com/@BlenderOfficial'
Blender - Videos | What's New in Blender 5.3! Official Overview
Blender - Videos | Making of: The Blender Open Movies Exhibition
Blender - Videos | Blender Education Community Meeting — BCON26
Blender - Live | PAINT features + Bye 2026! | Blender Today LIVE #294
Blender - Live | Grease Pencil + Performance | Blender Today LIVE #293
Blender - Live | TOUCH your Blender 👀 Blender Today LIVE #292
Blender - Shorts | Participate in Blender Fundraiser for 2027
Blender - Shorts | Default Cube: the Interview
Blender - Shorts | Blender on Android - #BCON26 Demo
```

You meant to narrow to three videos with `-I 1:3`, but nine came out. Each tab is treated as a separate playlist, and `-I` works on each tab. If you want only one tab, pass the tab's URL by adding `/videos`, `/streams`, or `/shorts` to the end of the URL.

```console
$ yt-dlp --flat-playlist -I 1:3 --print '%(playlist)s | %(title)s' 'https://www.youtube.com/@BlenderOfficial/videos'
Blender - Videos | What's New in Blender 5.3! Official Overview
Blender - Videos | Making of: The Blender Open Movies Exhibition
Blender - Videos | Blender Education Community Meeting — BCON26
```

## Pass search results

If you write `ytsearch3:QUERY` instead of a URL, the top three YouTube search results are treated as a playlist.

```console
$ yt-dlp --flat-playlist --print '%(id)s %(title)s' 'ytsearch3:blender open movie'
WhWc3b3KhnY Spring - Blender Open Movie
UXqq0ZvbOnk CHARGE - Blender Open Movie
_cMxraX_5RE Sprite Fright - Blender Open Movie
```

Search results change from day to day. You can find the extractors that have such search prefixes in the output of `--extractor-descriptions`.
