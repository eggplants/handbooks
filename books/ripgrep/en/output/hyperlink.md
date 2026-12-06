# `--hyperlink-format`: turn paths into hyperlinks

You want to click a path in the results and open it in an editor. If your terminal supports the escape sequence called OSC 8, `rg` can turn the paths it prints into links. Pass the format of the link to `--hyperlink-format`.

By default, no links are added. The format uses variables that build the link target.

| Variable | Meaning |
|---|---|
| `{path}` | The absolute path of the file that matched |
| `{host}` | The host name |
| `{line}` | The line number (1 if there is none) |
| `{column}` | The column number (1 if there is none) |
| `{wslprefix}` | A prefix that contains the name of the WSL distribution |

There are aliases for the formats of commonly used editors.

| Alias | Meaning |
|---|---|
| `default`, `file` | A `file://` link |
| `kitty` | A `file://` link with a line number |
| `vscode`, `vscode-insiders`, `vscodium` | A `vscode://` link, for the VS Code family |
| `cursor`, `zed` | Links for Cursor and Zed |
| `macvim`, `textmate`, `grep+` | Links for MacVim, TextMate, and grep+ |
| `none` | Do not add a link |

```console
$ rg --hyperlink-format=vscode --color=always -n --column -H TODO README.md | cat -v
^[]8;;vscode://file/home/alice/acme/README.md:15:1^[\^[[0m^[[35mREADME.md^[[0m:^[[0m^[[32m15^[[0m:^[[0m1^[[0m^[]8;;^[\:^[[0m^[[1m^[[31mTODO^[[0m: document the server mode.
```

The part that starts with `^[]8;;` is the escape sequence that represents the link. The link target is `vscode://file/home/alice/acme/README.md:15:1`.

## When links are added

Links are added only when color is enabled and the output contains paths. If you specify just one file, as in `rg PATTERN file`, no path is printed, so no link is added either. Print the path with `-H`. At the end of a pipe, or with `NO_COLOR` set, the link disappears along with the color.

## `--hostname-bin`: decide the host name

By default, `{host}` is the host name of the system. If you pass a command that prints a host name to `--hostname-bin`, `rg` uses its output.

```console
$ rg --hyperlink-format='file://{host}{path}#{line}' --hostname-bin ./hostname.sh --color=always -n -H TODO README.md | cat -v
^[]8;;file://example.com/home/alice/acme/README.md#15^[\^[[0m^[[35mREADME.md^[[0m:^[[0m^[[32m15^[[0m^[]8;;^[\:^[[0m^[[1m^[[31mTODO^[[0m: document the server mode.
```
