# Precedence of the configuration file and the command line

The configuration file says `--max-columns=20`, but for the one search you are running now, you want to see the long lines as they are. Override the setting on the command line.

The contents of the configuration file are added before the arguments of the command line. When options with the same meaning overlap, the one written later takes precedence, so what you specify on the command line overrides the configuration file.

```console
$ mkdir -p ~/.config/ripgrep
$ printf -- '--smart-case\n--max-columns=20\n' > ~/.config/ripgrep/rc
$ export RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc; rg todo README.md
15:[Omitted long line with 1 matches]
$ export RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc; rg -M0 todo README.md
15:TODO: document the server mode.
```

In the first command, `--max-columns=20` from the configuration file omitted the long line. In the second, `-M0` (no limit on length) on the command line overrode the setting in the configuration file. In both, `--smart-case` in the configuration file is in effect, so the lowercase `todo` matches the uppercase `TODO`.

## Cancel with the option of the opposite meaning

An option written in the configuration file that turns something on can be canceled from the command line with the option of the opposite meaning.

| Configuration file | Option that cancels it |
|---|---|
| `--smart-case` | `-s`, `-i` |
| `--hidden` | `--no-hidden` |
| `--max-columns=N` | `-M0` |
| `--encoding=X` | `--no-encoding` |

```console
$ printf -- '--smart-case\n' > ~/.config/ripgrep/rc
$ export RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc; rg -s todo README.md; echo "exit=$?"
exit=1
```

`-s` canceled `--smart-case` and distinguished case, so `todo` did not match.

Many options have an opposite option with `--no-` attached. Which option overrides which is written in the description of each option in `rg --help`.

## `--no-config`: do not read the configuration file

With `--no-config`, `rg` does not read the configuration file even if `RIPGREP_CONFIG_PATH` is set. Use it to isolate whether the settings are what is changing the results, or when you want to call an `rg` in a script that is not affected by the user's settings.

```console
$ export RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc; rg --no-config todo README.md; echo "exit=$?"
exit=1
```

`--no-config` exists to guarantee that, even if a future `rg` reads settings in other ways, those are not read either.
