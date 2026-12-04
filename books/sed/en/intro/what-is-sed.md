# What `sed` is

sed (stream editor) is a command that applies basic text transformations to an input stream, which is either a file or the output of a pipeline. It finishes after reading the stream once, so it is lighter than opening the file in an editor, and the size of the file hardly affects it.

## Development site and license

GNU sed is part of the GNU Project, and official information about it is at <https://www.gnu.org/software/sed/>. The source is kept in the Git repository at <https://cgit.git.savannah.gnu.org/cgit/sed.git>. It is implemented in C. The license is GPL v3 or later, and the manual is distributed under the GNU Free Documentation License 1.3.

The output of `sed --version` lists Jay Fenlason, Tom Lord, Ken Pizzini, Paolo Bonzini, Jim Meyering, and Assaf Gordon as authors. According to `AUTHORS` in the source, the original author is Jay Fenlason, and Jim Meyering and Assaf Gordon currently maintain it.

GNU sed is not the only command named sed. The sed that ships with macOS and FreeBSD is the BSD version, and BusyBox (used by Alpine Linux, among others) has a sed of its own. All of them share the common part defined by POSIX, but the GNU version adds many extensions. This book covers GNU sed and points out the extensions as they come up, so that you notice them when you port a script.

## What `sed` is good for

The work of sed falls into three broad groups.

- Selecting lines: choose lines by line number or by a matching regular expression, then print them or delete them.
- Substitution within a line: replace a string in a line with another string.
- Inserting lines and processing multiple lines: add lines, swap them, or join several lines into one.

Substitution is the first command to learn. For example, to change `hello` to `HELLO` in `hello.txt`, write the following.

```console
$ cat hello.txt
hello world
hello sed
goodbye world
$ sed 's/hello/HELLO/' hello.txt
HELLO world
HELLO sed
goodbye world
```

`s/hello/HELLO/` is the rule (the script) given to sed. As you can see, a script can often be written as one short line.

## When to use awk or perl instead

awk suits jobs that split a line into fields and calculate with them, and perl suits jobs that need complex regular expressions or processing that spans several lines. sed is suited to writing short scripts for jobs that look at each line as it is and only substitute or delete. It can also express conditionals and loops, but as the later chapters show, the result is hard to call readable. If a script is turning into one that only experts can read, be ready to switch to another command.
