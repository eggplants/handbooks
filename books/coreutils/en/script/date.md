# `date`: work with dates and times

```console
$ date -d '2026-11-03 09:15:01' '+%Y-%m-%d %H:%M:%S'
2026-11-03 09:15:01
$ date -d '2026-11-03 09:15:01' +%s
1793697301
$ date -d @1793610901
Mon Nov  2 09:15:01 UTC 2026
$ date -u -d '2026-11-03 09:15:01' --iso-8601=seconds
2026-11-03T09:15:01+00:00
$ date -d '2026-11-03' '+%A %j'
Tuesday 307
$ date -d '2026-11-03 +1 week' +%F
2026-11-10
$ date -d '2026-11-03 -1 day' +%F
2026-11-02
$ date -d 'last friday' +%A
Friday
$ date -d '2026-02-28 +1 day' +%F
2026-03-01
$ date -d '2026-13-01' +%F; echo $?
date: invalid date ‘2026-13-01’
1
```

`date` prints the current date and time. With `-d` you can specify a time; it understands relative specifications such as `2026-11-03 +1 week`, `@N` (Unix time in seconds), and English expressions such as `last friday`. An argument that starts with `+` is the output format.

## Specifying the format

| Format | Meaning |
|---|---|
| `%Y-%m-%d` (`%F`) | Year, month, day |
| `%H:%M:%S` (`%T`) | Hour, minute, second |
| `%s` | Unix time in seconds |
| `%A`, `%a` | Name of the weekday (long form, short form) |
| `%j` | Day of the year |
| `%z`, `%Z` | Time zone offset and name |
| `%N` | Nanoseconds |

```console
$ date -d '2026-11-03 09:15:01.123456789' '+%T.%N'
09:15:01.123456789
$ date -d '2026-11-03 09:15:01' '+%z %Z'
+0000 UTC
$ TZ=Asia/Tokyo date -d '2026-11-03 09:15:01 UTC' '+%F %T %z'
2026-11-03 18:15:01 +0900
$ TZ=America/New_York date -d '@1793610901' '+%F %T %Z'
2026-11-02 04:15:01 EST
```

## Time zones

`date` displays times in the time zone given by the environment variable `TZ`. `-u` always uses UTC. Specify a time zone by name, as in `TZ=Asia/Tokyo`.

**If you give `-d` a date and time without a time zone, it is read as a time in the current time zone.** The same `-d '2026-11-03 09:15:01'` therefore means a different instant depending on `TZ`.

```console
$ TZ=Asia/Tokyo date -d '2026-11-03 09:15:01' +%s
1793664901
$ TZ=UTC date -d '2026-11-03 09:15:01' +%s
1793697301
```

## Date arithmetic

`date` cannot print the difference between dates directly, but if you convert them to Unix time, you can get it by subtraction.

```console
$ a=$(date -d 2026-11-03 +%s); b=$(date -d 2026-12-25 +%s); echo $(( (b - a) / 86400 ))
52
$ date -d '2026-01-31 +1 month' +%F
2026-03-03
```

If you add a month to a date at the end of a month, the result may not exist and rolls over into the following month (one month after January 31 is March 3).

## `-s` / `-r` / `--debug`: set the time, show a file's time, check the interpretation

```console
$ touch -d '2026-11-03 09:00:00' ref.txt; date -r ref.txt +%F
2026-11-03
$ date -d 'tomorrow' --debug 2>&1 | head -n 2
date: parsed relative part: +1 day(s)
date: input timezone: TZ="UTC" environment value
```

`-r FILE` prints the modification time of a file. `-s` sets the system time (this requires `root` privileges). `--debug` shows how the `-d` string was interpreted.

## In uutils

Within the range of these examples, `date -d` interprets its input the same way. What differs is the error message for an invalid date: the quotation marks are `‘…’` in GNU and `'…'` in uutils.

```console
$ date -d '2026-11-03 09:15:01' '+%Y-%m-%d %H:%M:%S'
2026-11-03 09:15:01
$ date -d @1793610901
Mon Nov  2 09:15:01 UTC 2026
$ date -d '2026-11-03 +1 week' +%F
2026-11-10
$ date -d 'last friday' +%A
Friday
$ date -d '2026-01-31 +1 month' +%F
2026-03-03
$ TZ=Asia/Tokyo date -d '2026-11-03 09:15:01 UTC' '+%F %T %z'
2026-11-03 18:15:01 +0900
$ date -d '2026-13-01' +%F; echo $?
date: invalid date '2026-13-01'
1
```
