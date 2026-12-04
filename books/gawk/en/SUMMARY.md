# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What `gawk` is](intro/what.md)
  - [Requirements](intro/requirements.md)
  - [Installing `gawk`](intro/install.md)
- [Basic usage](basics/README.md)
  - [Patterns and actions: process only the lines that match](basics/pattern-action.md)
  - [Records and fields: work with lines and columns through `$1` and `NF`](basics/fields.md)
  - [`BEGIN` / `END`: the first step in summarizing](basics/summary.md)

## Part 2: Using gawk

- [Passing a program to `gawk`](invoke/README.md)
  - [`-f` / `-v` / `-F`: pass a program, variables, and a separator](invoke/options.md)
  - [Shebang and `ARGV`: write a script that takes arguments](invoke/script.md)
- [Input: records and fields](input/README.md)
  - [`RS` / `FS`: change the record and field separators](input/separators.md)
  - [`--csv` / `FPAT` / `FIELDWIDTHS`: read CSV and fixed-width data](input/csv.md)
  - [`getline`: read input from inside the program](input/getline.md)
  - [`BEGINFILE` / `ENDFILE`: run an action for each file](input/files.md)
- [Patterns](pattern/README.md)
  - [Regular expressions: select lines by pattern](pattern/regexp.md)
  - [Range patterns: select from a start line to an end line](pattern/range.md)
- [Variables and expressions](expr/README.md)
  - [Strings and numbers: how types and comparisons work](expr/types.md)
  - [Operators: precedence and concatenation pitfalls](expr/operators.md)
- [Arrays](array/README.md)
  - [Associative arrays: `in` and `delete`](array/basic.md)
  - [`PROCINFO["sorted_in"]` / `asort` / `asorti`: sort](array/sort.md)
  - [Arrays of arrays](array/nested.md)
- [Output](output/README.md)
  - [`print` / `printf`: format the output](output/printf.md)
  - [Redirection and pipes: close them with `close()`](output/redirect.md)
  - [`system()` / `|&`: talk to other commands](output/coprocess.md)
- [Functions](function/README.md)
  - [Built-in functions: strings and time](function/builtin.md)
  - [`match` / `gensub` / `patsplit`: extract the results of a regular expression](function/regexp.md)
  - [User-defined functions and `@include`](function/user.md)
- [`gawk` extensions](ext/README.md)
  - [`-i inplace`: edit files in place](ext/inplace.md)
  - [`@namespace` / `--sandbox`: namespaces and restricted execution](ext/namespace.md)
  - [`--lint` / `--profile` / `--debug`: inspect a program](ext/debug.md)
  - [`-M`: calculate with arbitrary precision](ext/mpfr.md)
  - [`@load`: use extension libraries](ext/load.md)

## Part 3: Recipes

- [Recipes](recipes/README.md)
  - [Summarizing an access log](recipes/log.md)
  - [Summarizing a CSV file](recipes/csv.md)
  - [Removing duplicates, transposing, and matching two files](recipes/text.md)
  - [Combining `gawk` with other commands](recipes/combine.md)

## Appendix

- [Appendix](appendix/README.md)
  - [Built-in variables](appendix/variables.md)
  - [Options](appendix/options.md)
  - [Differences from `mawk` and BusyBox awk](appendix/others.md)
