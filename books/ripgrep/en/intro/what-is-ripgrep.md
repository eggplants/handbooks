# What `rg` is

ripgrep is a command-line tool that walks directories recursively and finds the lines that match a regular expression. The command is `rg`. It feels much like `grep`, but its defaults are set up for searching Git repositories.

## Development and license

The author is Andrew Gallant (GitHub account name BurntSushi), and development takes place at <https://github.com/BurntSushi/ripgrep>. It is implemented in Rust. It is dual-licensed under the Unlicense and the MIT license, and you can choose either one, as stated in `COPYING` in the repository.

## The defaults set the scope of the search

By default, `rg` narrows the scope of the search in two ways. First, it searches the current directory recursively even if you pass no directory. Second, it automatically leaves out files that people do not usually read. The files left out are those listed in ignore files such as `.gitignore`, hidden files (names that start with `.`), binary files, and the targets of symbolic links.

You can list the files that will be searched with `--files`. In the `acme` repository, compare that with the number of files `find` finds.

```console
$ find . -type f | wc -l
107
$ rg --files | wc -l
30
$ rg --files
Makefile
README.md
acme.toml
assets/blob.dat
assets/logo.png
bin/acme-deploy
data/access.txt.bz2
data/access.txt.gz
data/access.txt.xz
data/access.txt.zst
data/big.txt
data/users.csv
docs/architecture.md
docs/ja/guide.md
docs/spec.pdf
legacy/crlf.txt
legacy/eucjp.txt
legacy/sjis.txt
legacy/utf16.txt
web/app.js
web/index.html
web/style.css
tests/test_config.py
tests/test_tasks.py
src/acme/tasks.py
src/acme/utils.py
src/acme/server.py
src/acme/config.py
src/acme/__init__.py
vendor/lib.js
```

The files `find` counted include the contents of `.git/` and the files under `build/`, `node_modules/`, and `logs/`. What remains in the `rg --files` list is the files that are not in `.gitignore` and are not hidden. `.github/workflows/ci.yml` is missing from the list because it is in a hidden directory. The list does contain binary files such as `assets/logo.png`. A binary file drops out of the search only once `rg` has opened it and read its contents, so the directory walk cannot tell it apart.

How to bring the excluded files back into the search is explained starting from [Automatic filtering](../filter/automatic.md).

## Regular expressions and character encodings

`rg` searches with Rust's regular expression library (the regex crate). This regex engine has no lookahead and no backreferences. In exchange, even in the worst case the running time stays proportional to the length of the input. When you need lookahead or backreferences, switch to PCRE2 with `-P` ([`-P`: use lookahead and backreferences](../pattern/pcre2.md)).

Unicode support is always on, and `\w` matches Japanese characters too. `rg` does not follow the locale settings (`LANG` or `LC_ALL`). It treats files as UTF-8, and it converts UTF-16 automatically if the file starts with a BOM (byte order mark). You can search other encodings by specifying `-E` ([`-E`: search non-UTF-8 encodings](../encoding/encoding.md)).

## Choosing between `rg` and `grep`

`rg` is not a complete replacement for `grep`. It does not follow the POSIX standard, and it does not have every option `grep` has. For shell scripts that assume the command is installed everywhere and behaves the same way, `grep` is the better fit.

On the other hand, when you search a source code repository, the defaults of `rg` save you effort. It follows `.gitignore`, so you do not have to name the directories to exclude. Files that contain UTF-8 Japanese text can be searched without worrying about the locale settings. The correspondence table for moving over from `grep` is in [Moving from `grep` / `git grep`](../recipes/from-grep.md).
