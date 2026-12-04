# `-v`: investigate when something goes wrong

An error appeared. The message is a single line, and it is hard to tell what is wrong. Before you start searching the web, have yt-dlp print a detailed log. With `-v` (`--verbose`), yt-dlp prints its own environment and every detail of what it is doing. The cause often shows up in the first ten lines or so.

## Read the first ten lines

```console
$ yt-dlp -v -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -11
[debug] Command-line config: ['-v', '-s', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
[debug] Encodings: locale utf-8, fs utf-8, pref utf-8, out utf-8 (No ANSI), error utf-8 (No ANSI), screen utf-8 (No ANSI)
[debug] yt-dlp version stable@2026.11.23 from yt-dlp/yt-dlp [696c0673e]
[debug] Lazy loading extractors is disabled
[debug] Python 3.15.2 (CPython x86_64 64bit) - Linux-7.3.0-11-generic-x86_64-with-glibc2.44 (OpenSSL 3.5.9 29 Sep 2026, glibc 2.44)
[debug] exe versions: ffmpeg 8.1.2 (setts), ffprobe 8.1.2
[debug] Optional libraries: Cryptodome-3.24.2, brotli-1.2.1, certifi-2026.11.20, curl_cffi-0.17.0, mutagen-1.48.1, requests-2.34.2, sqlite3-3.53.1, urllib3-2.8.0, websockets-17.4, yt_dlp_ejs-0.8.0
[debug] JS runtimes: deno-2.9.8
[debug] Proxy map: {}
[debug] Request Handlers: urllib, requests, websockets, curl_cffi
[debug] Plugin directories: none
```

Each line has something to check.

| Line | What to check |
|---|---|
| `Command-line config` | The arguments after they passed through the shell. Whether the URL was cut off because of missing quotes |
| `User config` and others | If configuration files were read, they are listed here. Whether any unexpected options are in them |
| `yt-dlp version` | The version and channel. Whether it is out of date |
| `exe versions` | Whether ffmpeg and ffprobe were found. If not, it shows `none` |
| `Optional libraries` | How many of the dependencies are installed |
| `JS runtimes` | Whether a JavaScript runtime was found |
| `Proxy map` | The proxies picked up from environment variables. Whether you are going through an unintended proxy |
| `Plugin directories` | Whether any plugins are being loaded |

If the symptom is "only 360p shows up", look first at `exe versions` and `JS runtimes`. If it is "I set it but it has no effect", look first at the configuration lines.

## Common errors

| Message | Cause and fix |
|---|---|
| `Unsupported URL` | No extractor supports it, and the generic extractor did not find a video either. Check that the URL is that of a video page |
| `Requested format is not available` | No format meets the `-f` conditions. Look at the list with `-F`. Add a broad alternative such as `/b` |
| `Video unavailable`, `This video is unavailable` | Deleted, private, regionally restricted, and so on. Check whether you can watch it in a browser |
| `Sign in to confirm ...` | Login or a check that you are not a robot is required. Pass cookies |
| `HTTP Error 403: Forbidden` | The site refused you. Update yt-dlp. If that does not fix it, try `--impersonate` or cookies |
| `HTTP Error 429: Too Many Requests` | You hit a rate limit. Wait, and add waits between requests |
| `ffmpeg not found`, `ffprobe and ffmpeg not found` | ffmpeg is not on the PATH. Install it, or give its location with `--ffmpeg-location` |
| `File name too long` | The title is long. Trim it in the output template, as in `%(title).100B` |

For any error, the first thing to try is updating yt-dlp. If a change to the site is the cause, it is often fixed already.

## Look inside the traffic

When `-v` is not enough, you can look in even more detail.

| Option | What it shows |
|---|---|
| `--print-traffic` | The HTTP headers sent and received |
| `--write-pages` | Saves the pages it downloaded as files in the current directory |
| `--dump-pages` | Prints the pages it downloaded to the screen in base64 |

**This output contains cookies and URLs that include the IP address you connected from, as they are.** Check the contents before you show them to anyone. In the output of `-v` alone, the username and password are hidden, but URLs appear as they are.

## Clear the cache

yt-dlp stores things such as the analysis results of YouTube's player in `~/.cache/yt-dlp`. If an old failure continues after an update, try clearing the cache.

```console
$ yt-dlp --rm-cache-dir
```

You can change the location with `--cache-dir`, and turn the cache off with `--no-cache-dir`.

## Before you report a bug

Bugs in yt-dlp are accepted on [GitHub Issues](https://github.com/yt-dlp/yt-dlp/issues). The report template asks you to do the following first.

1. Reproduce the problem on the latest `nightly` or `master` ([Installing `yt-dlp`](../intro/install.md)).
2. Search for an existing report of the same problem. A bug caused by a site change has often been reported by someone within a few hours.
3. Paste the whole output of a run with `-vU`. `-U` is there so that the result of the check on whether you have the latest version is recorded in the log.

Before you paste the output, remove personal information contained in URLs (such as the ID of an unlisted video) and, if you used `--print-traffic`, cookies.
