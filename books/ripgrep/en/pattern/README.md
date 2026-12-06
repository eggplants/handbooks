# Patterns

`rg` reads the pattern as a regular expression and applies it to each line of the files that are search targets. The options that change how the pattern is handled each have their own role: add patterns (`-e`, `-f`), do not treat the pattern as a regular expression (`-F`), decide how letter case and word boundaries are handled (`-i`, `-w`), and let a match span multiple lines (`-U`).

There are two engines that interpret regular expressions. The default engine is Rust's regex library, and even in the worst case its running time stays proportional to the length of the input. In exchange, it has no lookahead and no backreferences. When you need either one, switch to the PCRE2 engine with `-P`.

![The default engine has neither lookahead nor backreferences, and PCRE2 has both. You switch with -P as the pattern requires](../images/engines.svg)

Which engine is used depends on `-P` or `--engine`. If you write a lookahead without `-P`, `rg` exits with an error and tells you to use PCRE2 ([Regular expression syntax](regex.md)).
