# `-o`: name files with an output template

An output template is made of ordinary characters and fields of the form `%(NAME)s`. Each field is replaced with information about the video obtained by extraction.

```console
$ yt-dlp --print filename -o '%(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes 3： Llamigos.webm
```

`%` has no special meaning in most shells, but `(` and `)` do, so put the template in quotes. In a Windows batch file, write `%` as `%%`.

## Frequently used fields

| Field | Meaning | Example |
|---|---|---|
| `id` | The video ID | `SkVqJ1SGeL0` |
| `title` | The title | `Caminandes 3: Llamigos` |
| `ext` | The extension | `webm` |
| `uploader` | The uploader's name | `Blender` |
| `channel` | The channel's name | `Blender` |
| `upload_date` | The upload date (UTC, `YYYYMMDD`) | `20160130` |
| `duration` | The length in seconds | `150` |
| `duration_string` | The length as a formatted string | `2:30` |
| `height`, `width`, `fps` | The height, width, and frame rate of the selected format | `1080`, `1920`, `24` |
| `playlist` | The playlist's name | `Blender Open Movies` |
| `playlist_index` | The number within the playlist | `11` |
| `extractor` | The extractor's name | `youtube` |

[Output template fields](../appendix/fields.md) lists all the fields. Which fields are available depends on the site and the video. You can check the fields available for a given video in the output of `-j` ([`-j` / `-J` / `--write-info-json`: receive JSON](../print/json.md)).

**Always put `.%(ext)s` at the end of the template.** If you write the extension in directly, as in `-o video.mp4`, only the name says `mp4` even when the actual format is `webm`, and post-processing can fail.

## Fields with no value

A field that the video does not have is replaced with `NA`.

```console
$ yt-dlp --print filename -o '%(artist)s - %(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
NA - Caminandes 3： Llamigos.webm
```

If you write `|` and a string after the field name, that string is used when the field has no value.

```console
$ yt-dlp --print filename -o '%(artist|Unknown)s - %(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Unknown - Caminandes 3： Llamigos.webm
```

To change the string used instead of `NA` everywhere, use `--output-na-placeholder`.

## Field formatting

The `s` in `%(NAME)s` is a type in Python's `%` formatting. For numeric fields you can use `d` and a width. `%(playlist_index)03d` pads with zeros to three digits, and `%(title).10s` uses only the first 10 characters.

Inside the parentheses, you can follow the name with the following.

| Form | Meaning | Example |
|---|---|---|
| `NAME.KEY` | Extracts a value from a list or dictionary | `%(tags.0)s` |
| `NAME.START:END` | Extracts part of a string or list | `%(id.0:4)s` |
| `NAME+NUMBER`, `NAME-NUMBER` | Adds to or subtracts from a number | `%(playlist_index+100)d` |
| `NAME>FORMAT` | Formats a date or time with a `strftime` format | `%(upload_date>%Y-%m-%d)s` |
| `NAME1,NAME2` | Uses the first field that has a value | `%(release_date,upload_date)s` |
| `NAME&STRING` | Replaces the value with that string when the field has a value | <code>%(playlist_index&amp;{} - &#124;)s</code> |
| <code>NAME&#124;STRING</code> | Uses that string when the field has no value | <code>%(uploader&#124;Unknown)s</code> |

Here are some examples that combine several of these.

```console
$ yt-dlp --print filename -o '%(title).10s (%(duration>%M-%S)s).%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes (02-30).webm
$ yt-dlp --print filename -o '%(height)dp%(fps)d %(id.0:4)s %(tags.0)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
1080p24 SkVq blender.webm
$ yt-dlp --print filename -o '%(release_year,upload_date>%Y|Unknown)s/%(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
2016/Caminandes 3： Llamigos.webm
```

The third example uses the release year (`release_year`) if there is one, otherwise the year of the upload date, and `Unknown` if there is neither.

Use `&` when you want to add a separator only if the field has a value. The next template numbers a video that is in a playlist, as in `11 - TITLE`, and adds nothing to a video that stands alone. The value goes where the `{}` is.

```console
$ yt-dlp --print filename -o '%(playlist_index&{} - |)s%(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes 3： Llamigos.webm
```

## Additional types

Besides `s` and `d`, yt-dlp adds some types of its own.

| Type | Meaning |
|---|---|
| `B` | Treats the value as bytes. `%(title).200B` keeps the value within 200 bytes without cutting in the middle of a character |
| `j` | Makes JSON. `#j` adds line breaks and indentation |
| `l` | Joins a list with commas and spaces. `#l` joins with line breaks |
| `q` | Quotes the value so that it is safe to use in a shell |
| `D` | Adds a suffix that shows the order of magnitude, as in `10M` |
| `S` | Replaces characters so that the value can be used in a file name. `#S` restricts it to ASCII |
| `U` | Applies Unicode normalization (NFC) |

`B` is useful against errors that say the file name is too long. The limit of a file system is set in bytes, not characters, so a Japanese title fits more reliably with `.200B` than with `.100s`.

## Create directories

A `/` in the template becomes a directory separator. Directories that do not exist are created.

```console
$ yt-dlp -f 18 -I 11,14 -o '%(playlist)s/%(playlist_index)s - %(title)s.%(ext)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[download] Destination: Blender Open Movies/11 - Caminandes 3： Llamigos.mp4
...
[download] Destination: Blender Open Movies/14 - ＂Caminandes 2： Gran Dillama＂ - Blender Animated Short.mp4
...
$ find . -type f | sort
./Blender Open Movies/11 - Caminandes 3： Llamigos.mp4
./Blender Open Movies/14 - ＂Caminandes 2： Gran Dillama＂ - Blender Animated Short.mp4
```

A `/` inside a field's value does not become a directory separator; it is replaced with another character. Only a `/` written directly in the template acts as a separator.

## Templates for each kind of file

For files written along with the video, such as subtitles and thumbnails, you can specify a separate template for each kind. Put the name of the kind and `:` at the start of the `-o` value.

```console
$ yt-dlp -q -f 18 --write-thumbnail -o '%(title)s.%(ext)s' -o 'thumbnail:thumbs/%(id)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
$ find . -type f
./Caminandes 3： Llamigos.mp4
./thumbs/SkVqJ1SGeL0.webp
```

The names of the kinds are `subtitle`, `thumbnail`, `description`, `infojson`, `link`, `pl_thumbnail`, `pl_description`, `pl_infojson`, `chapter`, and `pl_video`. The ones that start with `pl_` are for files that hold information about the playlist itself. If you leave the template for a kind empty (`-o "thumbnail:"`), files of that kind are not written.

## Find out the actual name

When post-processing changes the extension, the name you predicted from the template and the name of the finished file no longer match. `--print filename` shows the name before post-processing. You can get the path of the finished file with `--print after_move:filepath`.

```console
$ yt-dlp -x --print after_move:filepath 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
/home/alice/Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].opus
```

When a script needs to know where the file is, use this method rather than predicting the name and assembling it.
