# `mise dot apply`: deploy from a repository

Tracking was a way to protect the files you already have. When you want the same config on a new machine, or want to keep config in a form that can be reviewed, you will want to collect the source files of your config in one repository. Deploying creates the files in your home directory from the contents of that repository.

## Preparing a dotfiles repository

In `~/src/dotfiles`, put three config files and a `mise.toml`.

```console
$ cd ~/src/dotfiles
$ find . -path ./.git -prune -o -type f -print | sort
./git/aliases
./mise.toml
./nvim/init.lua
./ssh/config.tmpl
$ cat mise.toml
[dotfiles]
"~/.config/git/aliases" = { source = "git/aliases", mode = "copy" }
"~/.config/nvim" = { source = "nvim" }
"~/.ssh/config" = { source = "ssh/config.tmpl", mode = "template", permissions = "0600" }
```

A line in `[dotfiles]` has three parts. The key is the target (where the file is used), `source` is the source file, and `mode` is how the target is created. A relative `source` path is resolved from the directory that contains that `mise.toml`.

| `mode` | How it is created | Suited to |
|---|---|---|
| `symlink` | Creates a symbolic link to the source file. The default when `mode` is omitted | Files and directories that only you edit |
| `symlink-each` | Walks the directory and creates a link for each file in it | Places where other files also live, such as the home directory |
| `copy` | Copies the source file | Files that an application rewrites, and files read by programs that do not follow links |
| `template` | Writes the result of processing the source file as a template | Files whose contents differ from machine to machine |

The third source file is a template.

```console
$ cat ssh/config.tmpl
Host *
  User {{ env.USER }}
  IdentityFile ~/.ssh/id_ed25519_{{ os() }}
```

## Trusting, checking, and applying

The repository's `mise.toml` is a project config. `[dotfiles]` is an item that needs trust, so run `mise trust` first. If you have not trusted it, `mise dot apply` stops with the error `Config files in ~/src/dotfiles/mise.toml are not trusted.`

```console
$ mise trust
mise trusted ~/src/dotfiles
```

`--dry-run` shows what would happen, in the form of shell commands.

```console
$ mise dot apply --dry-run
cp ~/src/dotfiles/git/aliases ~/.config/git/aliases
ln -sf ~/src/dotfiles/nvim ~/.config/nvim
render ~/src/dotfiles/ssh/config.tmpl -> ~/.ssh/config (if changed)
```

If it looks fine, apply.

```console
$ mise dot apply
mise files: copied ~/src/dotfiles/git/aliases to ~/.config/git/aliases
mise files: created symlink ~/.config/nvim -> ~/src/dotfiles/nvim
mise files: rendered ~/src/dotfiles/ssh/config.tmpl to ~/.ssh/config
mise files: applied ~/.config/git/aliases, ~/.config/nvim, ~/.ssh/config
```

Each of the three targets was created in its own way.

```console
$ ls -l ~/.config/nvim | cut -d" " -f9-
21:29 /home/alice/.config/nvim -> /home/alice/src/dotfiles/nvim
$ cat ~/.ssh/config
Host *
  User alice
  IdentityFile ~/.ssh/id_ed25519_linux
$ stat -c "%a %n" ~/.ssh/config
600 /home/alice/.ssh/config
```

The template's `env.USER` and `os()` were replaced with values, and, as `permissions` says, the permissions are 600.

`mise dot status --verbose` lists the state of each declaration.

```console
$ mise dot status --verbose | head -5
~/.bashrc              track                                     ~/.config/mise/config.toml  tracked
~/.config/git/aliases  copy      ~/src/dotfiles/git/aliases      ~/src/dotfiles/mise.toml    applied
~/.config/nvim         symlink   ~/src/dotfiles/nvim             ~/src/dotfiles/mise.toml    applied
~/.ssh/config          template  ~/src/dotfiles/ssh/config.tmpl  ~/src/dotfiles/mise.toml    applied

```

The `~/.bashrc` that you tracked on the previous page and the three you just deployed are listed in one table. The fourth column is the file in which each declaration is written.

`mise dot apply` compares each target with its source file and writes only the ones that differ. Running it again changes nothing.

```console
$ mise dot apply
mise files: all files are applied
```

