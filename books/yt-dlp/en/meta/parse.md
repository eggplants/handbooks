# `--parse-metadata` / `--replace-in-metadata`: rewrite metadata

The information on a video site is not always in the form you want to use. The title carries a stock phrase such as "- Blender Open Movie". The series name and episode number are buried in the title. You want a value other than the uploader's name in the artist field. yt-dlp can rewrite the extracted information before it is used for file names and tags.

The rewritten result is reflected in output templates, `--print`, and `--embed-metadata`.

## `--replace-in-metadata`: replace with a regular expression

`--replace-in-metadata` replaces a field's value using a regular expression. It takes three arguments: the field name, the regular expression, and the replacement string, in that order.

```console
$ yt-dlp --replace-in-metadata title ' - Blender Open Movie$' '' --print title --print filename 'https://www.youtube.com/watch?v=_cMxraX_5RE'
Sprite Fright
Sprite Fright [_cMxraX_5RE].webm
```

The stock phrase at the end of the title was replaced with an empty string. Because `title` changed, the file name changed too.

You can write several field names, separated by `,`, as in `title,uploader`. The regular expression uses the syntax of Python's `re` module, and in the replacement string you can refer to the contents of a group in parentheses with `\1`.

## `--parse-metadata`: read a value into another field

`--parse-metadata` reads part of one field's value and puts it into another field. The argument has the form `SOURCE:PATTERN`, and the first `:` is the separator.

For the pattern, you can write a regular expression that contains named groups. The name of each group becomes the name of a field.

```console
$ yt-dlp --parse-metadata 'title:(?P<series>.+) (?P<episode_number>\d+): (?P<episode>.+)' --print '%(series)s / %(episode_number)s / %(episode)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes / 3 / Llamigos
```

From the title `Caminandes 3: Llamigos`, this extracted three things: the series name, the episode number, and the episode name.

Instead of a regular expression, you can also write the pattern in a form similar to an output template. The part `%(NAME)s` is read as the field with that name.

```console
$ yt-dlp --parse-metadata 'title:%(series)s - %(studio)s Open Movie' --print '%(series)s | %(studio)s' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
Sprite Fright | Blender
```

For a title of the form "artist - song name", common among music videos, `--parse-metadata 'title:%(artist)s - %(track)s'` splits it into two.

**If the title does not match the pattern, no field is created, and there is no error.** The title in the next example has no " - " separator, so nothing is read.

```console
$ yt-dlp --parse-metadata 'title:(?P<artist>.+) - (?P<track>.+)' --print '%(artist)s | %(track)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
NA | NA
```

In a playlist whose titles do not all have the same form, the videos that did not match get a name containing `NA`. It is a good idea to set the string used when there is no value on the output template side, as in `%(artist|Unknown)s`.

## Write a template on the source side

To the left of the `:`, you can write an output template instead of a field name. You can put the result of combining fields or formatting them into another field.

```console
$ yt-dlp --parse-metadata '%(upload_date>%Y)s:%(meta_date)s' --print meta_date 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
2016
```

This takes just the year from the upload date and puts it into a field named `meta_date`.

## `meta_`: set the tags to embed directly

The tags that `--embed-metadata` writes can be overridden with fields that start with `meta_`. If you put a value in `meta_artist`, it becomes the `artist` tag.

```console
$ yt-dlp --parse-metadata 'uploader:%(meta_artist)s' --embed-metadata URL
$ yt-dlp --parse-metadata ':(?P<meta_synopsis>)' --embed-metadata URL
```

The first puts the uploader's name in the `artist` tag. The second empties the `synopsis` tag so that the description is not written twice. If you leave the source side empty, an empty string is read.

The `meta_date` example above was for making the date tag only the year, instead of an eight-digit value such as `20160130`.

## Order and timing of rewrites

`--parse-metadata` and `--replace-in-metadata` run in the order you write them on the command line. You can read the result of a replacement, and you can replace what you have read.

By default, both run right after extraction. This is before format selection, so fields that appear only after the format is decided, such as `ext` and `format_id`, do not exist yet. You can change the stage at which they run by putting `WHEN:` at the start of the argument. The names of the stages are explained in [Extracting information](../print/README.md).

## Download other videos mentioned in the description

If you put URLs in a field named `additional_urls`, yt-dlp downloads those URLs as well, one after another.

```console
$ yt-dlp --parse-metadata 'description:(?P<additional_urls>https?://www\.vimeo\.com/\d+)' URL
```

This adds the first Vimeo URL that appears in the description as an additional target.
