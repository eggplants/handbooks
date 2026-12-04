# Requirements

yt-dlp itself runs wherever Python does. To download high-quality YouTube video, however, you need two more programs besides yt-dlp: ffmpeg, which merges video and audio, and a runtime for the JavaScript that YouTube serves. yt-dlp runs without these two, but the formats it can download are limited.

## OS and Python

The release page offers executables for the following environments.

| OS | CPU | Requirement |
|---|---|---|
| Windows | x64, x86, ARM64 | Windows 10 or later |
| macOS | Intel, Apple silicon (universal binary) | macOS 10.15 or later |
| Linux | x86_64, aarch64 | glibc 2.17 or later, or musl 1.2 or later |
| Linux | armv7l | glibc 2.31 or later |

These bundle Python, so you do not need to install Python separately.

Python 3.11 or later is required if you install with pip or a similar tool, or if you use the file named `yt-dlp` for Linux and BSD (the Python source bundled into a single file). CPython and PyPy are supported.

## `ffmpeg` and `ffprobe`

Some sites, YouTube among them, serve high-quality video and audio as separate formats. After downloading both, yt-dlp merges them into one file with ffmpeg. Without ffmpeg it cannot merge them, so it can only choose formats that have video and audio together from the start, which are mostly low quality.

You can reproduce the situation where ffmpeg is not found with `--ffmpeg-location`, and the result looks like this. `-s` is an option that skips the download and only shows which formats would be selected.

```console
$ yt-dlp --ffmpeg-location /nonexistent -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
WARNING: ffmpeg-location /nonexistent does not exist! Continuing without ffmpeg
WARNING: ffmpeg not found. The downloaded format may not be the best available. Installing ffmpeg is strongly recommended: https://github.com/yt-dlp/yt-dlp#dependencies
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
```

For this video, which gets the 1080p `399+251` when ffmpeg is present, the 360p format `18` was selected instead.

ffmpeg is also used for post-processing such as extracting audio, embedding subtitles and thumbnails, and cutting out part of a video. ffprobe is a command that comes with ffmpeg and is used to inspect a file's codecs.

What you need is the command named `ffmpeg`, not the Python package of the same name on PyPI. Install it with your operating system's package manager, or use the builds that the yt-dlp project distributes ([yt-dlp/FFmpeg-Builds](https://github.com/yt-dlp/FFmpeg-Builds)).

## JavaScript runtimes and `yt-dlp-ejs`

To get the URL of the video data, YouTube requires the client to solve a computation written in JavaScript. yt-dlp hands this computation to an external JavaScript runtime. Four runtimes are supported.

| Runtime | Required version | How to enable |
|---|---|---|
| Deno | 2.3.0 or later | Nothing to do |
| Node.js | 22.0.0 or later | `--js-runtimes node` |
| QuickJS | 2023-12-9 or later; all versions of QuickJS-NG | `--js-runtimes quickjs` |
| Bun | 1.2.11 to 1.3.14 | `--js-runtimes bun` |

Only Deno is used by default. Even if Node.js or another runtime is installed, it is not used unless you enable it with an option. Support for Bun is deprecated, and versions newer than 1.3.14 cannot be used.

The script that solves the computation is in a separate package called `yt-dlp-ejs`. The official executables include it. If you install with pip, specifying `yt-dlp[default]` installs it too.

[Downloading from YouTube](../youtube/README.md) explains what happens without a runtime and how to use a runtime other than Deno. If you do not use YouTube, you do not need a runtime.

## Other dependencies

The rest are needed only when you use particular features. The official executables already include the ones that are Python packages.

| Name | Used for |
|---|---|
| certifi | Verifying HTTPS certificates with Mozilla's root certificates |
| brotli | Receiving responses compressed with Brotli |
| requests | HTTPS proxies and connection reuse |
| websockets | Videos delivered over WebSocket |
| curl_cffi | Imitating the traffic characteristics of a browser (`--impersonate`) |
| mutagen | Embedding thumbnails (`--embed-thumbnail`) |
| pycryptodomex | Decrypting HLS streams encrypted with AES-128 |
| AtomicParsley | Embedding thumbnails in `mp4` and `m4a` files when mutagen and ffmpeg cannot |
| secretstorage | Decrypting the cookies of Chromium-based browsers on Linux using the GNOME keyring |

The start of the output with `-v` shows which of them are available ([`-v`: investigate when something goes wrong](../network/debug.md)). When a missing dependency becomes necessary, yt-dlp prints a warning on the spot.
