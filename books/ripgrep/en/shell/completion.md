# `--generate`: generate completions and man pages

`rg` can print shell completion scripts and a man page. Pass the kind of thing to generate to `--generate`.

| Kind | Meaning |
|---|---|
| `man` | The man page |
| `complete-bash` | Completion for Bash |
| `complete-zsh` | Completion for Zsh |
| `complete-fish` | Completion for Fish |
| `complete-powershell` | Completion for PowerShell |
| `complete-nushell` | Completion for Nushell |

```console
$ rg --generate complete-bash | head -4
_rg() {
  local i cur prev opts cmds
  COMPREPLY=()
  cur="${COMP_WORDS[COMP_CWORD]}"
$ rg --generate foo; echo "exit=$?"
rg: error parsing flag --generate: choice 'foo' is unrecognized
exit=2
```

The sections below show how to install them for Bash, Zsh, and Fish. For PowerShell and Nushell, save the output to a file and load it from the configuration of each shell. The archives of the GitHub releases also include these files ([Installing `rg`](../intro/install.md)).

## Bash

```sh
dir="${XDG_CONFIG_HOME:-$HOME/.config}/bash_completion"
mkdir -p "$dir"
rg --generate complete-bash > "$dir/rg.bash"
```

## Zsh

Put a file named `_rg` in a directory on your `fpath`.

```sh
dir="$HOME/.zsh-complete"
mkdir -p "$dir"
rg --generate complete-zsh > "$dir/_rg"
```

In `~/.zshrc`, write a line that adds that directory to `fpath`.

```sh
fpath=($HOME/.zsh-complete $fpath)
```

## Fish

```sh
dir="${XDG_CONFIG_HOME:-$HOME/.config}/fish/completions"
mkdir -p "$dir"
rg --generate complete-fish > "$dir/rg.fish"
```

## The man page

If you installed with a package manager, you can read it with `man rg`. If it is not installed, you can pass the man page that `rg` generates directly to `man`.

```console
$ rg --generate man | head -3
.TH RG 1 2026-11-22 "16.0.0 (rev 669cb4c755)" "User Commands"
.
.
```

```console
$ mkdir -p man/man1
$ rg --generate man > man/man1/rg.1
$ MANPATH="$PWD/man" man rg
```

The description of each option in the man page is the same as the output of `rg --help`. A one-line summary of each option is shown with `rg -h`.
