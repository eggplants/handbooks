# Japanese text and character encodings

sed decides the length of a character according to the character encoding of the locale. In a UTF-8 locale, one Japanese character is treated as one character.

```console
$ echo 'こんにちは世界' | sed 's/./X/g'
XXXXXXX
$ echo 'こんにちは世界' | LC_ALL=C sed 's/./X/g'
XXXXXXXXXXXXXXXXXXXXX
```

With `LC_ALL=C`, sed treats the input as a sequence of bytes, so each Japanese character (3 bytes in UTF-8) became three `X`. The same thing happens when you handle Japanese in a shell whose locale is still `C` or `POSIX`. To process text in units of Japanese characters, check with the `locale` command that `LANG` and `LC_ALL` are set to a UTF-8 locale.

## Japanese characters are counted as single characters

```console
$ echo 'こんにちは世界' | sed 's/./&-/3'
こんに-ちは世界
$ echo 'こんにちは世界' | sed 's/世界/ワールド/'
こんにちはワールド
```

## `\w` also matches Japanese characters

In a UTF-8 locale, `\w` and `[[:alpha:]]` also match hiragana and kanji.

```console
$ echo 'ab あい, 漢字!' | sed 's/\w/*/g'
** **, **!
```

## `.` does not match an invalid byte

If the input contains byte sequences that are invalid in the locale's character encoding, `.` and `[^a]` do not match those bytes. This happens, for example, when you process a Shift_JIS file under a UTF-8 locale.

```console
$ printf 'a\377b\n' | sed 's/./X/g' | od -c | head -2
0000000   X 377   X  \n
0000004
$ printf 'a\377b\n' | LC_ALL=C sed 's/./X/g'
XXX
```

The invalid byte was left as it was instead of being replaced by `X`. To process the input as a sequence of bytes, use `LC_ALL=C`. To convert the character encoding, first convert the input to UTF-8 with `iconv`, then pass it to sed.

## CRLF line endings

Files created on Windows end each line with the two characters CR and LF (`\r\n`). sed treats only LF as the line separator, so the CR remains as the last character of the line.

```console
$ printf 'a\r\nb\r\n' | sed 's/$/X/' | od -c | head -2
0000000   a  \r   X  \n   b  \r   X  \n
0000010
$ printf 'a\r\nb\r\n' | sed 's/\r$//' | od -c | head -2
0000000   a  \n   b  \n
0000004
```

In the first example, the `X` was added after the CR. As in the second, `s/\r$//` removes the CR.
