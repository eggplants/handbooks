# `--match-filters` / `--dateafter`: download only the videos that match conditions

Sometimes you want to choose by content rather than by number: only short videos, only videos from this year, no recordings of live streams. These conditions cannot be decided without looking at information about the video. yt-dlp extracts the videos one by one and skips those that do not match.

## `--dateafter` / `--datebefore`: narrow by upload date

`--dateafter` downloads only videos uploaded on or after the given date. The next example selects, from the first four videos in the playlist, those from 2025 onward. `-s` is given, so nothing is downloaded.

```console
$ yt-dlp -s -I 1:4 --dateafter 20250101 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[youtube:tab] Playlist Blender Open Movies: Downloading 4 items of 18
[download] Downloading item 1 of 4
...
[info] 39h7ZJbRcsw: Downloading 1 format(s): 401+251-15
[download] Downloading item 2 of 4
...
[info] l5OZu-IrXpw: Downloading 1 format(s): 701+251
[download] Downloading item 3 of 4
...
[download] 2024-11-07 upload date is not in range 2025-01-01 to 9999-12-31
[download] Downloading item 4 of 4
...
[download] 2023-09-12 upload date is not in range 2025-01-01 to 9999-12-31
[download] Finished downloading playlist: Blender Open Movies
```

The third and fourth videos were skipped because their upload dates are outside the range. Extraction was done for the skipped videos too, in the parts omitted as `...`, because the upload date cannot be known without reading the video's page.

Besides `YYYYMMDD`, a date can be written relative to today.

| Form | Meaning |
|---|---|
| `20250101` | January 1, 2025 |
| `today` | Today |
| `yesterday` | Yesterday |
| `today-2weeks` | Two weeks ago |
| `now-6months` | Six months ago |

The units are `day`, `week`, `month`, and `year`. `--datebefore` selects videos on or before the date, and `--date` selects videos from exactly that day. Dates are compared in UTC.

## `--match-filters`: narrow by field values

Write conditions for `--match-filters` using the fields available in output templates, with the same operators as format filters.

```console
$ yt-dlp --flat-playlist --match-filters 'duration<180' --print '%(playlist_index)s %(duration_string)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
01 1:22 OVERGROWN - Blender Feature Film (Teaser)
09 1:01 The Daily Dweebs - 8K UHD Stereoscopic 3D
11 2:31 Caminandes 3: Llamigos
14 2:27 "Caminandes 2: Gran Dillama" - Blender Animated Short
```

Only the videos shorter than 180 seconds remain. Conditions are written as follows.

| Form | Meaning |
|---|---|
| `duration<180` | Compares numbers: `<`, `<=`, `>`, `>=`, `=`, `!=` |
| `title*=Blender` | Compares strings: `=`, `^=`, `$=`, `*=`, `~=` (regular expression) |
| `is_live` | The field exists and is true |
| `!is_live` | The field does not exist or is false |
| `duration<180 & view_count>1000` | Joined with `&`, videos that satisfy both |
| `like_count>?100` | With `?`, videos whose value is unknown are kept too |

If you write `--match-filters` more than once, videos that satisfy any one of them remain. Just remember that "and" is `&` inside one value, and "or" is repeating the option.

Here are some commonly used conditions.

```console
$ yt-dlp --match-filters '!is_live & live_status!=is_upcoming' URL
$ yt-dlp --match-filters 'duration>60' URL
$ yt-dlp --match-filters "title~='(?i)tutorial'" URL
```

The first excludes streams that are live now or scheduled for later. The second excludes videos of 60 seconds or less (most of them short-form videos). The third selects videos whose title contains `tutorial`, ignoring case.

**Relative dates such as `today-2weeks` cannot be used inside `--match-filters`.** If you write `upload_date>=today-1month`, there is no error, and every video is judged not to match. Relative dates work only in date-specific options such as `--dateafter`; in `--match-filters`, write an eight-digit number, as in `upload_date>=20260101`.

## Information in the list and information that needs extraction

The `duration<180` example above worked even with `--flat-playlist`, because the list of a YouTube playlist contains the title, the length, and the view count. The upload date, on the other hand, is not in the list.

```console
$ yt-dlp --flat-playlist --print '%(playlist_index)s %(upload_date)s %(view_count)s %(url)s' -I 1:2 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
1 NA 438000 https://www.youtube.com/watch?v=39h7ZJbRcsw
2 NA 625000 https://www.youtube.com/watch?v=l5OZu-IrXpw
```

In an ordinary download without `--flat-playlist` too, yt-dlp skips a video before extraction when it can decide the condition from the list information alone. Narrowing by length or title is fast even for a large playlist. Narrowing by upload date is slow, because it needs extraction one video at a time.

## `--break-match-filters`: stop at the first video that does not match

When you want "only this year's videos" from a newest-first list, once one video from before this year appears, everything after it is older. Extracting the rest one by one to check is a waste. `--break-match-filters` stops the whole run at the point where a video that does not match appears.

```console
$ yt-dlp -I 1:6 --break-match-filters 'upload_date>=20240101' --print '%(upload_date)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
20260914 OVERGROWN - Blender Feature Film (Teaser)
20260511 SINGULARITY - Painterly Space Adventure
20241107 Project Gold - Blender Stylized Rendering Showcase
```

`-I 1:6` targeted six videos, but the fourth (from 2023) did not match the condition, so the run ended there. The fifth and sixth were not extracted. The exit code when a run is cut off is 101.

**`--dateafter` has no such cutoff.** It only skips videos outside the range and keeps extracting to the end of the list. To cut a newest-first list at a date, writing `--break-match-filters 'upload_date>=DATE'` is faster. In an oldest-first list it would stop at the old video at the very beginning, so it cannot be used there.

When you pass several URLs, the cutoff applies to the remaining URLs too. To cut off per URL and move on to the next one, add `--break-per-input`. In that case the exit code is 0 even after a cutoff.
