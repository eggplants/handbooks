# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What `sed` is](intro/what-is-sed.md)
  - [Operating environment](intro/environment.md)
  - [Installing `sed`](intro/install.md)
- [Basic usage](basics/README.md)
  - [`s`: substitute strings](basics/substitute.md)
  - [`-n` / `p`: print only the lines you need](basics/print.md)
  - [`-i`: edit files in place](basics/in-place.md)

## Part 2: Usage

- [How scripts run: the pattern space and the cycle](cycle/README.md)
  - [Commands run from top to bottom](cycle/order.md)
- [Addresses: choose the lines to process](address/README.md)
  - [Line numbers and `$`](address/number.md)
  - [`/regexp/`: lines that match a pattern](address/regexp.md)
  - [Ranges](address/range.md)
  - [`!`: invert the condition](address/negate.md)
- [`s`: substitution](subst/README.md)
  - [`&` / `\1`: use the matched string in the replacement](subst/replacement.md)
  - [Flags: change the scope and behavior of a substitution](subst/flags.md)
  - [`\U` / `\L` / `\u` / `\l` / `\E`: change letter case](subst/case.md)
- [Regular expressions](regex/README.md)
  - [BRE and ERE syntax](regex/bre-ere.md)
  - [Character classes and GNU extensions](regex/classes.md)
  - [Japanese text and character encodings](regex/multibyte.md)
- [Commands for working with lines](commands/README.md)
  - [`a` / `i` / `c`: add and replace lines](commands/ins.md)
  - [`y`: replace characters one-to-one](commands/translate.md)
  - [`r` / `R` / `w` / `W`: read and write files](commands/files.md)
  - [`q` / `Q`: quit early](commands/quit.md)
  - [`=` / `l` / `F`: inspect line numbers and invisible characters](commands/inspect.md)
- [Hold space and multiple lines](hold/README.md)
  - [`h` / `H` / `g` / `G` / `x`: use the hold space](hold/hold-space.md)
  - [`n` / `N` / `D` / `P`: work with multiple lines](hold/multiline.md)
  - [`b` / `t` / `T`: labels and branching](hold/branch.md)
- [Input, output, and options](io/README.md)
  - [`-s`: process each file separately](io/separate.md)
  - [`-z`: process NUL-separated data](io/null-data.md)
  - [`-u`: stream output without waiting](io/unbuffered.md)
  - [`--posix` / `--sandbox`: restrict behavior](io/modes.md)
  - [Exit status](io/exit-status.md)
- [Writing scripts](script/README.md)
  - [`-f`: write a script in a file](script/file.md)
  - [Shell variables and quoting](script/shell.md)

## Part 3: Recipes

- [Recipes](recipes/README.md)
  - [Change values in a configuration file](recipes/config.md)
  - [Extract what you need from a log](recipes/log.md)
  - [Join continuation lines into one line](recipes/join.md)
  - [Extract and replace the text between markers](recipes/block.md)
  - [Tidy up whitespace and blank lines](recipes/cleanup.md)
  - [Rewrite multiple files at once](recipes/bulk.md)

## Appendix

- [Option reference](appendix/options.md)
- [Command reference](appendix/commands.md)
- [Differences from POSIX and BSD `sed`](appendix/portability.md)
