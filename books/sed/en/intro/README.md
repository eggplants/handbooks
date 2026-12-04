# Overview

`cat access.log` prints the contents of a file as they are. `grep 404 access.log` prints only the lines that contain 404. Both commands read input and produce output, and when you connect them with a pipe, the output of one becomes the input of the next. In this flow, sed takes the job of rewriting lines.

![Input passes through sed one line at a time, where the rule is applied, and becomes output.](../images/stream.svg)

sed reads its input one line at a time, applies the rules you gave it in advance (the script) from top to bottom, and writes the result to standard output. The input file does not change. To change a file, either redirect the result to another file or use the `-i` option.
