# `-R` / `-N` / `--downloader`: retries and parallel downloads

The connection drops when a download of several GB is 90% done. By default yt-dlp retries up to 10 times and resumes from where it left off without discarding the data it already has. yt-dlp gets past most temporary problems without any action from you. You need options when the line is so unstable that the default number of retries is not enough, or conversely when you want yt-dlp to give up quickly on what is not going to work.

## How a retry looks

When a server returns a temporary error, yt-dlp retries as follows. This example runs against a local server built to return 503 for the first two requests.

```console
$ yt-dlp --retry-sleep 2 -o flaky.mp4 'http://localhost:8000/flaky/clip.mp4'
[generic] Extracting URL: http://localhost:8000/flaky/clip.mp4
[generic] clip: Downloading webpage
[info] clip: Downloading 1 format(s): mp4
[download] Got error: HTTP Error 503: Service Unavailable. Retrying (1/10)...
Sleeping 2.00 seconds ...
[download] Got error: HTTP Error 503: Service Unavailable. Retrying (2/10)...
Sleeping 2.00 seconds ...
[download] Destination: flaky.mp4
[download] 100% of   70.83KiB in 00:00:04 at 17.65KiB/s
```

The `10` in `Retrying (1/10)` is the retry limit. The third request succeeded, and the download finished.

## `-R`: the number of retries

There are four kinds of retries, each with its own limit.

| Option | What it covers | Default |
|---|---|---|
| `-R`, `--retries` | HTTP errors during a download | 10 |
| `--fragment-retries` | Each fragment of a video split into fragments (HLS, DASH) | 10 |
| `--extractor-retries` | Known temporary errors during extraction | 3 |
| `--file-access-retries` | Errors when writing or moving files | 3 |

Besides a count, you can write `infinite` as the value. To finish a download overnight on an unstable line, use `-R infinite --fragment-retries infinite`.

The `Retrying (1/3)` in the example of failing to reach the proxy in [Tuning the connection and troubleshooting](README.md) was a retry of the connection during extraction.

## `--retry-sleep`: the interval between retries

By default, retries happen with no pause. When the server is busy, trying again right away tends to give the same result. `--retry-sleep` sets how long to wait before a retry.

| Form | Wait |
|---|---|
| `5` | 5 seconds every time |
| `linear=1:10:2` | Starts at 1 second and increases by 2 seconds each time, up to 10 seconds |
| `exp=1:60` | Starts at 1 second and doubles each time, up to 60 seconds |

If you put a kind at the start of the value, it applies only to that kind of retry. The kinds are `http` (the default), `fragment`, `file_access`, and `extractor`.

```console
$ yt-dlp --retry-sleep exp=1:60 --retry-sleep fragment:linear=1:10 URL
```

## When a fragment cannot be downloaded

HLS and DASH videos are split into fragments of a few seconds each. If a fragment cannot be downloaded even after retrying, yt-dlp by default skips it and continues. The resulting video is missing those few seconds.

If you do not want to keep a video with gaps, add `--abort-on-unavailable-fragments`. As soon as a fragment cannot be downloaded, the download of that video stops with an error.

## Resume from where it stopped

Data being downloaded is written to a file ending in `.part`, and the next run resumes from where it left off. For videos split into fragments, the record of which fragments have been downloaded is kept in a file ending in `.ytdl`.

| Option | Behavior |
|---|---|
| `-c`, `--continue` | The default. Resumes from where it stopped |
| `--no-continue` | Discards the partial data and downloads from the beginning again |
| `--no-part` | Does not use `.part` and writes directly to the file with the final name |

With `--no-part`, you can open the file being downloaded in another player. In exchange, a file that failed and ended partway is left under the same name as a finished file.

## `-N`: download fragments in parallel

For videos split into fragments, yt-dlp by default downloads the fragments one at a time, in order. With `-N` (`--concurrent-fragments`), you can increase the number of fragments downloaded at the same time.

```console
$ yt-dlp -f 230 -N 4 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 230
[hlsnative] Downloading m3u8 manifest
[hlsnative] Total fragments: 29
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    4.61MiB in 00:00:00 at 9.51MiB/s
[FixupM3u8] Fixing MPEG-TS in MP4 container of "Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4"
```

Format `230` is HLS and is split into 29 fragments. They were downloaded four at a time. The final `[FixupM3u8]` is a post-processing step that turns the file made by joining HLS fragments into an ordinary `mp4`.

`-N` works only on formats split into fragments. A format whose `PROTO` is `https` in the `-F` table is a single file, so adding `-N` changes nothing. For a video with thousands of fragments, such as a recording of a long stream, `-N` makes things much faster. If you set the value too high, the site is more likely to refuse you.

## `--downloader`: use an external downloader

yt-dlp can hand the download itself to an external program. The supported programs are `aria2c`, `axel`, `curl`, `ffmpeg`, `httpie`, and `wget`.

```console
$ yt-dlp --downloader aria2c URL
$ yt-dlp --downloader aria2c --downloader 'dash,m3u8:native' URL
```

As in the second command, if you write a protocol at the start of the value, it applies only to that protocol. This example leaves single-file formats to aria2c, and HLS and DASH to yt-dlp's own downloader (`native`). The protocols are `http`, `ftp`, `m3u8`, `dash`, and `rtmp`.

Pass arguments to an external downloader with `--downloader-args` (`--downloader-args 'aria2c:-x 8'`).

aria2c can split one file across several connections, so it can be faster on servers that limit speed per connection. But yt-dlp's own downloader works with site-specific circumstances in mind (limits on fragment size, URL expiry). Switching to an external downloader loses that. On YouTube, the default is the most stable.
