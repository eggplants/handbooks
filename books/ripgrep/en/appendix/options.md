# Option reference

The options listed in `rg -h` are collected in tables by kind. The link in the description column goes to the page that explains the option. For options that take a value, the name of the value is written after `=`. Some options have an opposite option with `--no-`. The detailed specification is in `rg --help`.

The version used for the examples in this book is 16.0.0.

## Input

| Option | Meaning |
|---|---|
| `-e`, `--regexp=PATTERN` | [Specify a pattern (can be given more than once)](../pattern/multiple.md) |
| `-f`, `--file=PATTERNFILE` | [Read patterns from a file](../pattern/multiple.md) |
| `--in=INPUTFILE` | [Read the list of paths to search from a file, separated by newlines](../filter/files.md) |
| `--in0=INPUTFILE` | [Read the list of paths to search from a file, separated by NULs](../filter/files.md) |
| `--pre=COMMAND` | [Convert files with a command before searching](../preprocess/pre.md) |
| `--pre-glob=GLOB` | [Limit the files that `--pre` applies to with a glob](../preprocess/pre.md) |
| `-z`, `--search-zip` | [Decompress compressed files and search them](../preprocess/search-zip.md) |

## Search

| Option | Meaning |
|---|---|
| `-s`, `--case-sensitive` | [Distinguish case (the default)](../pattern/case.md) |
| `--crlf` | [Treat CR LF as the line terminator](../encoding/line-terminator.md) |
| `--dfa-size-limit=NUM` | [The upper limit of the regular expression cache](../performance/limits.md) |
| `-E`, `--encoding=ENCODING` | [Specify the encoding of files](../encoding/encoding.md) |
| `--engine=ENGINE` | [Choose the regular expression engine (`default`, `pcre2`, `auto`)](../pattern/pcre2.md) |
| `-F`, `--fixed-strings` | [Treat the pattern as a literal string](../pattern/fixed-strings.md) |
| `-i`, `--ignore-case` | [Do not distinguish case](../pattern/case.md) |
| `-v`, `--invert-match` | [Select the lines that do not match](../pattern/match-conditions.md) |
| `-x`, `--line-regexp` | [Match the whole line](../pattern/match-conditions.md) |
| `--max-bytes=NUM` | [Limit the bytes read from one file](../output/limits.md) |
| `-m`, `--max-count=NUM` | [Limit the number of matching lines per file](../output/limits.md) |
| `--mmap` | [Read with a memory map when possible](../performance/limits.md) |
| `-U`, `--multiline` | [Allow a match to span multiple lines](../pattern/multiline.md) |
| `--multiline-dotall` | [Let `.` match a newline too](../pattern/multiline.md) |
| `--no-unicode` | [Turn off Unicode handling (`\w` and the like become ASCII)](../pattern/unicode.md) |
| `--null-data` | [Make the line terminator NUL](../encoding/line-terminator.md) |
| `-P`, `--pcre2` | [Use the PCRE2 engine](../pattern/pcre2.md) |
| `--regex-size-limit=NUM` | [The upper limit of the size of the compiled regular expression](../performance/limits.md) |
| `-S`, `--smart-case` | [Do not distinguish case if the pattern is all lowercase](../pattern/case.md) |
| `--stop-on-nonmatch` | After a matching line, stop searching the file when a non-matching line is met (see the section after this table) |
| `-a`, `--text` | [Turn off the binary check and search as text](../encoding/binary.md) |
| `-j`, `--threads=NUM` | [Set the number of threads (0 for automatic)](../performance/threads.md) |
| `-w`, `--word-regexp` | [Match as a word](../pattern/match-conditions.md) |
| `--auto-hybrid-regex` | [Deprecated. Use `--engine auto`](deprecated.md) |
| `--no-pcre2-unicode` | [Deprecated. Use `--no-unicode`](deprecated.md) |

## Filtering

