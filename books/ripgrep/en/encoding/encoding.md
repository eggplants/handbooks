# `-E`: search encodings other than UTF-8

You want to find a Japanese word in an old file written in Shift_JIS or EUC-JP. If you pass the pattern as it is, it is not found.

```console
$ rg 'タイムアウト' legacy; echo "exit=$?"
exit=1
```

The file does contain `タイムアウト`, yet `rg` reported nothing and ended with exit status 1 (no match). This is because `rg` reads files as UTF-8, so a Shift_JIS byte sequence is treated as a different sequence from the UTF-8 byte sequence of the pattern.

When you specify the encoding of the file with `-E` (`--encoding`), `rg` converts the file to UTF-8 before it searches.

```console
$ rg -E shift_jis 'タイムアウト' legacy/sjis.txt
2:タイムアウトは30秒
$ rg -E euc-jp 'タイムアウト' legacy/eucjp.txt
2:タイムアウトは30秒
```

The output lines are the converted UTF-8 ones. If the encoding of your terminal is UTF-8, they are not garbled.

**The encoding you specify with `-E` is applied to every file that is searched.** If a file has a different encoding from the one you specified, there is no error; the match is simply not found.

```console
$ rg -E shift_jis 'タイムアウト' legacy/eucjp.txt; echo "exit=$?"
exit=1
```

For a directory that mixes files of different encodings, split the search by encoding. If you can tell the files apart by name, combine `-E` with `-g`.

```console
$ rg -E shift_jis -g 'sjis*' 'タイムアウト' legacy
legacy/sjis.txt
2:タイムアウトは30秒
```

## Names you can specify

The names you can pass to `-E` are the labels defined by the WHATWG Encoding Standard. You can use `shift_jis`, `euc-jp`, `utf-16le`, `gbk`, `windows-1252`, `latin1`, and others. Aliases such as `sjis` are accepted too.

## UTF-16 is handled automatically if there is a BOM

If a UTF-16 file has a BOM (byte order mark) at the start, `rg` converts it to UTF-8 automatically. You do not need `-E`.

```console
$ rg 'タスク' legacy/utf16.txt
1:acme: タスクを実行する
```

UTF-16 without a BOM is specified with `-E utf-16le` or `-E utf-16be`.

## `-E none`: stop the conversion

With `-E none`, `rg` stops all encoding-related processing, including the BOM check, and searches the raw bytes of the file. If you search a UTF-16 file without converting it, nothing matches.

```console
$ rg -E none 'タスク' legacy/utf16.txt; echo "exit=$?"
exit=1
```

`--no-encoding` cancels the `-E` setting and returns to the default. Use it when you want to cancel, from the command line, an `-E` written in the configuration file.

## Searching bytes directly

For a file whose encoding is unknown, or a file that mixes encodings, there is also a way to turn off Unicode in the pattern and specify bytes. Inside `(?-u)`, you can write bytes as `\xFF`.

```console
$ rg -a -o '(?-u)\x83\x5e' legacy/sjis.txt | xxd
00000000: 835e 0a                                  .^.
```

In Shift_JIS, `タ` is the two bytes `83 5E`, and those two bytes appear in the output (the `0a` at the end is the newline). The output is not converted to UTF-8, so it was passed to `xxd` rather than printed directly to the terminal. Because this is a search of data that is not valid UTF-8 and is close to binary, `-a` is added to turn off the binary check.
