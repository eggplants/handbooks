# Overview

Between the moment you type `rg TODO` and the moment results appear, ripgrep does five jobs. It first walks the directory where the search starts, then narrows the search targets by rules such as ignore files and hidden files. It opens the files that remain, converts the character encoding or checks for binary data when needed, and looks for the lines that match the regular expression. Finally, it formats what it found and prints it.

![The flow of work in rg: walk, filter, open, search, print](../images/search-flow.svg)

These five jobs map directly onto the chapters of Part 2. "Search" is the chapter on patterns, "filter" is the chapter on narrowing the search targets, and "print" is the chapter on showing results. The binary and encoding handling in the "open" step, and the preprocessing before the search, each have a chapter of their own. When `rg` behaves in a way that puzzles you, ask in which of the five steps it happened. That tells you which chapter to read.
