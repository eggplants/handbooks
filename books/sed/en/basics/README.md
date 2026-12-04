# Basic usage

A sed command line has three parts.

![A sed command line consists of three parts: options, a script, and input files.](../images/command-line.svg)

The first part, such as `-n`, holds the options, which switch sed's behavior. The part in quotes, such as `'2p'`, is the script, which says what to do with which lines. The names of the input files come last. If you leave out the file names, sed reads standard input. When you use neither `-e` nor `-f`, the first argument that is not an option is the script.

To keep the shell from interpreting the script, you usually put it in single quotes (`'`). This stops the shell from expanding `$`, `\`, or `*` in the script before sed sees them.

Three operations cover most everyday work.

- Replace strings.
- Extract only the lines you need.
- Rewrite files directly.
