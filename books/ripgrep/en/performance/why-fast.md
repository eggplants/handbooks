# Why `rg` is fast

The official README lists five design choices as the reasons `rg` is fast.

For regular expression search, `rg` uses Rust's regex library. It is fast thanks to finite automata, SIMD, and literal optimizations, and because the interpretation of UTF-8 is built into the automaton, the speed does not drop easily even with Unicode enabled. For reading files, `rg` automatically chooses between a memory map for a few large files and reading a little at a time with a buffer for many files. The many globs in ignore files are matched together against each path in one go. For directories, multiple threads walk different places at the same time with a mechanism that does not use locks.

Of these five, the ones a user can notice from the results are the filtering that reduces the files searched ([Automatic filtering](../filter/automatic.md)) and the unpredictable order of results caused by searching in parallel ([`--sort` / `--sortr`: set the sort order](../output/sort.md)).

## When the speed does not show

The speed is not the same for every search. A pattern that contains no literal and finds matches only with regular expression features cannot use the literal optimization, so it is slower. A search with many matching lines spends its time on handling matches, so the difference between tools narrows. The official README also cautions against judging performance from a single benchmark.

The performance of `rg` varies greatly with the data and the pattern. When a search of yours feels slow, the other pages of this chapter give you pointers.
