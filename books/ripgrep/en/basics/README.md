# Basic usage

`rg` has only one basic form: `rg [OPTIONS] PATTERN [PATH ...]`. The pattern is required. If you omit the path, it searches the current directory and everything below it. You can put options before or after the pattern and the paths.

![The arguments of rg: options, a pattern, and paths. If you omit the path, rg searches the current directory and below](../images/command-anatomy.svg)

For everyday searching, you add a few options to this form. Many options fall into one of three groups: those that change how you search (the chapter on patterns), those that narrow what gets searched (the chapter on filtering), and those that change how results are shown (the chapter on output).
