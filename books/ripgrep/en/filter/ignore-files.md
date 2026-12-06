# `.gitignore` / `.ignore` / `.rgignore`: ignore file precedence

`rg` collects ignore rules from several files written in the `.gitignore` format. The format is the same in every file, and the details of the rules are in `man gitignore`.

| Ignore file | Contents | Option to turn it off |
|---|---|---|
| Global gitignore | The file named by Git's `core.excludesFile`. If it is not set, `$XDG_CONFIG_HOME/git/ignore` | `--no-ignore-global` |
| `.git/info/exclude` | Exclusion rules that apply only to that repository | `--no-ignore-exclude` |
| `.gitignore` | Rules for files that Git does not manage | `--no-ignore-vcs` |
| `.ignore` | Exclusion rules for searching, which tools other than ripgrep also understand | `--no-ignore-dot` |
| `.rgignore` | Exclusion rules that apply only to ripgrep | `--no-ignore-dot` |
| A file passed with `--ignore-file` | Rules added on the command line | `--no-ignore-files` |

`--no-ignore` turns off all the rules at once. However, a file passed with `--ignore-file` is treated as an explicit instruction, so `--no-ignore` does not turn it off. To turn it off, add `--no-ignore-files`.

![The order in which the rules of ignore files stack up. .rgignore takes precedence over .ignore, and .ignore over .gitignore](../images/ignore-layers.svg)

## Precedence

When the rules of several files conflict, the rules of the file with the higher precedence are used. `.ignore` takes precedence over `.gitignore`, and `.rgignore` over `.ignore`. A file passed with `--ignore-file` has lower precedence than the ignore files found in directories.

This mechanism lets you put back into the search, with `.ignore`, a directory that Git does not manage but that you want to search. The `.gitignore` of `acme` ignores `build/`.

```console
$ rg --files | rg build; echo "exit=$?"
exit=1
$ printf '!build/\n' > .ignore
$ rg --files | rg build
build/bundle.js
```

When you write `!build/` in `.ignore`, `!` means "do not ignore", so `build/` is back among the search targets. If you write the same rule in the opposite direction in `.rgignore`, that takes still higher precedence.

```console
$ printf 'build/\n' > .rgignore
$ rg --files | rg build; echo "exit=$?"
exit=1
```

## Ignore files in parent directories

Ignore files are read not only in the directory where the search starts but also in its parent directories. For `.gitignore`, only the parents inside the same Git repository count. `.ignore` and `.rgignore` are also read from parent directories outside the repository.

```console
$ echo '*.md' > ~/.ignore
$ rg --files | rg -c '\.md'; echo "exit=$?"
exit=1
$ rg --no-ignore-parent --files | rg -c '\.md'
3
```

The `*.md` written in the `.ignore` in the home directory also applied to the search of `acme` under it, and three Markdown files dropped out. With `--no-ignore-parent`, `rg` stops reading the ignore files of parent directories.

## Global gitignore and `.git/info/exclude`

`rg` also reads the exclusion rules that you put in the home directory through Git's settings (the global gitignore). If `core.excludesFile` is not set, it looks for `$XDG_CONFIG_HOME/git/ignore`, and if `XDG_CONFIG_HOME` is not set either, it looks for `~/.config/git/ignore`. `.git/info/exclude` is the place for rules that should apply only inside the repository and that you do not want to commit.

```console
$ mkdir -p ~/.config/git
$ echo 'data/' > ~/.config/git/ignore
$ rg --files | rg -c data; echo "exit=$?"
exit=1
$ rg --no-ignore-global --files | rg -c data
6
```

## `--ignore-file`: add rules on the command line

You can write throwaway exclusion rules in a file and pass it with `--ignore-file`. The rules are interpreted as paths relative to the directory where you ran the command.

```console
$ printf 'web/\n' > my.ignore
$ rg --ignore-file my.ignore --files | rg -c web; echo "exit=$?"
exit=1
```

## Case sensitivity

By default, the rules in ignore files distinguish uppercase from lowercase. When you use `rg` on a file system that does not distinguish them, such as on Windows or macOS, add `--ignore-file-case-insensitive`. However, it can slow the search down greatly, so it is off by default.
