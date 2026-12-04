# Commands run from top to bottom

When a script has several commands, sed runs them for each line in the order they are written. The result of rewriting by one command becomes the input of the next.

```console
$ echo 'cat' | sed 's/cat/dog/;s/dog/bird/'
bird
$ echo 'cat' | sed 's/dog/bird/;s/cat/dog/'
dog
```

In the first example, `cat` became `dog`, and then `dog` became `bird`. In the second example, with the order swapped, `dog` is not found, and `cat` becomes `dog`.

## Separate commands with `;`, `-e`, or a newline

Separate commands with `;` or a newline. Giving `-e` several times works the same way.

```console
$ echo 'cat' | sed -e 's/cat/dog/' -e 's/dog/bird/'
bird
$ echo 'cat' | sed 's/cat/dog/
s/dog/bird/'
bird
```

## `d` and `D` skip the remaining commands and go to the next cycle

`d` deletes the pattern space and ends the cycle there. The commands after it do not run.

```console
$ sed -e '/banana/d' -e 's/a/A/' fruits.txt | head -3
Apple
cherry
dAte
```

The `banana` line was deleted, so the second `s` did not run on it. `apple` was changed to `Apple`, and `date` to `dAte`.

## Watch a script run

When you lose track of what is happening, add `--debug`. It prints the script as sed has normalized it internally, and how the pattern space changes in each cycle.

```console
$ echo 'hello' | sed --debug 's/l/L/g;/x/d'
SED PROGRAM:
  s/l/L/g
  /x/ d
INPUT:   'STDIN' line 1
PATTERN: hello
COMMAND: s/l/L/g
MATCHED REGEX REGISTERS
  regex[0] = 2-3 'l'
PATTERN: heLLo
COMMAND: /x/ d
END-OF-CYCLE:
heLLo
```

`SED PROGRAM:` at the top is the script as sed interpreted it. `/x/d` has been normalized to `/x/ d`, with the address and the command separated. `INPUT:` shows which line was read, `PATTERN:` shows the pattern space at that point, and `COMMAND:` shows the command about to run. After the final `END-OF-CYCLE:`, the result of autoprint appears. When `s` matches, `MATCHED REGEX REGISTERS` shows the matched range (`2-3` runs from byte position 2, counting from 0, up to just before position 3, so it is the `l` at the third character) and the matched string.

`END-OF-CYCLE:` follows `COMMAND: /x/ d` because the pattern space contains no `x`, so `d` did not run.
