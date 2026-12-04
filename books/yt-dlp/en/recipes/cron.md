# Fetch a channel's new videos regularly

You follow several channels. Copying a URL and running yt-dlp every time a new video appears is a chore, so you want something to check automatically at a set time and download only what is new. yt-dlp has no feature for staying resident and watching, so you run the same command repeatedly from the operating system's scheduler (cron or a systemd timer).

Running it repeatedly should not download the same videos again, and it should keep access to the site to a minimum. The parts for that have all appeared in the chapters so far.

## Collect the options in a configuration file

There are many options, so collect them in a dedicated configuration file.

```sh
# Put this in ~/conf/subscriptions.conf

# Record downloaded videos and skip them next time
--download-archive ~/Videos/subscriptions/archive.txt

# Stop looking at the rest of the channel when a recorded video appears
--break-on-existing
--break-per-input
--lazy-playlist

# Go easy on the site
-t sleep

# Destination and name
-P ~/Videos/subscriptions
-o "%(channel)s/%(upload_date)s %(title)s [%(id)s].%(ext)s"

# Up to 720p, with subtitles and tags embedded
-S res:720
--embed-subs --sub-langs "ja,en"
--embed-metadata

# Skip streams that are live or scheduled
--match-filters "!is_live & live_status!=is_upcoming"
```

Write the channel URLs in a separate file, one per line.

```sh
# Put this in ~/conf/subscriptions.txt
https://www.youtube.com/@BlenderOfficial/videos
https://www.youtube.com/@BlenderStudio/videos
```

Ending the URL with `/videos` limits it to the "Videos" tab. With the bare channel URL, shorts and recordings of live streams are included too ([Playlists and channels](../playlist/README.md)).

Wrap the run in a short shell script.

```sh
#!/bin/sh
# Put this in ~/bin/subscriptions.sh

# Stop looking at the rest of the channel when a video older than a month appears
since=$(date -d '1 month ago' +%Y%m%d)

exec yt-dlp --ignore-config \
    --config-locations ~/conf/subscriptions.conf \
    --break-match-filters "upload_date>=$since" \
    -a ~/conf/subscriptions.txt "$@"
```

`--ignore-config` is given so that your usual configuration files do not mix in. The `"$@"` at the end passes the script's arguments to yt-dlp as they are. If you pass `-s`, you can check what happens without downloading.

```console
$ ~/bin/subscriptions.sh -s
[youtube:tab] Extracting URL: https://www.youtube.com/@BlenderOfficial/videos
...
[download] Downloading playlist: Blender - Videos
...
[info] pvUy69I_Xuk: Downloading 1 format(s): 398+251
...
[info] Encountered a video that did not match filter, stopping due to --break-match-filter
...
[download] Downloading playlist: Blender Studio - Videos
...
[info] yTQJ8duzcH0: Downloading 1 format(s): 398+251
...
[info] cQCznrRC9L0: Downloading 1 format(s): 398+251
...
[info] Encountered a video that did not match filter, stopping due to --break-match-filter
```

One video was selected from the first channel and two from the second as videos from the last month. In both channels, the run was cut off where an old video appeared.

## Why the date is made in the shell

The date one month ago is made with the `date` command because `--match-filters` and `--break-match-filters` do not understand relative dates such as `today-1month`. **If you write `upload_date>=today-1month`, there is no error, and every video is judged not to match.** Relative dates can be written only in date-specific options such as `--dateafter`.

`date -d` is the GNU `date` syntax. On macOS, write `date -v-1m +%Y%m%d`.

A configuration file does not go through a shell, so you cannot write `$(...)` in it. Only the date part is passed on the command line from the script.

## Combining the cutoffs

The key to this setup is not reading a channel's list to the end. The "Videos" tab is in newest-first order, so once either of the following kinds of video appears, you do not need to look further.

- A recorded video (`--break-on-existing`). This is a video downloaded in a previous run.
- A video older than a month (`--break-match-filters`). In the first run, this acts as a brake so that it does not go back through past videos.

Without `--break-per-input`, yt-dlp's run itself ends when it cuts off at the first channel. With it, the cutoff applies per channel and yt-dlp moves on to the next URL.

`--lazy-playlist` makes yt-dlp read the list from the start a little at a time. Even for a channel with thousands of videos, it can cut off after looking at the first few.

**If the previous run failed partway, `--break-on-existing` causes videos to be missed.** If a run stops after downloading only the first of three new videos, then in the next run that first video is already recorded, so the run is cut off at once. The other two are not downloaded. If you put reliability first, remove `--break-on-existing`. Recorded videos are skipped without extraction, so removing it slows things down only by the time to read the list.

## Run it regularly

Here is an example that runs every day at 4 a.m. with cron.

```text
PATH=/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin
0 4 * * * /home/alice/bin/subscriptions.sh >> /home/alice/Videos/subscriptions/yt-dlp.log 2>&1
```

A command run from cron works with a shorter PATH than your usual shell. List the directories that contain yt-dlp, ffmpeg, and Deno on the `PATH=` line so that they can be found. If they are not found, you get only 360p, or only warnings are recorded. Check the log for the first few days.

Inside a crontab line, `%` has a special meaning. Output templates and `date` formats written directly in a crontab break, so it is better to wrap them in a script and call that, as in this example.

Because `--break-per-input` is given, the exit code is 0 even when the run ends with a cutoff. Without it, the code is 101.

## Make the record before you start downloading

Instead of cutting off by date, you can also record all the existing videos as "downloaded".

```console
$ yt-dlp -s --flat-playlist --force-write-archive --download-archive ~/Videos/subscriptions/archive.txt -a ~/conf/subscriptions.txt
```

Without downloading anything, the IDs of all the channel's videos are recorded. From then on, only videos newer than this point are downloaded.

## Update `yt-dlp` itself

In a setup that runs regularly, it is easy not to notice when yt-dlp gets out of date and starts failing. If you use an official executable, run `yt-dlp -U` from the same scheduler.

```text
30 3 * * 1 /home/alice/.local/bin/yt-dlp -U >> /home/alice/Videos/subscriptions/yt-dlp.log 2>&1
```
