# Environment variables

The environment variables that `rg` reads, grouped by role.

| Environment variable | Meaning | Page that explains it |
|---|---|---|
| `RIPGREP_CONFIG_PATH` | The path of the configuration file. If it is unset or empty, no configuration file is read | [`RIPGREP_CONFIG_PATH`: load a configuration file](../config/rc-file.md) |
| `RIPGREP_THREADS` | The number of threads used for the search. It is used when there is no `-j`. `0` means automatic | [`-j` / `RIPGREP_THREADS`: set the number of threads](../performance/threads.md) |
| `NO_COLOR` | If it is set (whatever its value), `--color=auto` does not add color. Links are not added either | [`--color` / `--colors`: set colors](../output/color.md) |
| `TERM` | If it is unset or `dumb`, `--color=auto` does not add color | [`--color` / `--colors`: set colors](../output/color.md) |
| `PATH` | Where to look for the decompression commands of `-z` and the command of `--pre` | [`-z`: search compressed files](../preprocess/search-zip.md) |
| `HOME`, `XDG_CONFIG_HOME` | The location of the global gitignore and of Git's configuration files | [`.gitignore` / `.ignore` / `.rgignore`: ignore file precedence](../filter/ignore-files.md) |
| `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` | The location of the Git configuration files from which `core.excludesFile` is read | [`.gitignore` / `.ignore` / `.rgignore`: ignore file precedence](../filter/ignore-files.md) |
| `PWD` | Used instead when the current directory cannot be obtained | |
| `WSL_DISTRO_NAME` | Used for `{wslprefix}` of `--hyperlink-format` | [`--hyperlink-format`: turn paths into hyperlinks](../output/hyperlink.md) |

## Locale environment variables are not read

Locale environment variables such as `LANG` and `LC_ALL` do not affect how `rg` behaves. `rg` always searches in UTF-8 and Unicode ([Unicode and searching Japanese text](../pattern/unicode.md)).

## Relationship to the configuration file

`RIPGREP_THREADS` is not used if the configuration file or the command line has `-j` (`--threads`). The other environment variables are read once, when `rg` starts.