| Option | Meaning |
|---|---|
| `--binary` | [Search binary files too, in binary mode](../encoding/binary.md) |
| `-L`, `--follow` | [Follow symbolic links](../filter/walk.md) |
| `-g`, `--glob=GLOB` | [Include or exclude with a glob (`!` to exclude)](../filter/glob.md) |
| `--glob-case-insensitive` | [Do not distinguish case in any glob](../filter/glob.md) |
| `-G`, `--glob-not=GLOB` | [Exclude what matches the glob](../filter/glob.md) |
| `-.`, `--hidden` | [Search hidden files and hidden directories](../filter/walk.md) |
| `--iglob=GLOB` | [A glob that does not distinguish case](../filter/glob.md) |
| `--ignore-file=PATH` | [Pass an additional ignore file](../filter/ignore-files.md) |
| `--ignore-file-case-insensitive` | [Do not distinguish case in the rules of ignore files](../filter/ignore-files.md) |
| `-d`, `--max-depth=NUM` | [Limit the depth of the directories walked](../filter/walk.md) |
| `--max-filesize=NUM` | [Do not search files larger than the given size](../filter/walk.md) |
| `--no-ignore` | [Do not use ignore files](../filter/ignore-files.md) |
| `--no-ignore-dot` | [Do not use `.ignore` and `.rgignore`](../filter/ignore-files.md) |
| `--no-ignore-exclude` | [Do not use `.git/info/exclude`](../filter/ignore-files.md) |
| `--no-ignore-files` | [Do not use the files passed with `--ignore-file`](../filter/ignore-files.md) |
| `--no-ignore-global` | [Do not use the global gitignore](../filter/ignore-files.md) |
| `--no-ignore-parent` | [Do not use the ignore files of parent directories](../filter/ignore-files.md) |
| `--no-ignore-vcs` | [Do not use version control ignore files such as `.gitignore`](../filter/ignore-files.md) |
| `--no-require-git` | [Use `.gitignore` even outside a Git repository](../filter/automatic.md) |
| `--one-file-system` | [Do not enter directories on other file systems](../filter/walk.md) |
| `-t`, `--type=TYPE` | [Search only files of the given type](../filter/type.md) |
| `-T`, `--type-not=TYPE` | [Exclude files of the given type](../filter/type.md) |
| `--type-add=TYPESPEC` | [Add a glob to a file type](../filter/type-define.md) |
| `--type-clear=TYPE` | [Empty the globs of a file type](../filter/type-define.md) |
| `-u`, `--unrestricted` | [Remove the filtering as many times as the option is given](../filter/unrestricted.md) |

## Output

| Option | Meaning |
|---|---|
| `-A`, `--after-context=NUM` | [Also print the N lines after a matching line](../output/context.md) |
| `-B`, `--before-context=NUM` | [Also print the N lines before a matching line](../output/context.md) |
| `--block-buffered` | Buffer the output in blocks (see the section after this table) |
| `-b`, `--byte-offset` | [Print the byte offset of the start of the line](../output/layout.md) |
| `--color=WHEN` | [Decide whether to use color](../output/color.md) |
| `--colors=COLOR_SPEC` | [Specify colors and styles](../output/color.md) |
| `--column` | [Print the column of the match](../output/layout.md) |
| `-C`, `--context=NUM` | [Also print the N lines before and after a matching line](../output/context.md) |
| `--context-separator=SEP` | [Set the separator between groups of matches](../output/context.md) |
| `--field-context-separator=SEP` | [Set the field separator of context lines](../output/context.md) |
| `--field-match-separator=SEP` | [Set the field separator of matching lines](../output/context.md) |
| `--heading` | [Group the results by file](../basics/output-format.md) |
| `-h`, `--help` | [Show help (`-h` is the short form, `--help` the long form)](../shell/completion.md) |
| `--hostname-bin=COMMAND` | [Specify the command that prints the host name](../output/hyperlink.md) |
| `--hyperlink-format=FORMAT` | [Specify the format that turns paths into links](../output/hyperlink.md) |
| `--include-zero` | [With `-c`, also print the files with 0 matches](../output/summary.md) |
| `--line-buffered` | Buffer the output by line (see the section after this table) |
| `-n`, `--line-number` | [Print line numbers](../basics/output-format.md) |
| `-N`, `--no-line-number` | [Do not print line numbers](../basics/output-format.md) |
| `-M`, `--max-columns=NUM` | [Do not print lines longer than the given length](../output/limits.md) |
| `--max-columns-preview` | [Show the beginning of long lines](../output/limits.md) |
| `-0`, `--null` | [Print a NUL after the path](../output/layout.md) |
| `-o`, `--only-matching` | [Print only the matched part](../output/replace.md) |
| `--path-separator=SEP` | [Change the separator character of printed paths](../output/layout.md) |
| `--passthru` | [Print the lines that do not match too](../output/replace.md) |
| `-p`, `--pretty` | [Turn on color, headings, and line numbers together](../output/layout.md) |
| `-q`, `--quiet` | [Print nothing (report through the exit status)](../basics/exit-status.md) |
| `-r`, `--replace=TEXT` | [Replace the matched part and print the result](../output/replace.md) |
| `--sort=SORTBY` | [Sort the results in ascending order](../output/sort.md) |
| `--sortr=SORTBY` | [Sort the results in descending order](../output/sort.md) |
| `--trim` | [Omit leading whitespace](../output/limits.md) |
| `--vimgrep` | [Print in the form `path:line:column:text`, once per match](../output/layout.md) |
| `-H`, `--with-filename` | [Print file names](../basics/output-format.md) |
| `-I`, `--no-filename` | [Do not print file names](../basics/output-format.md) |
| `--sort-files` | [Deprecated. Use `--sort path`](deprecated.md) |

