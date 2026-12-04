# `--sponsorblock-mark` / `--sponsorblock-remove`: handle sponsor segments

A sponsor read in the middle of a video, a greeting at the start, a request to subscribe at the end: these segments are not listed in a video site's chapters. [SponsorBlock](https://sponsor.ajay.app) is a service where viewers register and share segments such as "from minute X second Y to second Z is a sponsor read". yt-dlp can query this database and turn the segments into chapters or remove them from the video.

Only YouTube videos are supported. The segments are registered by viewers, so videos with few views often have none registered, and the registered times are not necessarily accurate.

## `--sponsorblock-mark`: turn segments into chapters

`--sponsorblock-mark` embeds SponsorBlock segments in the video as chapters. It does not cut the video, so it is a good way to check first what is registered.

```console
$ yt-dlp -f 18 --sponsorblock-mark all 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[SponsorBlock] Fetching SponsorBlock segments
[SponsorBlock] Found 2 segments in the SponsorBlock database
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Sleeping 4.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:01 at 21.78MiB/s
[Metadata] Adding metadata to "Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4"
```

This video had two segments registered. Look at the embedded chapters with ffprobe.

```console
$ ffprobe -v error -show_entries chapter=start_time,end_time:chapter_tags=title -of csv=p=0 *.mp4
0.000000,3.891000,[SponsorBlock]: Intermission/Intro Animation
3.891000,74.000000,Arrival at the forest
74.000000,154.000000,Campsite disruption
154.000000,196.000000,Discovery of the sprites
196.000000,261.000000,Forest defenders appear
261.000000,478.000000,Nature fights back
478.000000,554.000000,Restoring balance
554.000000,621.377000,Credits
621.377000,630.000000,[SponsorBlock]: Endcards/Credits
```

Chapters starting with `[SponsorBlock]:` were added before and after the original seven chapters. The first 4 seconds or so are registered as the intro animation, and the last 9 seconds or so as the end card. The original chapters that overlap SponsorBlock segments have been shortened so that they do not overlap.

You can change the form of the chapter title with `--sponsorblock-chapter-title`. The default is `[SponsorBlock]: %(category_names)l`.

## Categories

Each segment has a category. Pass the option the categories to target, separated by `,`.

| Category | Meaning |
|---|---|
| `sponsor` | A sponsor read |
| `selfpromo` | Promotion of the creator's own products or channel |
| `interaction` | A request to subscribe or to like the video |
| `intro` | An intro animation |
| `outro` | End cards or credits |
| `preview` | A preview of the next episode, or a recap |
| `hook` | A teaser of a later scene at the start |
| `filler` | Chatter unrelated to the main content |
| `music_offtopic` | The non-music parts of a music video |
| `poi_highlight` | A single highlight point of the video |
| `chapter` | A chapter registered by viewers |

`all` stands for everything, and a `-` in front excludes that category. `all,-preview` is everything except previews. `default` is the same as `all` for `--sponsorblock-mark` and the same as `all,-filler` for `--sponsorblock-remove`. `poi_highlight` and `chapter` cannot be removed as segments, so you cannot specify them for `--sponsorblock-remove`.

## `--sponsorblock-remove`: remove segments

`--sponsorblock-remove` cuts the segments of the specified categories out of the video.

```console
$ yt-dlp -f 18 --sponsorblock-remove intro,outro 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[SponsorBlock] Fetching SponsorBlock segments
[SponsorBlock] Found 2 segments in the SponsorBlock database
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Sleeping 5.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 34.30MiB/s
[ModifyChapters] Removing chapters from Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
Deleting original file Sprite Fright - Blender Open Movie [_cMxraX_5RE].uncut.mp4 (pass -k to keep)
$ ffprobe -v error -show_entries format=duration -of csv=p=0 *.mp4
621.458333
```

The original length is 630 seconds, and the registered segments total about 12.5 seconds. Yet the resulting video is 621.5 seconds long, only about 8.5 seconds shorter. **Data can be cut without re-encoding only at keyframe positions, so part of a segment is left.** The first segment, only 3.9 seconds long, was barely cut at all.

To cut exactly at the registered times, add `--force-keyframes-at-cuts`. It re-encodes the video, so it takes time.

If you give the same category to both `--sponsorblock-mark` and `--sponsorblock-remove`, removal takes priority. This lets you cut the sponsor reads and only mark everything else.

```console
$ yt-dlp --sponsorblock-remove sponsor,selfpromo --sponsorblock-mark all URL
```

## When you put them in the configuration file

If you put SponsorBlock options in the configuration file, they apply to every YouTube video. Each video then makes one more request to the SponsorBlock server. To disable them for a particular run, add `--no-sponsorblock`.

You can change where the requests go with `--sponsorblock-api`. The default is `https://sponsor.ajay.app`.
