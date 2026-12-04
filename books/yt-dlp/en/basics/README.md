# Basic usage

Three operations cover most of what you do with yt-dlp: pass a URL to save a video, look at the list of formats and pick the quality you want, and extract only the audio.

All three share this form.

```text
yt-dlp [OPTIONS] URL [URL...]
```

Options can go before or after the URL. You can list several URLs, and they are processed in the order you list them.

Pass URLs inside shell quotes. Video site URLs often contain `?` and `&`, and without quotes the shell treats `&` as a command separator, so the URL is cut off partway.

```console
$ yt-dlp 'https://www.youtube.com/watch?v=SkVqJ1SGeL0&t=30'
```

For YouTube videos, you can pass just the video ID instead of the URL. When the ID starts with `-`, put `--` before it to tell it apart from an option (`yt-dlp -- -wNyEUrxzFU`).
