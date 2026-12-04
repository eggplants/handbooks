# `-r` / `--sleep-interval`: limit speed and intervals

If you specify nothing, yt-dlp keeps downloading without a pause, as fast as the line allows. That is fine for one video. Download a playlist of hundreds at the same pace, and you squeeze your family's connection, and the site sees automated bulk downloading and refuses you. There are two things to limit: the speed at which data is downloaded, and the interval between requests.

## `-r`: limit the download speed

`-r` (`--limit-rate`) sets an upper limit on the download speed. The value is in bytes per second, and you can add units such as `K` and `M`.

```console
$ yt-dlp -f 18 -r 2M 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    6.41MiB in 00:00:03 at 1.90MiB/s
```

A 6.41 MiB download that would take less than a second without the limit took 3 seconds. The unit is bytes, so `2M` corresponds to 16 Mbps.

`-r` limits how much of your line is used; it does not change the number of requests to the site. To avoid being refused by a site, use the interval options below.

## `--sleep-interval`: wait before downloading

`--sleep-interval` waits for the specified number of seconds before starting to download a video. If you add `--max-sleep-interval`, the wait is a random number of seconds between the two values.

```console
$ yt-dlp -f 18 --sleep-interval 3 --max-sleep-interval 6 -I 11,14 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[download] Downloading item 1 of 2
...
[download] Sleeping 5.43 seconds ...
...
[download] 100% of    6.41MiB in 00:00:00 at 29.17MiB/s
[download] Downloading item 2 of 2
...
[download] Sleeping 3.57 seconds ...
...
[download] 100% of    8.41MiB in 00:00:01 at 5.16MiB/s
```

The waits are different lengths, 5.43 seconds and 3.57 seconds, for each video. A varying interval looks less mechanical than a fixed one.

There are three places to wait, each set by a different option.

| Option | Where it waits |
|---|---|
| `--sleep-requests SECONDS` | Before each request during extraction |
| `--sleep-interval SECONDS` | Before a video download |
| `--sleep-subtitles SECONDS` | Before a subtitle download |

Extracting one video involves several requests, such as fetching the page and calling APIs. `--sleep-requests` waits before each one, so even a small value adds up to a long wait overall. It also applies when yt-dlp reads many pages of a playlist's list.

## `-t sleep`: specify them all at once

`-t sleep` is a preset that specifies all three at once.

```text
--sleep-subtitles 5 --sleep-requests 0.75 --sleep-interval 10 --max-sleep-interval 20
```

It waits 10 to 20 seconds per video, so a playlist of 100 videos takes about 25 minutes longer from the waits alone. The yt-dlp wiki recommends an interval of about 5 to 10 seconds when you run into a rate limit on YouTube. When you download a large playlist or channel, it is safest to add `-t sleep` from the start.

```console
$ yt-dlp -t sleep --download-archive archive.txt URL
```

## Waits that the site requires

Even without `--sleep-interval`, a line like the following can appear.

```text
[download] Sleeping 4.00 seconds as required by the site...
```

This wait does not come from yt-dlp's settings. YouTube specifies the time at which the format's URL becomes usable, and yt-dlp waits until then. You cannot skip this wait.

## When it is too slow

A site sometimes deliberately slows you down. If you pass `--throttled-rate` a minimum speed, then when the speed falls below it, yt-dlp concludes that it is being throttled and fetches the video's information again.

```console
$ yt-dlp --throttled-rate 100K URL
```

`--http-chunk-size` requests the file in pieces of the specified size. It can help with servers that slow down one long connection. On YouTube, requests larger than 10 MB get throttled, so yt-dlp splits them into pieces by default.
