# Command reference

| Command | Description | GNU extension |
|---|---|---|
| `{ }` | Group commands into a block | |
| `=` | Print the line number | |
| `a text` | Add a string after the line | One-line form |
| `b [label]` | Branch to the label. If omitted, branch to the end of the script | |
| `c text` | Replace the line with a string | One-line form |
| `d` | Delete the pattern space and go to the next cycle | |
| `D` | Delete up to the first newline. If there is no newline, same as `d` | |
| `e [command]` | Run a command. Without an argument, run the pattern space | The command itself |
| `F` | Print the name of the input file | The command itself |
| `g` | Copy the hold space to the pattern space | |
| `G` | Append the hold space to the pattern space | |
| `h` | Copy the pattern space to the hold space | |
| `H` | Append the pattern space to the hold space | |
| `i text` | Insert a string before the line | One-line form |
| `l [n]` | Print invisible characters in a visible form | |
| `n` | Read the next line into the pattern space | |
| `N` | Append the next line to the pattern space | |
| `p` | Print the pattern space | |
| `P` | Print up to the first newline | |
| `q [code]` | Print and quit | Exit status |
| `Q [code]` | Quit without printing | The command itself |
| `r file` | Print the contents of the file after the line | |
| `R file` | Print one line from the file after the line | The command itself |
| `s/re/repl/flags` | Substitute | Flags `I`, `M`, and `e`, and `\U` and so on |
| `t [label]` | Branch if a substitution has succeeded | |
| `T [label]` | Branch if no substitution has succeeded | The command itself |
| `v [version]` | Fail with an error if sed is older than the version | The command itself |
| `w file` | Write the pattern space to a file | |
| `W file` | Write up to the first newline to a file | The command itself |
| `x` | Swap the pattern space and the hold space | |
| `y/src/dst/` | Replace characters one-to-one | |
| `z` | Empty the pattern space | The command itself |
| `# comment` | Comment | |
| `:label` | Define a label | |

Without a version, `v` does nothing. If the version is newer than the current sed, it exits with an error.

```console
$ echo x | sed 'v 4.2'
x
$ echo x | sed 'v 9.0'
sed: -e expression #1, char 5: expected newer version of sed
```
