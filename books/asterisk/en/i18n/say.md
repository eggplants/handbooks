# Reading out dates, times, and numbers

You want Asterisk to read out numbers and dates, as in "The time is now 10:20". Applications for reading out are provided, such as `SayNumber()`, `SayDigits()`, and `SayUnixTime()`. How well they are supported, though, differs from language to language.

## The read-out applications

| Application | What it does |
|---|---|
| `SayNumber(1234)` | Reads it as a number (one thousand two hundred thirty-four) |
| `SayDigits(567)` | Reads one digit at a time (five, six, seven) |
| `SayAlpha(AB)` | Reads letters one at a time |
| `SayUnixTime(time,timezone,format)` | Reads a UNIX time (in seconds) as a date and time |

The following dialplan checks the difference between English (`en`) and Japanese (`ja`). The time is the UNIX time `1796606400` (10:20 on December 7, 2026, Japan time).

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 810,1,Answer()
 same => n,Set(CHANNEL(language)=en)
 same => n,SayUnixTime(1796606400,Asia/Tokyo,ABdY 'digits/at' IMp)
 same => n,Hangup()

exten => 811,1,Answer()
 same => n,Set(CHANNEL(language)=ja)
 same => n,SayNumber(1234)
 same => n,Hangup()

exten => 812,1,Answer()
 same => n,Set(CHANNEL(language)=ja)
 same => n,SayDigits(567)
 same => n,Hangup()

exten => 813,1,Answer()
 same => n,Set(CHANNEL(language)=ja)
 same => n,SayUnixTime(1796606400,Asia/Tokyo,YmdHM)
 same => n,Hangup()
```

## English: `SayUnixTime()`

In the format, `A` is the day of the week, `B` the month, `d` the day, `Y` the year, `I` the hour on a 12-hour clock, `M` the minute, and `p` AM or PM. Something in quotes, like `'digits/at'`, is played directly, as the name of a sound file.

```console
$ bash -c "grep Playing /var/log/asterisk/full | sed 's/.*Playing //; s/ (language .en.)//' | tr '\n' ' '"
'digits/day-1.ulaw' 'digits/mon-11.ulaw' 'digits/h-7.ulaw' 'digits/2.ulaw' 'digits/thousand.ulaw' 'digits/20.ulaw' 'digits/6.ulaw' 'digits/at.ulaw' 'digits/10.ulaw' 'digits/20.ulaw' 'digits/a-m.ulaw'
```

The files were played in succession: the day of the week (`day-1` is Monday), the month (`mon-11` is December), the day (`h-7` is the seventh), the year (`2`, `thousand`, `20`, `6`), `at`, the hour (`10`), the minute (`20`), and AM (`a-m`). This is how the English read-out works: it breaks a date and time into component sounds and assembles them.

If you omit the time zone in the second argument of `SayUnixTime()`, the time is read out in the time zone of the computer that runs Asterisk. Asterisk reads `/etc/localtime`, not the `TZ` environment variable (see also [Directories and files: where configuration and sounds live](../architecture/files.md); the containers of this environment have `/etc/localtime` set to Japan time as well).

## Japanese: one digit at a time

`SayDigits(567)` reads one digit at a time, so it does not depend on the language.

```console
$ bash -c "grep Playing /var/log/asterisk/full | sed 's/.*Playing //' | tr '\n' ' '"
'digits/5.ulaw' (language 'ja') 'digits/6.ulaw' (language 'ja') 'digits/7.ulaw' (language 'ja')
```

The Japanese `digits/5`, `digits/6`, and `digits/7` were played. For reading out phone numbers or PINs, `SayDigits()` is the dependable choice.

## Japanese: the pitfall of `SayNumber()`

Run `SayNumber(1234)`, which reads its argument as a number, in Japanese.

```console
$ bash -c "grep -E 'WARNING|Playing' /var/log/asterisk/full | sed 's/.*say.c: //; s/.*Playing //' | cut -c1-110"
Language ja not currently supported, defaulting to English
'digits/1.ulaw' (language 'ja')
'digits/thousand.ulaw' (language 'ja')
'digits/2.ulaw' (language 'ja')
'digits/hundred.ulaw' (language 'ja')
'digits/30.ulaw' (language 'ja')
'digits/4.ulaw' (language 'ja')
```

**`ja` is not among the languages that `SayNumber()` supports.** Asterisk emits a warning (`Language ja not currently supported`) and reads the number in English word order. As the output above shows, it joins the Japanese sound files (`digits/1`, `digits/thousand`, and so on) by the English rules, like "1 thousand 2 hundred 30 4", so the result is not a natural read-out in Japanese.

`SayUnixTime()` also breaks down partway in `ja`.

```console
$ bash -c "grep -E 'WARNING' /var/log/asterisk/full | sed 's/.*WARNING.[0-9]*.[^ ]* //' | cut -c1-110"
file.c: File digits/26 does not exist in any format
file.c: Unable to open digits/26 (format (ulaw))
say.c: Unable to play message digits/26
say.c: Unknown character in datetime format YmdHM: m at pos 1
```

The warnings say that a sound file needed to read the year (`digits/26`) does not exist and that some of the format characters are not recognized. As things stand, dates and times cannot be read out in Japanese.

If you want amounts of money or times read out naturally in Japanese, there are three options.

- If there are only a few phrases to read out, list the sound files one by one in the dialplan, as in `Playback(digits/1&digits/hundred)`.
- Use `mode=new` in `say.conf` and write the rules for reading out numbers and dates in the configuration file. The sample `say.conf.sample` explains how to write the rules.
- Use external speech synthesis (TTS) to turn the sentence to be read out into a sound file, and play it.

These were not verified by running them.
