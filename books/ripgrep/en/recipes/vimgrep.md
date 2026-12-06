# Pass results to an editor with `--vimgrep`

You want to open the matching lines from the list of search results in an editor. `--vimgrep` prints the results in the form `path:line:column:text`, which editors can read.

```console
$ rg --vimgrep 'def \w+' src/acme/utils.py
src/acme/utils.py:4:1:def format_duration(seconds):
src/acme/utils.py:11:1:def retry(func, attempts=3, delay=1.0):
```

Vim can read this form as a quickfix list. If you pass a file that holds the results to `-q`, you can jump from the list to a line when Vim starts.

```console
$ vim -q <(rg --vimgrep TODO)
```

To load the results after Vim has started, run `:cexpr system('rg --vimgrep TODO')`. To use `rg` for `:grep`, set `grepprg` and `grepformat`.

```vim
set grepprg=rg\ --vimgrep
set grepformat=%f:%l:%c:%m
```

When a 3-line file has `TODO` on 2 lines, the three methods `-q`, `:cexpr`, and `:grep` all gave the same list with columns (the output of `:clist`) in Vim 9.1.

```text
 1 f.txt:1 col 1: TODO a
 2 f.txt:3 col 1: TODO c
```

## When there are several matches on the same line

`--vimgrep` prints one line per matched part. If a line has several matches, that line is printed repeatedly, as many times as there are matches.

```console
$ rg --vimgrep time src/acme/utils.py
src/acme/utils.py:1:8:import time
src/acme/utils.py:18:13:            time.sleep(delay)
$ rg --vimgrep -o '\w' src/acme/__init__.py | wc -l
33
```

The second command, on a file of only 3 lines, made each match one character. The number of output lines grows in proportion to the number of matches.

**If you use `--vimgrep` with a pattern that has many matches, the amount of output becomes many times the input.** The official manual recommends parsing `--json` rather than `--vimgrep` for integration with editors ([Aggregate with `--json` and `jq`](json-jq.md)). If memory use is a concern, you can keep it down with `-j 1`, which uses one thread.
