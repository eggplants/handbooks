# Hold space and multiple lines

Because sed processes one line at a time, jobs that cross lines, such as "compare with the previous line", "reverse the file", or "join several lines into one", cannot be written as they are. Two things make them possible: a second buffer, the "hold space", and commands that put several lines into the pattern space.

![Between the two buffers, the pattern space and the hold space, h and g, H and G, and x pass data back and forth.](../images/hold-space.svg)

The hold space starts out empty, and its contents are not lost when a cycle ends. The pattern space is replaced by a new line in every cycle, so when you want to accumulate lines, you set them aside in the hold space. Five commands exchange data between the two buffers.

| Command | Effect |
|---|---|
| `h` | Copy the pattern space over the hold space |
| `H` | Append the pattern space to the end of the hold space, with a newline in between |
| `g` | Copy the hold space over the pattern space |
| `G` | Append the hold space to the end of the pattern space, with a newline in between |
| `x` | Swap the contents of the pattern space and the hold space |

To put several lines in the pattern space, use `N` (read the next line and append it, with a newline in between). `D` and `P` delete or print only the first line of a multi-line pattern space.

Add the flow-control commands (`b`, `t`, `T`), and you can write loops in sed as well.
