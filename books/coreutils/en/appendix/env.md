# Environment variables

This page summarizes the environment variables listed in the GNU coreutils 9.12 documentation (`doc/coreutils.texi`), focusing on those whose behavior was checked for this book.

| Variable | Description | Related page |
|---|---|---|
| `LC_ALL`, `LC_COLLATE`, `LC_CTYPE`, `LANG` | Locale. Determines sorting and character handling. `LC_ALL` has the highest priority | [Locale and collation order](../common/locale.md) |
| `TZ` | Time zone. Affects the output of `date`, `ls -l`, and `stat` | [`date`: work with dates and times](../script/date.md) |
| `POSIXLY_CORRECT` | Follow POSIX strictly. Changes how options are parsed and the units of `df` and `du` | [`--` / `-` / `--help`: argument parsing](../common/args.md) |
| `_POSIX2_VERSION` | Specifies the POSIX version to conform to | "Standards conformance" in the documentation |
| `BLOCK_SIZE`, `BLOCKSIZE` | Default unit for size display | [`-h` / `--si` / `--block-size`: size units](../common/units.md) |
| `DF_BLOCK_SIZE`, `DU_BLOCK_SIZE`, `LS_BLOCK_SIZE` | Default unit for size display in `df`, `du`, and `ls` | Same as above |
| `LS_COLORS` | Colors used by `ls --color`. `dircolors` generates the default value | [`ls`: list directory contents](../attrs/ls.md) |
| `TIME_STYLE` | Default time format of `ls -l` | Same as above |
| `QUOTING_STYLE` | Default way `ls` quotes names | Same as above |
| `TMPDIR` | Where `mktemp -t` and `sort` put temporary files | [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase](../files/mkdir-mktemp.md) |
| `OMP_NUM_THREADS`, `OMP_THREAD_LIMIT` | Affect the value returned by `nproc` | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `VERSION_CONTROL`, `SIMPLE_BACKUP_SUFFIX` | Backup method and suffix used by `cp -b` and similar options | [`cp` / `mv` / `rm`: copy, move, remove](../files/cp-mv-rm.md) |
| `COLUMNS`, `TABSIZE` | Width of the columns of `ls`, and the tab width | |
| `TERM`, `COLORTERM` | Used to decide whether `ls --color` adds colors | [`ls`: list directory contents](../attrs/ls.md) |
| `PATH` | Where executables are searched for. Determines the order when several implementations are installed | [Installing coreutils](../intro/install.md) |
