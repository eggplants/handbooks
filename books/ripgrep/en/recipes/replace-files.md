# Replace in bulk with `xargs` and `sed`

You want to rename the function `get_timeout` to `task_timeout`. It is used in several files, and opening them one by one in an editor is a chore. `rg` does not rewrite files. If you find the files to rewrite with `rg` and rewrite them with `sed`, you can replace in bulk.

![rg makes a list of the files that match, xargs hands it to sed, and sed rewrites the files](../images/rg-sed-pipeline.svg)

## Steps

First, check the targets to rewrite. `-l` prints only the paths of the files that match.

```console
$ rg -l get_timeout
tests/test_config.py
src/acme/config.py
src/acme/tasks.py
```

To see which lines will change and how, `-r` shows the lines as they will be after the rewrite, without touching the files.

```console
$ rg get_timeout -r task_timeout
src/acme/config.py
14:def task_timeout(config, name):

src/acme/tasks.py
4:from .config import task_timeout, load_config
13:    timeout = task_timeout(config, name)

tests/test_config.py
1:from acme.config import task_timeout, load_config
5:    assert task_timeout({}, "build") == 30
11:    assert task_timeout(load_config(path), "build") == 5
```

Once you have checked, rewrite.

```console
$ rg -l -0 -w get_timeout | xargs -0 sed -i 's/\bget_timeout\b/task_timeout/g'
```

After rewriting, check that nothing remains (exit status 1) and check the scope of the change.

```console
$ rg get_timeout; echo "exit=$?"
exit=1
$ git diff --stat
 src/acme/config.py   | 2 +-
 src/acme/tasks.py    | 4 ++--
 tests/test_config.py | 6 +++---
 3 files changed, 6 insertions(+), 6 deletions(-)
```

## Explanation of each part

- `rg -l -0 -w get_timeout`: prints the paths of the files that contain `get_timeout` as a word, separated by NULs. `-w` excludes names like `get_timeout_ms`, in which it is part of another name. `-0` keeps it from breaking when a path has a space.
- `xargs -0`: lines up the NUL-separated paths as arguments to `sed`.
- `sed -i 's/\bget_timeout\b/task_timeout/g'`: replaces `get_timeout` inside each file. `\b`, which stands for a word boundary, is a GNU `sed` extension, and it is used here for the same purpose as `-w`.

## Variations and cautions

**`sed -i` rewrites files, so commit your changes in Git beforehand or leave a backup with `-i.bak`.** In a Git repository, you can check the contents with `git diff` after rewriting, and if there is a problem, you can restore with `git restore`.

The `sed` of macOS and FreeBSD requires a backup extension right after `-i`. When you do not need a backup, pass an empty string (`sed -i '' 's/…/…/g'`).

When the pattern contains Japanese, do not add `-w`. All Japanese characters are regarded as word characters, so there is no match if a word is joined to a particle or the like ([Unicode and searching Japanese text](../pattern/unicode.md)).

When you replace several words depending on context, or when the regular expression replacement gets complicated, `perl -pi -e` or a dedicated tool is a better fit than `sed`. Facebook's `fastmod` is a bulk replacement tool that uses part of the same libraries as `rg`.
