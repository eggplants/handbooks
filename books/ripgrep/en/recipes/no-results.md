# What to check when there are no results

A line that should be there does not appear in the output. When no line matches, `rg` prints nothing. It is not an error either, so you have to isolate the cause of the empty result yourself.

The cause is often one of these: the file is left out of the search targets, the pattern is not what you meant, the place searched is wrong, the contents of the file cannot be read, or a setting is changing the result. Check in this order.

## 1. Whether the file is a search target

The first thing to suspect is that the file was left out by the automatic filtering. Here is an example of looking for `SECRET` in `.env`.

```console
$ rg SECRET; echo "exit=$?"
exit=1
$ rg --files | rg env; echo "exit=$?"
exit=1
$ rg --debug SECRET 2>&1 | rg -o 'ignoring \./\.env.*original: "[^"]*"'
ignoring ./.env: Ignore(IgnoreMatch(Gitignore(Glob { from: Some("./.gitignore"), original: ".env"
$ rg -uu SECRET
.env
1:SECRET_KEY=not-a-real-secret
```

If the name of the file you are looking for is not in the output of `rg --files`, it is not a search target. `--debug` shows why it was left out, and if you loosen the filtering, as with `-uu`, you find it ([`--debug`: find out why a file was excluded](../filter/debug.md), [`-u`: remove the filters step by step](../filter/unrestricted.md)).

## 2. How the pattern is written

The pattern is read as a regular expression. When you search for a string that contains symbols, add `-F`. Case is distinguished, so try `-i` or `-S` ([`-F`: search for a literal string](../pattern/fixed-strings.md), [`-i` / `-S` / `-s`: choose how letter case is handled](../pattern/case.md)).

If you are looking for a Japanese word and have added `-w`, remove it. Japanese words hardly ever match with `-w` ([Unicode and searching Japanese text](../pattern/unicode.md)).

## 3. Where to search

When standard input is connected to a pipe, `rg` without a path searches standard input, not the directory. When nothing comes out inside a script or at the end of `xargs`, try adding `.`, as in `rg PAT .` ([Where to search: files, directories, and standard input](../basics/paths.md)).

## 4. The contents of the file

If the file is not UTF-8, a Japanese pattern does not match. For Shift_JIS or EUC-JP files, specify the encoding with `-E` ([`-E`: search encodings other than UTF-8](../encoding/encoding.md)). If the file is being left out as binary, you can find out whether there was a match with `--binary` ([`--binary` / `-a`: handle binary files](../encoding/binary.md)). If the file has CR LF line endings and you use `$`, try `--crlf`.

## 5. The settings of `rg`

A configuration file or an alias may be changing the result. Try it with `--no-config`, so that the configuration file is not read. Check with `type -a rg` that `rg` has not been replaced by another command ([Precedence of the configuration file and the command line](../config/precedence.md), [When `rg` is a different command](../shell/alias.md)).

## Look at the exit status and the messages

If the exit status is 1, the search ended normally and no matching line was found. If it is 2, an error occurred. Error messages go to standard error. When you process the output of `rg` through a pipe, check that the messages are showing on the screen ([Exit status](../basics/exit-status.md)).
