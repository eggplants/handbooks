# `--color` / `--colors`: set colors

The options about color fall into two groups. `--color` decides whether to use color, and `--colors` decides which colors to use.

## `--color`: whether to use color

| Value | Meaning |
|---|---|
| `auto` | Use color only when the output goes to a terminal (the default) |
| `never` | Do not use color |
| `always` | Use color regardless of where the output goes |
| `ansi` | The same as `always`, but it also prints ANSI escape sequences on the Windows console |

Even with `auto`, and even when the output is a terminal, no color is used in the following cases: when the environment variable `TERM` is unset or is `dumb`, when the environment variable `NO_COLOR` is set (whatever its value), and when you specify an option that does not need color, such as `--vimgrep` or `--json`. If you want to send colored output to the end of a pipe, use `always`.

```console
$ rg --color=always -n TODO README.md | cat -v
^[[0m^[[32m15^[[0m:^[[0m^[[1m^[[31mTODO^[[0m: document the server mode.
```

`cat -v` shows the invisible escape sequences as `^[`. By default, paths are magenta, line numbers are green, and the matched part is bold red.

## `--colors`: color settings

`--colors` takes the form `TYPE:ATTRIBUTE:VALUE`. You can give it any number of times, and the settings are applied in the order given.

| Item | Values |
|---|---|
| Type | `path` (paths), `line` (line numbers), `column` (columns), `match` (matched parts), `highlight` (the unmatched parts of a matching line) |
| Attribute | `fg` (text color), `bg` (background color), `style` (decoration) |
| Color | `red`, `blue`, `green`, `cyan`, `magenta`, `yellow`, `white`, `black` |
| Style | `bold`, `nobold`, `intense`, `nointense`, `underline`, `nounderline`, `italic`, `noitalic` |

Besides by name, a color can be given as a number from 0 to 255 (256 colors) or as three numbers `R,G,B` (true color). The numbers can be decimal or hexadecimal starting with `0x`.

If you write `TYPE:none`, all the colors and styles of that type are cleared. Specify `none` first when you do not want your settings layered on top of the default styles.

```console
$ rg --color=always --colors 'match:none' --colors 'match:fg:magenta' --colors 'match:style:underline' TODO README.md | cat -v
^[[0m^[[4m^[[35mTODO^[[0m: document the server mode.
$ rg --color=always --colors 'match:bg:0x33,0x66,0xff' TODO README.md | cat -v
^[[0m^[[1m^[[31m^[[48;2;51;102;255mTODO^[[0m: document the server mode.
```

Specifying a type that does not exist causes an error.

```console
$ rg --colors 'foo:bar' TODO README.md; echo "exit=$?"
rg: error parsing flag --colors: unrecognized output type 'foo'. Choose from: path, line, column, match, highlight.
exit=2
```

Rather than specifying colors every time, it is better to write them in a configuration file ([`RIPGREP_CONFIG_PATH`: load a configuration file](../config/rc-file.md)).

## `highlight`: emphasize the part that did not match

`highlight` is the color of the parts of a matching line that did not match. Use it when you want to tell matching lines apart from the surrounding lines and from the lines that `--passthru` prints.

```console
$ rg --colors 'highlight:bg:yellow' --colors 'highlight:fg:black' -C 1 TODO
```
