# Configuration files

Once your way of working settles, you find yourself typing the same options every time: up to 720p, destination `~/Videos`, subtitles in Japanese and English. If you put these in a configuration file, the command line needs only the URL.

yt-dlp's configuration file has no format of its own. It is simply the command-line options written out as they are.

```sh
# Put this in ~/.config/yt-dlp/config

# Download up to 720p
-S res:720

# Destination and file name
-P ~/Videos
-o "%(uploader)s/%(title)s [%(id)s].%(ext)s"

# Embed subtitles if available
--embed-subs
--sub-langs "ja,en"
```

With this configuration, just passing a URL changes the destination and the file name.

```console
$ yt-dlp --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
/home/alice/Videos/Blender/Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
```

## Syntax rules

- You can write any number of options on a line, and a line break is treated like a space.
- Put values that contain spaces in quotes, as in a shell.
- From `#` to the end of the line is a comment. A `#` in the middle of a line also starts a comment if it is outside quotes.
- `~` and environment variables are expanded inside the values of options that take paths (such as `-P`, `-o`, and `--config-locations`).
- The file does not go through a shell, so `*` expansion and command substitution do not work.

The character encoding follows the BOM at the start of the file if there is one; otherwise the file is read in the encoding of the OS locale. To write in a different encoding, make the first line of the file `# coding: shift-jis`, for example. Nothing, not even a space, can come before this line.

## Where files are read from

Each time it starts, yt-dlp looks for four kinds of configuration files.

![Priority runs in the order command line, portable, home, user, system, and for the same option the higher one wins](../images/config-order.svg)

| Kind | Location |
|---|---|
| Portable | `yt-dlp.conf` in the same directory as the executable |
| Home | `yt-dlp.conf` in the destination specified with `-P`; the current directory if there is no `-P` |
| User | `~/.config/yt-dlp/config` and others |
| System | `/etc/yt-dlp.conf`, `/etc/yt-dlp/config`, `/etc/yt-dlp/config.txt` |

Of the four, all that are found are read. When the same option appears in several places, the one higher in this table takes priority, and what you write on the command line is strongest.

There are many candidates for the user configuration file. On Linux and macOS, they are searched for in this order.

1. `~/.config/yt-dlp.conf`
2. `~/.config/yt-dlp/config`
3. `~/.config/yt-dlp/config.txt`
4. `~/yt-dlp.conf`
5. `~/yt-dlp.conf.txt`
6. `~/.yt-dlp/config`
7. `~/.yt-dlp/config.txt`

If `XDG_CONFIG_HOME` is set, that directory is used instead of `~/.config`. On Windows, `%APPDATA%\yt-dlp.conf`, `%APPDATA%\yt-dlp\config`, and `%APPDATA%\yt-dlp\config.txt` come between 3 and 4.

**Only the first user configuration file that is found is read.** If both `~/.config/yt-dlp/config` and `~/yt-dlp.conf` exist, the latter is ignored without any message. When your settings do not take effect, suspect an old file left in another location.

## Check which files were read

With `-v`, the start of the output shows the configuration that was read and the options taken from it.

```console
$ yt-dlp -v --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -2
[debug] Command-line config: ['-v', '--print', 'filename', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
[debug] User config "/home/alice/.config/yt-dlp/config": ['-S', 'res:720', '-P', '~/Videos', '-o', '%(uploader)s/%(title)s [%(id)s].%(ext)s', '--embed-subs', '--sub-langs', 'ja,en']
```

When the configuration does not work as you expect, look at these lines first. They show whether the file was read, and whether the way you quoted things split the options in an unintended way.

## Override on the command line

An option in a configuration file is overridden if you write the same option on the command line.

```console
$ yt-dlp -o '%(id)s.%(ext)s' -S res:480 --print filename --print format_id 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
/home/alice/Videos/SkVqJ1SGeL0.webm
397+251
```

The file name form and the resolution come from the command line, while the destination, `-P ~/Videos`, still comes from the configuration file.

An option that turns something on has a paired option that turns it off. Even if the configuration file says `--embed-subs`, writing `--no-embed-subs` on the command line stops subtitles from being embedded in that run.

To ignore the configuration files altogether, add `--ignore-config`.

```console
$ yt-dlp --ignore-config --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
```

When a script calls yt-dlp, it is a good idea to add `--ignore-config`. This keeps the script's behavior from changing depending on the configuration files of whoever runs it.

## Per-directory settings

The home configuration file is the `yt-dlp.conf` placed in the destination directory. Without `-P`, the one in the current directory is read.

```console
$ cat yt-dlp.conf
# Use only the title as the name in this directory
-o "%(title)s.%(ext)s"
$ yt-dlp -v --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -3
[debug] Command-line config: ['-v', '--print', 'filename', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
[debug] Home config "yt-dlp.conf": ['-o', '%(title)s.%(ext)s']
[debug] User config "/home/alice/.config/yt-dlp/config": ['-S', 'res:720', '-P', '~/Videos', '-o', '%(uploader)s/%(title)s [%(id)s].%(ext)s', '--embed-subs', '--sub-langs', 'ja,en']
$ yt-dlp --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
/home/alice/Videos/Caminandes 3： Llamigos.webm
```

The home configuration takes priority over the user configuration, so this directory's `-o` was used. This lets you keep a setting that extracts audio in a music directory and one that adds subtitles in a lectures directory.

**If the current directory contains a `yt-dlp.conf`, it is read without your specifying anything.** When you run yt-dlp in a directory you received from someone else, or inside an extracted archive, check whether there is a `yt-dlp.conf`. A configuration file can also contain `--exec`, so an unintended command could be run.

## `--config-locations`: specify a configuration file

`--config-locations` reads the files you specify as configuration. You can keep a separate file for each purpose and have yt-dlp read one only when you need it.

```console
$ cat ~/conf/music.conf
-x
--audio-format mp3
$ yt-dlp -v --config-locations ~/conf/music.conf --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -3
[debug] Command-line config: ['-v', '--config-locations', '/home/alice/conf/music.conf', '--print', 'filename', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
[debug] | Config "/home/alice/conf/music.conf": ['-x', '--audio-format', 'mp3']
[debug] User config "/home/alice/.config/yt-dlp/config": ['-S', 'res:720', '-P', '~/Videos', '-o', '%(uploader)s/%(title)s [%(id)s].%(ext)s', '--embed-subs', '--sub-langs', 'ja,en']
```

The user configuration is read in addition to the file you specified. If you want to use only the file you specified, add `--ignore-config` as well. `--ignore-config` stops yt-dlp from reading anything other than what `--config-locations` specified.

If you pass a directory, the `yt-dlp.conf` in it is read. If you pass `-`, yt-dlp reads from standard input. `--config-locations` can also be written inside a configuration file, so you can split shared settings into a separate file and load it from several configurations.

If you write `--ignore-config` inside a configuration file, configuration files of lower priority are no longer read. If you write it in the portable configuration, the home, user, and system configurations are not read.
