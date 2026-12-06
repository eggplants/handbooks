# When `rg` is a different command

You run `rg`, but ripgrep does not start. A shell alias or another command with the same name may have taken over `rg`. The Rails plugin of Oh My Zsh, a framework for Zsh, sets `rg` as an alias for `rails generate`.

First, check what `rg` points to with `type -a rg` or `which rg`.

## Avoid the alias temporarily

To call ripgrep's `rg` while ignoring the alias, write `command rg`, or put a backslash before `rg`.

```console
$ printf 'shopt -s expand_aliases\nalias rg="echo not-ripgrep"\nrg TODO\ncommand rg --version | head -1\n\\rg --version | head -1\n' > alias-test.sh
$ bash alias-test.sh
not-ripgrep TODO
ripgrep 16.0.0 (rev 669cb4c755)
ripgrep 16.0.0 (rev 669cb4c755)
```

`rg TODO` ran the alias, but `command rg` and `\rg` ran ripgrep. You can also call it by its full path, such as `/usr/local/bin/rg`.

## Remove the alias permanently

If you write `unalias rg` at the end of your shell's configuration file, the alias is removed. If the Rails plugin of Oh My Zsh is the cause, remove it from `plugins`.

You can also create an alias under a different name. Give ripgrep a name that does not collide.

```sh
alias ripgrep='command rg'
```

## Use the configuration file rather than a personal alias

When you want to add options to `rg` every time, a configuration file is a better fit than an alias. This is because an alias does not take effect for an `rg` called from scripts or other programs ([Configuration file](../config/README.md)).
