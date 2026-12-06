# `--mmap` / `--regex-size-limit` / `--dfa-size-limit`: tune memory use

## `--mmap` / `--no-mmap`: how files are read

`rg` reads with a memory map when there are 10 or fewer paths given on the command line and all of them are files. In other cases, it reads a little at a time into a buffer. `--mmap` makes `rg` use memory maps in more situations, and `--no-mmap` makes it stop using them.

You can check which one is used with `--trace`.

```console
$ rg --mmap TODO README.md --trace 2>&1 | rg -o 'searching via.*'
searching via memory map
searching via slice-by-line strategy
$ rg --no-mmap TODO README.md --trace 2>&1 | rg -o 'searching via.*'
searching via roll buffer strategy
```

There are two cautions about memory maps. One is that if a file being searched is truncated by another process, `rg` can terminate abruptly. When you search a file that is being written to, such as a log file, `--no-mmap` is safer. The other is that the binary check changes, which was explained in [`--binary` / `-a`: handle binary files](../encoding/binary.md).

## `--regex-size-limit`: the upper limit on the size of the regular expression

If a pattern is very large, `rg` reports an error when the compiled regular expression exceeds the limit. `\pL` is a character class that represents all letters of Unicode and has many ranges, so a pattern that repeats it 1,000 times becomes large. With the limit set to 1 MB, it cannot be compiled.

```console
$ rg --regex-size-limit 1M '\pL{1000}' README.md; echo "exit=$?"
rg: compiled regex exceeds size limit of 1048576
exit=2
$ rg '\pL{1000}' README.md; echo "exit=$?"
exit=1
```

The second command had the limit at its default, so it compiled, and no line matched (exit status 1). The default in 16.0.0 is 100 MB (104,857,600 bytes). To raise the limit, specify it with a unit of `K`, `M`, or `G`, as in `--regex-size-limit 1G`.

Raising the limit does not mean `rg` uses that much memory. It only widens the upper limit of memory that may be used for compilation.

## `--dfa-size-limit`: the upper limit on the regular expression cache

When the pattern file you pass with `-f` gets large, the search can suddenly become slow. This happens when the cache used by the regular expression engine runs short and the engine switches to a slower one. Raising the cache limit with `--dfa-size-limit` can keep it from slowing down.

```console
$ rg -f big-patterns.txt --dfa-size-limit 1G
```

This limit is also given with a unit. It does not mean that memory of the specified size is always used; it is an upper limit up to which the engine may use memory if it needs to.
