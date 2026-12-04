# Format selection

"I want at most 720p." "I want `mp4`." "I want it as small as possible." Every wish about formats is simple, yet yt-dlp offers a row of similar-looking options (`-f`, `-S`, `--merge-output-format`, `--remux-video`), and it is hard to tell which one to use. They are not different ways of writing the same thing. Each one handles a separate stage on the way to the final format.

![Sort the list of formats, choose with a selector, and decide the container for merging](../images/format-flow.svg)

1. Sorting. The formats gathered by extraction are ordered from best quality to worst. `-S` changes the criteria for what counts as "good".
2. Selection. From the sorted formats, yt-dlp picks what to download. `-f` is where you write how to pick, and the default is "the best video plus the best audio". A `[...]` inside `-f` narrows the candidates by condition before the pick.
3. Choosing the container. This decides the container (`mp4`, `webm`, `mkv`) that holds the video and audio when they are merged. `--merge-output-format` and related options belong here.

Use `-S` to change what "best" means, and a `-f` filter to exclude candidates. Most wishes can be written with `-S` alone.

```console
$ yt-dlp -S res:720 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
398+251 1280x720 webm
```

Instead of downloading, the examples in this chapter use `-O` (`--print`) to show only the ID, resolution, and extension of the selected format. `-O` is explained in [Extracting information](../print/README.md). You can use this same form to check that your specification does what you expect.
