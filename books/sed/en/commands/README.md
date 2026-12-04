# Commands for working with lines

So far, you have used `s`, `p`, and `d`. The commands of sed fall into the following groups by role.

![The sed commands are divided into eight roles: printing and deleting, adding and replacing lines, reading and writing files, quitting, displaying information, multiple lines and working buffers, flow control, and other commands.](../images/commands.svg)

| Role | Commands |
|---|---|
| Printing and deleting | `p`, `P`, `d`, `D` |
| Adding and replacing lines | `a`, `i`, `c`, `y`, `s` |
| Reading and writing files | `r`, `R`, `w`, `W` |
| Quitting | `q`, `Q` |
| Displaying information | `=`, `l`, `F` |
| Multiple lines and working buffers | `n`, `N`, `h`, `H`, `g`, `G`, `x` |
| Flow control | `b`, `t`, `T`, `:label`, `{ }` |
| Other | `e`, `z`, `#` |

`p`, `d`, and `s` were covered earlier. The chapter [Hold space and multiple lines](../hold/README.md) covers `n`, `N`, `D`, and `P`, the hold space commands, and branching.

## Where a command ends

A command ends at a newline or a `;`. However, commands that take a string, such as `a`, `i`, `c`, `r`, `R`, `w`, `W`, and `e`, take everything up to the end of the line as their argument, so you cannot end them with `;` or `}`.

```console
$ seq 3 | sed -n '2{p;p}'
2
2
$ seq 3 | sed '2a hello; world'
1
2
hello; world
3
```

In the second example, `a` takes the whole of `hello; world` as the string to add.