## Output format

| Option | Meaning |
|---|---|
| `-c`, `--count` | [Print the number of matching lines for each file](../output/summary.md) |
| `--count-matches` | [Print the number of matched parts for each file](../output/summary.md) |
| `-l`, `--files-with-matches` | [Print the paths of files that have a match](../output/summary.md) |
| `--files-without-match` | [Print the paths of files that have no match](../output/summary.md) |
| `--json` | [Print the results as JSON Lines](../output/json.md) |

## Logging

| Option | Meaning |
|---|---|
| `--debug` | [Print debugging output](../filter/debug.md) |
| `--no-ignore-messages` | Do not print the messages about syntax errors in ignore files (see the section after this table) |
| `--no-messages` | [Do not print some error messages](../basics/exit-status.md) |
| `--stats` | [Print search statistics](../output/limits.md) |
| `--trace` | [Print even more detailed output about what `rg` is doing](../filter/debug.md) |

## Other

| Option | Meaning |
|---|---|
| `--files` | [List the files that are search targets](../filter/files.md) |
| `--generate=KIND` | [Generate the man page and completion scripts](../shell/completion.md) |
| `--no-config` | [Do not read the configuration file](../config/precedence.md) |
| `--pcre2-version` | [Print the PCRE2 version](../pattern/pcre2.md) |
| `--type-list` | [Print the list of file types](../filter/type.md) |
| `-V`, `--version` | [Print the version of `rg` and the features built in](../intro/install.md) |

## Options in the table that have no page of their own

### `--stop-on-nonmatch`

After finding a matching line, `rg` stops searching the file as soon as it meets a line that does not match. When the matching lines should be contiguous (in a file whose lines are sorted, for example), this saves reading the rest. It cancels `-U`.

```console
$ printf 'a1\na2\nb\na3\n' | rg a
a1
a2
a3
$ printf 'a1\na2\nb\na3\n' | rg --stop-on-nonmatch a
a1
a2
```

### `--line-buffered` / `--block-buffered`

`rg` writes its output line by line when the output goes to a terminal, and in blocks of a larger size when it goes to a pipe or a file. `--line-buffered` forces line-by-line writing. Use it when output keeps arriving, such as when you pass the output of `tail -f` through `rg` and on to the next command. `--block-buffered` forces writing in blocks. It is the better choice when you print a large amount of output to a terminal.

### `--no-ignore-messages`

When there is a mistake in the syntax of an ignore file, `rg` prints a message to standard error. This option suppresses only that kind of message.
