# Join continuation lines into one line

A long line in a Makefile or a configuration file continues onto the next line with a backslash at the end of the line. You want to join these continuation lines into one line.

```console
$ cat build.mk
CFLAGS = -O2 \
  -Wall \
  -g
LDFLAGS = -lm
$ sed -e ':a' -e '/\\$/N; s/\\\n//; ta' build.mk
CFLAGS = -O2   -Wall   -g
LDFLAGS = -lm
```

`:a` is a label. When the line ends with `\` (`/\\$/`), `N` appends the next line, and the `\` and the newline are removed (`s/\\\n//`). If the removal succeeded (`ta`), the script goes back to label `a` and checks the end of the line again.

The whitespace at the start of the following line remains. To remove it too, change the substitution to `s/\\\n *//`.

```console
$ sed -e ':a' -e '/\\$/N; s/\\\n *//; ta' build.mk
CFLAGS = -O2 -Wall -g
LDFLAGS = -lm
```

## Join all lines with commas

If you want to join every line of the file into one line, rather than continuation lines, `-z` is the shortest way.

```console
$ sed -z 's/\n/,/g;s/,$/\n/' fruits.txt
apple,banana,cherry,date,elderberry,fig,grape
```

The final `s/,$/\n/` turned the comma at the end of the file back into a newline.

## Join every two lines into one

Append the next line with `N` and replace the newline.

```console
$ sed 'N;s/\n/ /' hello.txt
hello world hello sed
goodbye world
```

When the number of lines is odd, the last line is printed at the position of `N` and sed ends ([`n` / `N` / `D` / `P`: work with multiple lines](../hold/multiline.md)).
