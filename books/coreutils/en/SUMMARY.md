# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [What is coreutils?](intro/README.md)
  - [Requirements](intro/environment.md)
  - [Installing coreutils](intro/install.md)
- [Basic usage](basics/README.md)
  - [`ls` / `cat` / `head` / `tail`: view files](basics/look.md)
  - [`cp` / `mv` / `rm` / `mkdir`: manage files](basics/move.md)
  - [`sort` / `uniq` / `cut` / `wc`: chain commands with pipes](basics/pipe.md)
- [Common conventions](common/README.md)
  - [`--` / `-` / `--help`: argument parsing](common/args.md)
  - [Exit status](common/exit.md)
  - [Locale and collation order](common/locale.md)
  - [`-h` / `--si` / `--block-size`: size units](common/units.md)
  - [`-H` / `-L` / `-P`: symbolic link handling](common/symlinks.md)

## Part 2: Usage

- [Viewing file contents](view/README.md)
  - [`cat` / `tac` / `nl`: print whole files](view/cat.md)
  - [`head` / `tail`: print the start and end of a file](view/head-tail.md)
  - [`wc` / `od`: count and inspect bytes](view/wc-od.md)
- [Sorting and duplicates](order/README.md)
  - [`sort`: sort lines](order/sort.md)
  - [`uniq` / `comm` / `join`: duplicates and matching](order/uniq-comm.md)
- [Extracting and reshaping](shape/README.md)
  - [`cut` / `paste` / `tr`: work with columns and characters](shape/cut-paste-tr.md)
  - [`fold` / `fmt` / `split` / `csplit`: wrap and split](shape/fold-split.md)
- [Working with files](files/README.md)
  - [`cp` / `mv` / `rm`: copy, move, remove](files/cp-mv-rm.md)
  - [`ln`: create links](files/ln.md)
  - [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase](files/mkdir-mktemp.md)
- [Listings and attributes](attrs/README.md)
  - [`ls`: list directory contents](attrs/ls.md)
  - [`stat` / `touch`: inspect in detail, change timestamps](attrs/stat-touch.md)
  - [`chmod` / `chown` / `chgrp`: change permissions and ownership](attrs/chmod-chown.md)
- [System status](system/README.md)
  - [`df` / `du`: free space and disk usage](system/df-du.md)
  - [`id` / `uname` / `nproc` / `who`: user and machine information](system/id-uname.md)
- [Script building blocks](script/README.md)
  - [`test` / `expr`: evaluate conditions, calculate](script/test-expr.md)
  - [`printf` / `echo` / `seq` / `shuf`: generate output](script/printf-seq.md)
  - [`date`: work with dates and times](script/date.md)
  - [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution](script/timeout-env.md)
- [Hashing and encoding](hash/README.md)
  - [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](hash/checksum-base64.md)

## Part 3: Recipes

- [Recipes](recipes/README.md)
  - [Tally the top entries in an access log](recipes/log-top.md)
  - [Updates that stay intact if interrupted](recipes/safe-tmp.md)
  - [Record a directory's contents and compare them later](recipes/manifest.md)

## Appendix

- [Differences from uutils](appendix/uutils.md)
- [Command index](appendix/commands.md)
- [Environment variables](appendix/env.md)
