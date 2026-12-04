# `gawk` extensions

gawk has many features that POSIX awk does not. In the chapters so far, you have seen `BEGINFILE`, `gensub()`, `PROCINFO`, `|&`, and others. What remains are the features that lie outside the program itself: rewriting a file in place, restricting what a program can do, inspecting how it runs, raising the precision of calculations, and loading extensions written in C.

These features do not so much change how you write a script as widen the situations in which you run it: operations, inspection, and numerical computation.
