# `line` / `block`: rewrite only part of a file

Sometimes you cannot manage a whole file. `git config --global` writes to `~/.config/git/config`. `~/.profile` starts as whatever your distribution provides, and the installers of other tools add lines to it. If you overwrite such files with a source file, you erase what someone else wrote.

For such files, declare only your own share.

## Declaring an edit

Add the following to `[dotfiles]` in `~/src/dotfiles/mise.toml`.

```toml
"~/.profile/editor" = { line = 'export EDITOR=nvim' }
"~/.config/git/config/aliases" = { block = '''
[include]
	path = aliases
''' }
```

The key is the path of the target file followed by the name of the edit. `"~/.profile/editor"` stands for the edit named `editor` on `~/.profile`. The name is used to tell the edits apart when you put several edits in one file.

Before the apply, `~/.config/git/config` has the following contents. It is what `git config --global` wrote.

```console
$ cat ~/.config/git/config
[user]
	name = alice
	email = alice@example.com
[init]
	defaultBranch = main
[safe]
	directory = *
```

Check with `--dry-run`, then apply.

```console
$ mise dot apply --dry-run
render ~/src/dotfiles/ssh/config.tmpl -> ~/.ssh/config (if changed)
edit ~/.profile (line:editor)
edit ~/.config/git/config (block:aliases)
$ mise dot apply
mise files: all files are applied
mise edits: applied ~/.profile (line:editor), ~/.config/git/config (block:aliases)
```

## `line`: add one line

`line` adds the line if it is not in the file. If the file does not exist, it creates it.

```console
$ cat ~/.profile
export EDITOR=nvim
```

By default, it adds the line at the end. To put it at the beginning, add `position = "prepend"`. Once the line is in the file, it is left alone wherever it has been moved to.

## `block`: manage a range enclosed in markers

`block` writes a range enclosed in marker comments.

```console
$ cat ~/.config/git/config
[user]
	name = alice
	email = alice@example.com
[init]
	defaultBranch = main
[safe]
	directory = *
# >>> mise:aliases >>> managed by mise — do not edit between markers
[include]
	path = aliases
# <<< mise:aliases <<<
```

The original content is unchanged, and a block was added at the end. The next time you apply, only what is between the markers is replaced. If you rewrite the `block` in the declaration, only that part of the file changes.

This block includes the `~/.config/git/aliases` that you deployed on the previous page. The aliases are now available.

```console
$ git st --short
?? git/
?? mise.toml
?? nvim/
?? ssh/
```

The comment symbol for the markers is determined by the file extension: `--` for Lua, `;` for INI, `//` for languages such as JavaScript and Go, and `#` for everything else and for files with no extension. If it does not fit, specify it with `comment = '"'`, for example. `~/.vimrc` has no extension, so it gets `#`, but Vim does not read `#` as a comment, so you need to specify it.

`block` cannot be used for files that cannot contain line comments, such as JSON. There is another form, `merge = true`, which manages only specific keys in JSON, TOML, YAML, and INI.

## Checking the state

Edits are listed in `mise dot status` too.

```console
$ mise dot status --verbose | head -7
~/.bashrc              track                                     ~/.config/mise/config.toml  tracked
~/.config/git/aliases  copy      ~/src/dotfiles/git/aliases      ~/src/dotfiles/mise.toml    applied
~/.config/nvim         symlink   ~/src/dotfiles/nvim             ~/src/dotfiles/mise.toml    applied
~/.ssh/config          template  ~/src/dotfiles/ssh/config.tmpl  ~/src/dotfiles/mise.toml    applied
~/.profile            line:editor    ~/src/dotfiles/mise.toml  applied
~/.config/git/config  block:aliases  ~/src/dotfiles/mise.toml  applied

```

## Undoing

`mise dot unapply` removes the files and edits that you deployed. However, it cannot remove a `line` by default.

```console
$ mise dot unapply --dry-run
mise ERROR edits: cannot unapply these entries:
  "~/.profile" (line:editor): line edits have no ownership marker; use --force to remove the line
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

A `block` has markers, so mise can tell that it wrote it. A `line` has no marker, so mise cannot tell whether it added the line or the line was there to begin with. If it is fine to delete it, add `--force`.

```console
$ mise dot unapply --dry-run --force
mise files: ~/.bashrc is tracked in place; nothing to remove (use `mise dot untrack` to stop tracking it)
remove edit ~/.profile (line:editor)
remove edit ~/.config/git/config (block:aliases)
rm ~/.config/git/aliases
rm ~/.config/nvim
rm ~/.ssh/config
rmdir ~/.ssh (if empty)
```

Here, you only check with `--dry-run` and leave the deployment as it is.

## Committing to the repository

Commit what you have so far and push it to a shared repository. In the example, instead of a GitHub repository, a bare repository at `/srv/git/dotfiles.git` on the same machine is used. In practice, the URL would look like `git@github.com:alice/dotfiles.git`.

```console
$ git add -A && git commit -qm "Add dotfiles" && git remote add origin /srv/git/dotfiles.git && git push -q -u origin main && git log --oneline
fcaab24 Add dotfiles
```

mise looks only at the files in the working tree. `mise dot apply` has nothing to do with commits or pushes in this repository.
