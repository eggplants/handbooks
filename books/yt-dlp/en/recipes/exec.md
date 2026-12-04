# `--exec`: run a command after the download

You want a notification when a download finishes. You want to move the file to a NAS. You want to ask a media server to update its library. You could write a script that calls yt-dlp and do the follow-up afterward, but with a playlist you often want to act as each video finishes. `--exec` runs the command you specify at a set stage of yt-dlp's processing.

## Receive the file path

If you pass a command to `--exec`, that command runs after the file is placed in its final location. The file's path is appended to the end of the command.

```console
$ yt-dlp -q -f 18 --exec 'du -h' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
6.5M	/home/alice/Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

The command ran with the path after `du -h`. The path is passed in quotes so that it stays one argument even if it contains spaces or symbols.

To put the path in the middle of the command, write `{}`.

```console
$ mkdir done
$ yt-dlp -q -f 18 --exec 'mv {} done/' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
$ ls done
Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

The command runs through a shell, so you can write `&&` and pipes too.

## Pass fields

Inside the command, you can use fields with the same `%(...)` syntax as output templates. If you use even one field, the path is no longer appended automatically. If you need the path, write `%(filepath)q` yourself.

```console
$ yt-dlp -q -f 18 -I 9 --exec 'echo video: %(title)q' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
video: The Daily Dweebs - 8K UHD Stereoscopic 3D
```

**Only four types can be used inside `--exec`: `q`, `d`, `i`, and `f`.** Using the ordinary `s` is an error.

```console
$ yt-dlp -q -f 18 --exec 'echo %(title)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
ERROR: Unsafe conversion(s) in exec command: 'echo %(title)s'
Conversions such as %()s are too dangerous to be used in --exec command templates; use %()q instead. See  https://github.com/yt-dlp/yt-dlp/security/advisories/GHSA-69qj-pvh9-c5wg  for details
```

A title is a string that the person who uploaded the video can choose freely. If you embed it in the command as is with `s`, a title planted with something like `; rm -rf ~` would be run as a command. `q` quotes the value in a form that is safe for the shell. `d`, `i`, and `f` are numbers, so they carry no such danger. This restriction was added as a countermeasure to a vulnerability found in an earlier version.

Even for a field that should contain no symbols, such as `%(id)s`, `s` cannot be used. Pass every string with `q`.

This error appears at startup. Neither extraction nor download takes place, and the exit code is 1.

## Choose when to run

If you put `WHEN:` at the start of the command, you can change the stage at which it runs. The stage names are the same as for `--print` ([Extracting information](../print/README.md)). You can write `--exec` more than once.

```console
$ yt-dlp -q -f 18 --exec 'before_dl:echo start %(id)q' --exec 'echo end %(filepath)q' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
start SkVqJ1SGeL0
end /home/alice/Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

Three stages are commonly used.

| Stage | Use |
|---|---|
| `before_dl` | Before the download. A start notification |
| `after_move` | The default. After the file is placed. Moving or converting files, notifications |
| `playlist` | At the end of a playlist. A notification that everything is done, a library update |

At the `playlist` stage, the fields are information about the playlist itself.

```console
$ yt-dlp -q -f 18 -I 9 --exec 'echo video: %(title)q' --exec 'playlist:echo playlist: %(title)q %(playlist_count)d' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
video: The Daily Dweebs - 8K UHD Stereoscopic 3D
playlist: Blender Open Movies 18
```

## Uses

Show a desktop notification each time a video in a playlist finishes.

```console
$ yt-dlp --exec 'notify-send "yt-dlp" %(title)q' URL
```

Send the downloaded file to another machine and then delete it.

```console
$ yt-dlp --exec 'rsync -a --remove-source-files {} nas.example.com:videos/' URL
```

After splitting with `--split-chapters`, delete the whole file from before the split.

```console
$ yt-dlp --split-chapters --exec 'rm {}' URL
```

The default stage of `--exec` is after the chapter files have been made. What goes into `{}` is the path of the whole file from before the split.

## When you put it in the configuration file

If you put `--exec` in the configuration file, the command runs on every download. To stop it for one run, add `--no-exec`. `--no-exec` cancels every `--exec` written before it.

Configuration files are also read from the current directory ([Configuration files](../config/README.md)). `--exec` can run any command, so do not run yt-dlp in a directory that contains a `yt-dlp.conf` of unknown origin.
