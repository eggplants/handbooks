# Downloading from YouTube

Most people use yt-dlp on YouTube, and most of the questions about things not working are about YouTube too. Year after year, YouTube has added mechanisms that make it harder to download from anything other than its official apps and browsers. yt-dlp has responded each time, but it can no longer do the job on its own and needs the help of external programs.

If you use only other sites, you can skip this chapter.

## The JavaScript computation and EJS

YouTube does not hand over the URL of the video data as is. It requires the client to solve a computation contained in the player's JavaScript and complete the URL. This computation is rewritten often.

yt-dlp does not solve this computation itself. It runs YouTube's player JavaScript in an external JavaScript runtime and gets the answer. This mechanism is called EJS (External JavaScript). It has three components.

![yt-dlp has a JavaScript runtime solve YouTube's player computation, using the yt-dlp-ejs script](../images/ejs.svg)

- yt-dlp itself. It downloads the player JavaScript from YouTube.
- `yt-dlp-ejs`. This is the package that contains the script for solving the computation.
- The JavaScript runtime. It runs the script. Deno is used by default.

When all three are in place, the extraction log shows the following line.

```text
[youtube] [jsc:deno] Solving JS challenges using deno
```

## When there is no runtime

If no runtime is found, yt-dlp prints a warning and continues with what does not need the computation.

```console
$ yt-dlp --no-js-runtimes -F 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
WARNING: [youtube] No supported JavaScript runtime could be found. Only deno is enabled by default; to use another runtime add  --js-runtimes RUNTIME[:PATH]  to your command/config. YouTube extraction without a JS runtime has been deprecated, and some formats may be missing. See  https://github.com/yt-dlp/yt-dlp/wiki/EJS  for details on installing one
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
[youtube] SkVqJ1SGeL0: Downloading m3u8 information
[info] Available formats for SkVqJ1SGeL0:
...
```

`--no-js-runtimes` is an option that stops yt-dlp from using any runtime; it is given here to reproduce the situation where there is no runtime.

As the warning says, downloading without a runtime is deprecated, and some formats go missing. For the example video in this book, `18`, the format with video and audio together, disappeared from the list. For some videos, more formats are missing, or nothing can be downloaded at all. This warning appears even if Node.js is installed, because only Deno is enabled by default.

## `--js-runtimes`: use a runtime other than Deno

To use a runtime other than Deno, enable it with `--js-runtimes`.

```console
$ yt-dlp --no-js-runtimes --js-runtimes node -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
[youtube] SkVqJ1SGeL0: Downloading tv samsung player API JSON
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
[youtube] SkVqJ1SGeL0: Downloading player 21c1f4b5-tv
[youtube] [jsc:node] Solving JS challenges using node
[youtube] SkVqJ1SGeL0: Downloading m3u8 information
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
```

As `[jsc:node]` shows, Node.js was used.

When several runtimes are enabled and all are installed, the first one found is used, in the order Deno, Node.js, QuickJS, Bun. If you only add `--js-runtimes node`, Deno keeps being used when it is installed. The example above wrote `--no-js-runtimes` first to remove the default Deno before enabling only Node.js.

When the runtime is not on the PATH, write a `:` and the location after the name, as in `--js-runtimes deno:/opt/deno/bin/deno`. It can be the path of the executable or the directory that contains it.

To avoid writing it every time, put it in the configuration file.

```sh
# Put this in ~/.config/yt-dlp/config
--js-runtimes node
```

The permissions given to the script differ by runtime. Deno runs it with no access to the file system or the network. Node.js restricts only some permissions, and Bun has no restrictions. You are running JavaScript downloaded from YouTube, so Deno, which restricts the most, is the recommended one.

## When `yt-dlp-ejs` is missing

`yt-dlp-ejs` is bundled with the official executables. With pip, it is installed along with `yt-dlp[default]`. With yt-dlp installed through an operating system package manager, it may or may not be included, depending on the package.

When it is missing or out of date, you can let yt-dlp download it at run time with `--remote-components`.

| Value | Source | Runtimes it works with |
|---|---|---|
| `ejs:github` | The yt-dlp-ejs releases on GitHub | All |
| `ejs:npm` | npm | Deno and Bun |

```sh
# Put this in ~/.config/yt-dlp/config
--remote-components ejs:github
```

By default, downloading scripts from outside is not allowed.

The version of `yt-dlp-ejs` is paired with yt-dlp itself. If you leave only `yt-dlp-ejs` outdated with pip, yt-dlp ignores it. When you update yt-dlp, update it in the form `yt-dlp[default]` so that both are upgraded together.

## Check that everything is in place

With `-v` you can see what is available.

```console
$ yt-dlp -v -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | grep -E 'JS runtimes|Optional libraries|jsc\]'
[debug] Optional libraries: Cryptodome-3.24.2, brotli-1.2.1, certifi-2026.11.20, curl_cffi-0.17.0, mutagen-1.48.1, requests-2.34.2, sqlite3-3.53.1, urllib3-2.8.0, websockets-17.4, yt_dlp_ejs-0.8.0
[debug] JS runtimes: deno-2.9.8
[debug] [youtube] [jsc] JS Challenge Providers: bun (unavailable), deno, node (unavailable), quickjs (unavailable)
```

If `yt_dlp_ejs` is in `Optional libraries` and a runtime name and version are in `JS runtimes`, everything is in place. The `(unavailable)` on the third line means that the runtime is not enabled or cannot be found.

## Rate limits

YouTube starts to refuse, temporarily, a client that requests many videos in a short time. The following error is the signal.

```text
This content isn't available, try again later
```

According to the yt-dlp wiki, the limit when you are not logged in is about 300 videos per hour. When you download playlists or channels in bulk, add waits with `-t sleep` ([`-r` / `--sleep-interval`: limit speed and intervals](../network/rate.md)). Once you hit the limit, all you can do is wait.

## What to try, in order, when it does not work

When things start failing on YouTube, check the following in order.

1. Update yt-dlp. If `stable` does not fix it, try `nightly` ([Installing `yt-dlp`](../intro/install.md)).
2. Check with `-v` that the runtime and `yt-dlp-ejs` are in place.
3. Read the text of the warnings. They often say what is missing or which options to try.
4. Consider whether you hit a rate limit. If you have just downloaded a lot in a row, wait.
5. If the video requires login, pass cookies ([Videos that require login](../auth/README.md)).

If that still does not fix it, try specifying the client, described in the next section.
