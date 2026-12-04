# Command index

This page lists the programs named in the GNU coreutils 9.12 `README`, sorted by name. `coreutils` (the single binary) is left out because it is not built by default. The "In this book" column gives the page that covers the command.

| Command | Description | In this book |
|---|---|---|
| `[` | Another name for `test` | [`test` / `expr`: evaluate conditions, calculate](../script/test-expr.md) |
| `arch` | Print the machine architecture (same as `uname -m`) | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `b2sum` | BLAKE2 hash | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `base32` | Encode in Base32 | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `base64` | Encode in Base64 | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `basename` | Extract the last component of a path | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `basenc` | Encode with one of several schemes | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `cat` | Concatenate and print files | [`cat` / `tac` / `nl`: print whole files](../view/cat.md) |
| `chcon` | Change the SELinux security context | Not covered |
| `chgrp` | Change the group | [`chmod` / `chown` / `chgrp`: change permissions and ownership](../attrs/chmod-chown.md) |
| `chmod` | Change permissions | [`chmod` / `chown` / `chgrp`: change permissions and ownership](../attrs/chmod-chown.md) |
| `chown` | Change the owner | [`chmod` / `chown` / `chgrp`: change permissions and ownership](../attrs/chmod-chown.md) |
| `chroot` | Run a command with a different root directory | Not covered |
| `cksum` | Print checksums (CRC and others) | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `comm` | Compare two sorted files | [`uniq` / `comm` / `join`: duplicates and matching](../order/uniq-comm.md) |
| `cp` | Copy | [`cp` / `mv` / `rm`: copy, move, remove](../files/cp-mv-rm.md) |
| `csplit` | Split by content | [`fold` / `fmt` / `split` / `csplit`: wrap and split](../shape/fold-split.md) |
| `cut` | Extract columns | [`cut` / `paste` / `tr`: work with columns and characters](../shape/cut-paste-tr.md) |
| `date` | Print or set the date and time | [`date`: work with dates and times](../script/date.md) |
| `dd` | Copy and convert in blocks | Not covered |
| `df` | Print free space of file systems | [`df` / `du`: free space and disk usage](../system/df-du.md) |
| `dir` | Same as `ls -C -b` | [`ls`: list directory contents](../attrs/ls.md) |
| `dircolors` | Generate `LS_COLORS` | [`ls`: list directory contents](../attrs/ls.md) |
| `dirname` | Extract the directory part of a path | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `du` | Print disk usage | [`df` / `du`: free space and disk usage](../system/df-du.md) |
| `echo` | Print the arguments | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `env` | Run a command in a modified environment | [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution](../script/timeout-env.md) |
| `expand` | Convert tabs to spaces | [`fold` / `fmt` / `split` / `csplit`: wrap and split](../shape/fold-split.md) |
| `expr` | Evaluate expressions | [`test` / `expr`: evaluate conditions, calculate](../script/test-expr.md) |
| `factor` | Factor integers into primes | Not covered |
| `false` | Always fail | [`test` / `expr`: evaluate conditions, calculate](../script/test-expr.md) |
| `fmt` | Reformat paragraphs | [`fold` / `fmt` / `split` / `csplit`: wrap and split](../shape/fold-split.md) |
| `fold` | Wrap lines | [`fold` / `fmt` / `split` / `csplit`: wrap and split](../shape/fold-split.md) |
| `groups` | Print group memberships | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `head` | Print the beginning | [`head` / `tail`: print the start and end of a file](../view/head-tail.md) |
| `hostid` | Print the numeric ID of the host | Not covered |
| `hostname` | Print or set the host name | Not covered |
| `id` | Print user and group IDs | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `install` | Copy and set permissions | [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase](../files/mkdir-mktemp.md) |
| `join` | Join two files on a key | [`uniq` / `comm` / `join`: duplicates and matching](../order/uniq-comm.md) |
| `kill` | Send signals | Not covered |
| `link` | A bare-bones `ln` (creates a hard link) | Not covered |
| `ln` | Create links | [`ln`: create links](../files/ln.md) |
| `logname` | Print the login name | Not covered |
| `ls` | List directory contents | [`ls`: list directory contents](../attrs/ls.md) |
| `md5sum` | MD5 hash | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `mkdir` | Create directories | [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase](../files/mkdir-mktemp.md) |
| `mkfifo` | Create named pipes | Not covered |
| `mknod` | Create special files | Not covered |
| `mktemp` | Create temporary files | [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase](../files/mkdir-mktemp.md) |
| `mv` | Move or rename | [`cp` / `mv` / `rm`: copy, move, remove](../files/cp-mv-rm.md) |
| `nice` | Run a command with a changed priority | [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution](../script/timeout-env.md) |
| `nl` | Number lines | [`cat` / `tac` / `nl`: print whole files](../view/cat.md) |
| `nohup` | Run a command immune to hangups | [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution](../script/timeout-env.md) |
| `nproc` | Print the number of usable CPUs | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `numfmt` | Convert numbers to a form with units | [`-h` / `--si` / `--block-size`: size units](../common/units.md) |
| `od` | Display bytes | [`wc` / `od`: count and inspect bytes](../view/wc-od.md) |
| `paste` | Paste files together as columns | [`cut` / `paste` / `tr`: work with columns and characters](../shape/cut-paste-tr.md) |
| `pathchk` | Check path validity and portability | Not covered |
| `pinky` | A lightweight `who` | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `pr` | Format text for printing | Not covered |
| `printenv` | Print environment variables | [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution](../script/timeout-env.md) |
| `printf` | Print with a format | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `ptx` | Produce a permuted index | Not covered |
| `pwd` | Print the current directory | Not covered |
| `readlink` | Print the target of a link | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `realpath` | Print the canonicalized absolute path | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `rm` | Remove | [`cp` / `mv` / `rm`: copy, move, remove](../files/cp-mv-rm.md) |
| `rmdir` | Remove empty directories | [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase](../files/mkdir-mktemp.md) |
| `runcon` | Run a command with a given security context | Not covered |
| `seq` | Print a sequence of numbers | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `sha1sum` | SHA-1 hash | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `sha224sum` | SHA-224 hash | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `sha256sum` | SHA-256 hash | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `sha384sum` | SHA-384 hash | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `sha512sum` | SHA-512 hash | [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding](../hash/checksum-base64.md) |
| `shred` | Overwrite and delete | [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase](../files/mkdir-mktemp.md) |
| `shuf` | Shuffle | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `sleep` | Wait | [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution](../script/timeout-env.md) |
| `sort` | Sort | [`sort`: sort lines](../order/sort.md) |
| `split` | Split | [`fold` / `fmt` / `split` / `csplit`: wrap and split](../shape/fold-split.md) |
| `stat` | Print attributes in detail | [`stat` / `touch`: inspect in detail, change timestamps](../attrs/stat-touch.md) |
| `stdbuf` | Run a command with changed I/O buffering | [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution](../script/timeout-env.md) |
| `stty` | Print or change terminal settings | Not covered |
| `sum` | Old-style checksum | Not covered |
| `sync` | Flush writes to disk | Not covered |
| `tac` | Print lines in reverse order | [`cat` / `tac` / `nl`: print whole files](../view/cat.md) |
| `tail` | Print the end | [`head` / `tail`: print the start and end of a file](../view/head-tail.md) |
| `tee` | Write standard input to files and standard output | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
| `test` | Evaluate conditions | [`test` / `expr`: evaluate conditions, calculate](../script/test-expr.md) |
| `timeout` | Run a command with a time limit | [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: control execution](../script/timeout-env.md) |
| `touch` | Change times or create files | [`stat` / `touch`: inspect in detail, change timestamps](../attrs/stat-touch.md) |
| `tr` | Replace characters | [`cut` / `paste` / `tr`: work with columns and characters](../shape/cut-paste-tr.md) |
| `true` | Always succeed | [`test` / `expr`: evaluate conditions, calculate](../script/test-expr.md) |
| `truncate` | Change the size | [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: create, create temporary files, truncate, erase](../files/mkdir-mktemp.md) |
| `tsort` | Topological sort | Not covered |
| `tty` | Print the terminal name | Not covered |
| `uname` | Print OS and machine information | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `unexpand` | Convert spaces to tabs | [`fold` / `fmt` / `split` / `csplit`: wrap and split](../shape/fold-split.md) |
| `uniq` | Collapse adjacent duplicates | [`uniq` / `comm` / `join`: duplicates and matching](../order/uniq-comm.md) |
| `unlink` | A bare-bones `rm` (removes one file) | Not covered |
| `uptime` | Print how long the system has been up | Not covered |
| `users` | Print the names of logged-in users | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `vdir` | Same as `ls -l -b` | [`ls`: list directory contents](../attrs/ls.md) |
| `wc` | Count lines, words, and bytes | [`wc` / `od`: count and inspect bytes](../view/wc-od.md) |
| `who` | Print logged-in users | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `whoami` | Print the effective user name | [`id` / `uname` / `nproc` / `who`: user and machine information](../system/id-uname.md) |
| `yes` | Print the same string repeatedly | [`printf` / `echo` / `seq` / `shuf`: generate output](../script/printf-seq.md) |
