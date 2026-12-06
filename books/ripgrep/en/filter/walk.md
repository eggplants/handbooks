# `-.` / `-L` / `-d` / `--max-filesize`: adjust how far the walk goes

The options that decide how directories are walked are independent of ignore files and globs.

## `-.`: search hidden files

`-.` (`--hidden`) makes hidden files and hidden directories search targets. Use it when you search inside `.github`.

```console
$ rg --hidden checkout
.git/hooks/push-to-checkout.sample
37:# essentially the same as git switch or git checkout that switches
42:# for the default behaviour for git's push-to-checkout hook defined in

.git/hooks/sendemail-validate.sample
53:	git worktree add -fd --checkout "$worktree" "refs/remotes/$remote/$ref" &&

.github/workflows/ci.yml
7:      - uses: actions/checkout@v4
```

Even the sample files inside `.git` got mixed into the output. To leave out `.git`, add `-g '!.git'`.

```console
$ rg --hidden checkout -g '!.git'
.github/workflows/ci.yml
7:      - uses: actions/checkout@v4
```

`--hidden` removes only the filtering of hidden files. Files listed in `.gitignore` stay excluded even if they are hidden. To remove that as well, add `-uu` or `--no-ignore` ([`-u`: remove the filters step by step](unrestricted.md)).

## `-L`: follow symbolic links

By default, `rg` does not follow symbolic links. `acme/shared` is a link to the neighboring `acme-shared`, and `common.py` inside it is not searched. With `-L` (`--follow`), the targets of links are searched too.

```console
$ rg TODO shared
shared/common.py
2:    # TODO: move this helper into acme.utils
$ rg -L TODO shared
shared/common.py
2:    # TODO: move this helper into acme.utils
$ rg -L --files | rg shared
shared/common.py
```

The first command searched the link target because you passed `shared` by name. A link found while walking a directory is not followed without `-L`.

If a link points to a parent directory and following it leads back to the same place, `rg` detects that and prints an error message.

```console
$ ln -s . loop
$ rg -L TODO > /dev/null
rg: File system loop found: ./loop points to an ancestor ./
```

## `-d`: limit the depth

`-d` (`--max-depth`) decides how many levels of directories to descend. `-d 1` targets only the files directly inside the directory where the search starts.

```console
$ rg --files -d 1
Makefile
README.md
acme.toml
```

`-d 0` searches nothing.

## `--max-filesize`: leave out large files

`--max-filesize` does not search files larger than the given number of bytes. You can put `K`, `M`, or `G` after the number. `data/big.txt` is 640,000 bytes.

```console
$ rg --files --max-filesize 100K | rg big; echo "exit=$?"
exit=1
$ rg -c acme --max-filesize 1M data/big.txt
40000
```

## `--one-file-system`: do not enter other file systems

`--one-file-system` keeps `rg` from entering a file system other than the one holding the directory where the search started. Use it when you do not want to walk mounted directories.
