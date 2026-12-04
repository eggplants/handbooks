# `--restrict-filenames` / `--trim-filenames`: restrict file names

A video title can contain any character: quotation marks, colons, emoji, descriptions that run to hundreds of characters. If you use a title as a file name as is, the file may not copy to another OS, or may be hard to handle in a shell script. yt-dlp makes a minimal set of replacements by default, and you can make them stricter with options.

## Default replacements

By default, characters that cannot be used in Windows file names are replaced with similar-looking full-width characters.

```console
$ yt-dlp --print title 'https://www.youtube.com/watch?v=Z4C82eyhwgU'
"Caminandes 2: Gran Dillama" - Blender Animated Short
$ yt-dlp --print filename 'https://www.youtube.com/watch?v=Z4C82eyhwgU'
＂Caminandes 2： Gran Dillama＂ - Blender Animated Short [Z4C82eyhwgU].webm
```

`"` has become `＂`, and `:` has become `：`. Nine characters are replaced: `"`, `*`, `:`, `<`, `>`, `?`, `|`, `/`, and `\`. The same replacement happens on Linux and macOS, so the resulting files can be copied to Windows as they are.

**The title in a file name is not the same string as the original title.** Processing such as extracting the title from the file name and using it for a search does not work well. If you need the original title, get it with `--print title` or from the info.json file.

## `--restrict-filenames`: use ASCII only

With `--restrict-filenames`, the characters used in file names are limited to ASCII letters and digits and some symbols. Spaces become `_`, and `&` and quotation marks are removed.

```console
$ yt-dlp --print filename --restrict-filenames 'https://www.youtube.com/watch?v=Z4C82eyhwgU'
Caminandes_2_-_Gran_Dillama_-_Blender_Animated_Short-[Z4C82eyhwgU].webm
```

There are no spaces left, so the name survives being passed to a shell without quotes. However, every non-ASCII character becomes `_` or is removed. A Japanese title ends up as a name with almost nothing left. If you work with Japanese videos, you should stop using the title in the name and use the ID instead, as in `-o '%(id)s.%(ext)s'`.

## `--windows-filenames`: follow the Windows rules

`--windows-filenames` avoids more paths that Windows cannot use. It replaces spaces and periods at the end of directory names and file names, and any unusable characters that remain, with `#`. When you run yt-dlp on Windows, these rules apply even if you do not specify the option. If you plan to take files downloaded on Linux or macOS to Windows, add it.

## `--trim-filenames`: limit the length

Each file system has an upper limit on the length of a file name. In most it is 255 bytes, which is about 85 characters of Japanese. Going over the limit causes a `File name too long` error.

If you pass a number to `--trim-filenames`, the name without the extension is cut down to that many characters.

```console
$ yt-dlp --print filename --trim-filenames 10 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes.webm
```

**The cutting is done from the end of the name, so an ID at the end is lost too.** The default template puts the ID last, so the longer the title, the more likely the ID is lost. A file name without an ID can collide with another video's.

To keep the ID, trim only the title inside the template instead of using `--trim-filenames`.

```console
$ yt-dlp -o '%(title).100B [%(id)s].%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

`.100B` keeps the title within 100 bytes. `B` does not cut in the middle of a character, so even a Japanese title does not end up with a broken character.

## Whether to overwrite existing files

If a file with the same name exists, yt-dlp skips the download. Three options change this behavior.

| Option | Behavior |
|---|---|
| `--no-force-overwrites` | The default. Does not overwrite videos but overwrites accompanying files such as subtitles |
| `-w`, `--no-overwrites` | Overwrites no file |
| `--force-overwrites` | Overwrites everything, which means downloading again |
