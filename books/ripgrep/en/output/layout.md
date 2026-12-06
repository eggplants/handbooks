# `--heading` / `--column` / `--vimgrep` / `-p`: change the output layout

The information that goes before a matching line (the file name, the line number, the column) and the way lines are grouped can be changed with options. `--heading` and `-n` were explained in [The output format differs between a terminal and a pipe](../basics/output-format.md).

## `--column`: print the column

`--column` adds the column where the matched part starts, after the line number. Columns are counted from 1.

```console
$ rg --column port acme.toml
3:1:port = 8080
```

**Columns are counted in bytes, not characters.** A Japanese character in UTF-8 takes 3 bytes, so on a line that contains Japanese, the value is larger than the position you see.

```console
$ rg --column タスク docs/ja/guide.md
3:18:acme は小さなタスクランナーである。設定ファイル `acme.toml` にタスクを書き、`acme run` で実行する。
5:4:## タスク
7:1:タスクのタイムアウトは 30 秒が既定である。
```

On line 3, `タスク` is the 10th character counting from the start of the line, but the column printed is 18.

## `--vimgrep`: print in a form editors read

`--vimgrep` prints one line per matched part, in the form `path:line:column:text`. If a line has several matches, you get as many lines as there are matches. It is an option for passing results to an editor that can read this form, such as Vim's quickfix.

```console
$ rg --vimgrep time src/acme/utils.py
src/acme/utils.py:1:8:import time
src/acme/utils.py:18:13:            time.sleep(delay)
```

`--vimgrep` cancels `--heading` and turns on `-n` and `--column`.

## `-b`: print the byte offset

`-b` (`--byte-offset`) adds the position of the start of the line, in bytes from the start of the file (counted from 0).

```console
$ rg -b def src/acme/utils.py
4:14:def format_duration(seconds):
11:186:def retry(func, attempts=3, delay=1.0):
```

## `-p`: specify a readable form in one option

`-p` (`--pretty`) combines `--color=always`, `--heading`, and `-n`. Use it when you pass the output to a pager that can show color.

```console
$ rg -p TODO | less -R
```

## `-0`: end paths with a NUL

`-0` (`--null`) prints a NUL byte after the path, instead of the separator symbol. `xargs -0` can read it correctly even when file names contain spaces or newlines.

```console
$ rg -l -0 TODO | xargs -0 echo
README.md bin/acme-deploy web/app.js src/acme/config.py src/acme/server.py
```

## `--path-separator`: change the path separator

`--path-separator` changes the separator character of the paths it prints. Use it on Windows, where the path separator is `\`, to match a shell that uses `/` (such as Git Bash).

```console
$ rg --path-separator '|' -l TODO
README.md
bin|acme-deploy
web|app.js
src|acme|config.py
src|acme|server.py
```
