# Differences from POSIX and BSD `sed`

When you take a GNU sed script to another environment (BSD sed on macOS, BusyBox's sed, or a sed that follows the POSIX specification exactly), check that it does not use GNU extensions.

## Find the extensions that `--posix` disables

GNU sed's `--posix` disables extensions. With the GNU sed 4.10 used here, the results of `--posix` were as follows.

| Extension | Result with `--posix` |
|---|---|
| `first~step` (`1~2p`) | Error |
| `addr,+N`, `addr,~N` | Error |
| `0,/re/` | Error |
| The `I` of an address (`/re/Ip`) | Error |
| `s///I`, `s///M` | Error |
| `e`, `F`, `z`, `R`, `W`, `v`, `Q`, `T` | Error |
| An exit status such as `q5` | Error |
| The one-line form of `a text` | Error (only the form with a newline after `a\` is allowed) |
| `\+`, `\?`, and <code>\&#124;</code> in a regular expression | A warning is printed, and they are treated as characters |
| `\w`, `\s`, `\b`, and so on | A warning is printed |
| `\U`, `\L`, `\t`, and `\n` in a replacement | A warning is printed |

The "warnings" in the table are the ones that `--posix` in 4.10 now prints for backslash notations inside the `s` command.

```console
$ echo 'abc' | sed --posix 's/\w/x/'
sed: warning: using "\w" in the 's' command is not portable
abc
$ seq 3 | sed --posix -n '1~2p'
sed: -e expression #1, char 2: unknown command: '~'
```

`-E` (extended regular expressions) has been adopted into POSIX. BSD's sed has long accepted it too. `-r` is the older GNU spelling; if you care about portability, standardize on `-E`.

## The suffix of `-i`

In GNU sed, the suffix of `-i` can be omitted. BSD-family sed always takes a suffix argument after `-i`, so when you do not need a backup, you write `-i ''`. In GNU sed, this form means something entirely different.

```console
$ sed -i '' 's/apple/X/' fruits.txt; echo $?
sed: can't read s/apple/X/: No such file or directory
2
```

GNU sed reads `''` as an (empty) script and `'s/apple/X/'` as an input file name, so it fails. A script that must run on both GNU and BSD should write the suffix right after `-i`, as in `-i.bak`, keep the backup, and delete it afterward. Alternatively, avoid `-i`, as in `sed ... > tmp && mv tmp file`. The BSD version was not run in this environment, so when you port a script, check the manual of the target sed.

## Locales and character encodings

The behavior of POSIX sed is determined by the locale. Unless the locale is a UTF-8 one, one Japanese character is treated as several bytes ([Japanese text and character encodings](../regex/multibyte.md)).

## Whether `N` prints on the last line

On the last line, GNU sed's `N` prints the pattern space and exits. POSIX specifies that nothing is printed. With `POSIXLY_CORRECT` or `--posix`, you get the POSIX behavior.

## Where a label ends

GNU sed lets you end a label name with `;`, as in `:a;N;$!ba`. POSIX sed does not let you follow `:`, `b`, or `t` with `;` and another command, and BSD sed reads a label name up to the end of the line. So separate the label from what follows with `-e` or a newline.
