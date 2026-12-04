# What `yt-dlp` is

yt-dlp is a command-line tool that downloads video and audio from the URL of a video site's page. It is developed at [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) and written in Python. It is licensed under the Unlicense, and its source code is in the public domain.

As its name suggests, it is a project that split off from youtube-dl. It began from youtube-dlc, which had been a fork of youtube-dl, and has added many features, such as format sorting, integration with SponsorBlock, and reading cookies from browsers. The differences from youtube-dl are collected in [For people moving from youtube-dl](../appendix/youtube-dl.md).

## From a URL to a file

There is one central way to use it: pass a URL as an argument.

```console
$ yt-dlp 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f399.mp4
[download] 100% of   22.86MiB in 00:00:00 at 27.57MiB/s
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f251.webm
[download] 100% of    2.36MiB in 00:00:00 at 22.72MiB/s
[Merger] Merging formats into "Caminandes 3： Llamigos [SkVqJ1SGeL0].webm"
...
$ ls
Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
```

A file named after the title and the video ID appears in the current directory. yt-dlp takes care of the tedious part, fetching the video and audio separately and merging them into one file. [Download a video from its URL](../basics/download.md) explains how to read this output.

## Supported sites

yt-dlp has an extractor for each site. `--list-extractors` lists the names of the supported extractors.

```console
$ yt-dlp --list-extractors | wc -l
1751
$ yt-dlp --list-extractors | grep -i -m5 nico
niconico
niconico:channel
niconico:history
niconico:live
niconico:playlist
```

A single site can have several extractors, one for each kind of URL, such as videos, channels, and playlists, so the count is higher than the number of sites. A URL that matches no extractor goes to the general-purpose extractor named `generic`, which looks for videos embedded in the page and for links to video files themselves.

```console
$ yt-dlp 'https://example.com/'
[generic] Extracting URL: https://example.com/
[generic] example: Downloading webpage
WARNING: [generic] Falling back on generic information extractor
[generic] example: Extracting information
ERROR: Unsupported URL: https://example.com/
```

If no video is found, the result is an `Unsupported URL` error. There is no command that tells you in advance whether a URL is supported, so passing it in and seeing what happens is the quickest test. [`-s` / `--skip-download`: check without downloading](../print/simulate.md) shows how to check without downloading anything.

## Site changes and updates

Video sites change how their pages are built without notice. With yt-dlp, it is not unusual for a command that worked yesterday to fail today. Most such failures are fixed by an update to yt-dlp itself, so when something stops working, update yt-dlp first. [Installing `yt-dlp`](install.md) explains how to update.