## When you change a source file

For things that are linked (`nvim`), editing the source file is reflected in the target as it is. For copies and templates, you need to apply again. Try adding an alias to `git/aliases`.

```console
$ echo "	co = checkout" >> git/aliases
$ mise dot diff
dotfile differs: ~/.config/git/aliases
  content differs: ~/src/dotfiles/git/aliases -> ~/.config/git/aliases
--- ~/.config/git/aliases (current)
+++ ~/src/dotfiles/git/aliases (desired)
@@ -1,3 +1,4 @@
 [alias]
 	st = status
 	lg = log --oneline --graph
+	co = checkout
```

`mise dot diff` shows what would change if you applied. `(current)` is the current target, and `(desired)` is the source file.

Because it would overwrite an existing file, mise asks for confirmation. Where there is no terminal, nobody can answer the prompt, so it fails with an error and you need `--yes`.

```console
$ mise dot apply
mise ERROR files: applying would overwrite ~/.config/git/aliases and nothing keeps the current content, but there was nobody to ask; run `mise dot diff` to review it, then pass --yes to proceed non-interactively
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
$ mise dot apply --yes
mise files: copied ~/src/dotfiles/git/aliases to ~/.config/git/aliases
mise files: applied ~/.config/git/aliases
```

`nothing keeps the current content` in the error means that the content to be overwritten would survive nowhere. If you track the target file, the content before the overwrite is kept in a checkpoint and you can restore it with `mise dot undo`. In that case, mise applies without asking.

## When you edit a target directly

A copied file is an ordinary file, so you can end up editing the target by accident. An application may also rewrite its own config file.

```console
$ echo "	sw = switch" >> ~/.config/git/aliases
$ mise dot status | head -3
✓ 3 entries up to date (`--verbose` lists them all)
~/.config/git/aliases  copy  ~/src/dotfiles/git/aliases  ~/src/dotfiles/mise.toml  differs (content differs)

```

The state became `differs`. If you run `mise dot apply` now, the target is overwritten with the source file, and your edit in the target is lost. mise warns you about this.

```console
$ mise dot apply
mise WARN  files: ~/.config/git/aliases was edited since mise last wrote it; applying overwrites the edit. Move it into ~/src/dotfiles/git/aliases to keep it
mise ERROR files: applying would overwrite ~/.config/git/aliases and nothing keeps the current content, but there was nobody to ask; run `mise dot diff` to review it, then pass --yes to proceed non-interactively
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

If you want to keep the edit, use `mise dot add` to take the target's contents into the source file.

```console
$ mise dot add ~/.config/git/aliases
mise dotfiles: copied ~/.config/git/aliases to ~/src/dotfiles/git/aliases
mise dotfiles: updated ~/.config/git/aliases
mise files: all files are applied
$ cat git/aliases
[alias]
	st = status
	lg = log --oneline --graph
	co = checkout
	sw = switch
```

**`mise dot add` replaces the source file with the contents of the target.** If the source file has changes that exist only there, they are lost. Check the difference between the two with `mise dot diff` first.

`mise dot add` can also be used on files you have not declared yet. In that case, it moves the file into the dotfiles directory, creates a link in its original place, and adds a declaration. It is the entry point for bringing existing config files into the repository one by one. You cannot use it on the target of a template, because it would overwrite the template's expressions with the processed result.

## Where declarations are read

`[dotfiles]` in `~/src/dotfiles/mise.toml` is project config, so it is read only inside that directory.

```console
$ cd ~ && mise dot status | head -2
✓ 1 entry up to date (`--verbose` lists them)

$ mise -C ~/src/dotfiles dot status | head -2
✓ 4 entries up to date (`--verbose` lists them)

```

In the home directory, only the tracking declaration in the global config is visible. When you operate from another location, specify the directory with `-C`.

If you want to apply from anywhere, write the declarations in the global config. In that case, write `source` as a path from the home directory, as in `~/src/dotfiles/git/aliases`.

## Stopping deployment

`mise dot unapply` deletes the files that you deployed. Files that you track are not affected. You can check beforehand what would be deleted with `--dry-run`. You will see how to use it at the end of the next page, [`line` / `block`: rewrite only part of a file](edits.md).
