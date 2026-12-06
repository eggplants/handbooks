# `RIPGREP_CONFIG_PATH`: load a configuration file

You can put the configuration file anywhere. Put it at a place you choose, such as `~/.config/ripgrep/rc` or `~/.ripgreprc`, and set that path in `RIPGREP_CONFIG_PATH`. If you write that in the startup file of your shell (`~/.bashrc` or `~/.zshrc`), the file is loaded every time.

```sh
# Put this in ~/.bashrc or ~/.zshrc
export RIPGREP_CONFIG_PATH="$HOME/.config/ripgrep/rc"
```

## Syntax

The configuration file has two rules.

1. Each line becomes one argument of the command line (leading and trailing whitespace is removed).
2. Blank lines and lines that start with `#` (there may be whitespace before the `#`) are ignored.

```console
$ mkdir -p ~/.config/ripgrep
$ printf '# Distinguish case only when the pattern has an uppercase letter\n--smart-case\n\n# Omit long lines at 20 bytes\n--max-columns=20\n\n# Do not search inside .git\n--glob=!.git/*\n' > ~/.config/ripgrep/rc
$ cat ~/.config/ripgrep/rc
# Distinguish case only when the pattern has an uppercase letter
--smart-case

# Omit long lines at 20 bytes
--max-columns=20

# Do not search inside .git
--glob=!.git/*
```

Quotes and backslash escapes cannot be used. The content of a line is passed to `rg` as one argument as it is. So even characters that the shell treats specially, as in `--glob=!.git/*`, are written without quotes.

## Options with values

An option that takes a value is joined with `=`, or the option and its value are written on separate lines.

```text
--max-columns=150
--type-add
web:*.{html,css,js}
```

The second form splits `--type-add` and `web:*.{html,css,js}` over two lines. **You cannot write an option and its value on the same line joined by a space.** The whole line is treated as one argument, so `rg` looks for an option named `--max-columns 150` and fails with an error.

```console
$ printf -- '--max-columns 150\n' > bad.rc
$ RIPGREP_CONFIG_PATH=bad.rc rg TODO README.md; echo "exit=$?"
rg: unrecognized flag --max-columns 150

similar flags that are available: --max-columns, --max-columns-preview
exit=2
```

## Checking that it was loaded

You can check whether the configuration file was read with `--debug`.

```console
$ RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc rg --debug TODO README.md 2>&1 | rg -o 'arguments loaded.*'
arguments loaded from config file: ["--smart-case", "--max-columns=20", "--glob=!.git/*"]
```

If `RIPGREP_CONFIG_PATH` is unset or empty, no configuration file is read. If the file that the path points to does not exist, `rg` prints an error message and continues the search without the settings.

```console
$ RIPGREP_CONFIG_PATH=$HOME/missing rg TODO README.md; echo "exit=$?"
rg: failed to read the file specified in RIPGREP_CONFIG_PATH: /home/alice/missing: No such file or directory (os error 2)
15:TODO: document the server mode.
exit=0
```

## What to put in the configuration and what not to

Write in the configuration file the options you want every time. `--smart-case`, `--max-columns`, `--colors` ([`--color` / `--colors`: set colors](../output/color.md)), and `--type-add` ([`--type-add` / `--type-clear`: define file types](../filter/type-define.md)) are good examples.

Do not write a pattern or paths. The contents of the configuration file are added before the command line, so if you write a pattern, it becomes the pattern of every search.

**If you write `--hidden` in the configuration file, the inside of `.git` is searched too.** When you write a setting that makes hidden files targets, add `--glob=!.git/*`.

```console
$ printf -- '--hidden\n--glob=!.git/*\n' > hidden.rc
$ RIPGREP_CONFIG_PATH=hidden.rc rg --files | rg '^\.'
.github/workflows/ci.yml
.gitignore
```
