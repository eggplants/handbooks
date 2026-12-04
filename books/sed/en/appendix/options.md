# Option reference

These are the options available in `sed OPTION... [SCRIPT] [INPUT-FILE...]`, in alphabetical order.

| Option | Description |
|---|---|
| `-b`, `--binary` | Open the input in binary mode. It has an effect only on operating systems that distinguish line endings (such as Windows) |
| `--debug` | Print the script in normalized form and annotate its execution |
| `-E`, `-r`, `--regexp-extended` | Use extended regular expressions. Prefer `-E` for portability |
| `-e SCRIPT`, `--expression=SCRIPT` | Add the script |
| `-f FILE`, `--file=FILE` | Read the script from a file |
| `--follow-symlinks` | With `-i`, rewrite the target of a symbolic link |
| `--help` | Print usage and exit |
| `-i[SUFFIX]`, `--in-place[=SUFFIX]` | Rewrite files. If a suffix is given, keep a backup |
| `-l N`, `--line-length=N` | The wrap length of `l`. 0 means no wrapping |
| `-n`, `--quiet`, `--silent` | Turn off autoprint |
| `--posix` | Disable GNU extensions |
| `--sandbox` | Reject `e`, `r`, and `w` |
| `-s`, `--separate` | Treat files separately |
| `-u`, `--unbuffered` | Reduce input and output buffering |
| `--version` | Print the version and exit |
| `-z`, `--null-data`, `--zero-terminated` | Use NUL as the line separator |

The following pages give more detail.

- `-n`: [How scripts run: the pattern space and the cycle](../cycle/README.md)
- `-e`, `-f`: [Writing scripts](../script/README.md)
- `-i`, `--follow-symlinks`: [`-i`: edit files in place](../basics/in-place.md)
- `-E`: [Regular expressions](../regex/README.md)
- `-s`: [`-s`: process each file separately](../io/separate.md)
- `-z`: [`-z`: process NUL-separated data](../io/null-data.md)
- `-u`: [`-u`: stream output without waiting](../io/unbuffered.md)
- `--posix`, `--sandbox`: [`--posix` / `--sandbox`: restrict behavior](../io/modes.md)
- `--debug`: [Commands run from top to bottom](../cycle/order.md)
- `-l`: [`=` / `l` / `F`: inspect line numbers and invisible characters](../commands/inspect.md)

When you use neither `-e` nor `-f` to pass the script, the first argument that is not an option is the script. The remaining arguments are the input files. The file name `-` refers to standard input.

## Environment variables

| Variable | Description |
|---|---|
| `POSIXLY_CORRECT` | When set, only the GNU behavior that conflicts with POSIX follows POSIX |
| `COLS` | The default wrap length of `l`. Lines wrap one character short of `COLS` (29 characters for `COLS=30`) |
| `LC_ALL`, `LC_CTYPE`, `LANG` | Character encoding and message language. In a UTF-8 locale, one Japanese character is treated as one character |

## Exit status

See [Exit status](../io/exit-status.md).
