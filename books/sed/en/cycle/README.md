# How scripts run: the pattern space and the cycle

`sed 's/a/b/' file` does not read the whole file before substituting. It works by repetition: read one line, apply the script and print the result, then read the next line. One pass through this repetition is called a "cycle".

![The loop: read one line, run the script from top to bottom, print the pattern space, and move on to the next line.](../images/cycle.svg)

One cycle has four stages.

1. Read one line from the input and put it in a working buffer called the "pattern space" (the trailing newline is removed).
2. Run the commands of the script on the pattern space, in the order they are written.
3. At the end of the cycle, print the contents of the pattern space followed by a newline. With `-n`, nothing is printed.
4. If input remains, go back to step 1.

Commands rewrite the pattern space, not the input file. The `s` command also replaces a string inside the pattern space. `p` prints the pattern space without waiting for the end of the cycle. `d` deletes the pattern space and starts the next cycle.

Besides the pattern space, there is another buffer called the "hold space". The hold space persists across cycles, so you can use it to store lines. The chapter [Hold space and multiple lines](../hold/README.md) explains how to use it.

## `-n` and autoprint

`sed 's/a/b/' file` prints every line because of the autoprint at the end of the cycle, so lines that were not rewritten remain in the output. With `-n`, autoprint stops, and only the lines printed by `p` remain. In the example below, `p` with `-n` prints each line once, and `p` without it prints each line twice.

```console
$ sed -n 'p' hello.txt
hello world
hello sed
goodbye world
$ sed 'p' hello.txt
hello world
hello world
hello sed
hello sed
goodbye world
goodbye world
```

Thanks to autoprint, a sed script only has to say what to change. Conversely, `d`, which does not print the line, works as the command that removes it.
