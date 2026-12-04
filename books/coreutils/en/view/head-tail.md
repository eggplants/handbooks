# `head` / `tail`: print the start and end of a file

```console
$ head -n 2 access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
$ head -n -10 access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
$ tail -n 2 access.log
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
$ tail -n +11 access.log
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
$ head -c 20 access.log; echo
192.0.2.10 - - [03/N
$ tail -c 12 access.log
.1" 404 196
```

`-n NUM` counts lines, and `-c NUM` counts bytes. Giving `head` a negative number (`-n -10`) means "print everything except the last 10 lines". Giving `tail` `+NUM` means "from line NUM to the end".

## Multiple files

```console
$ head -n 1 a.txt b.txt
==> a.txt <==
1

==> b.txt <==
x
$ head -q -n 1 a.txt b.txt
1
x
$ tail -n 1 -v a.txt
==> a.txt <==
3
```

With several files, a header such as `==> a.txt <==` is added. `-q` removes it, and `-v` adds it even when there is only one file.

## `tail -f`: follow the growing end

To watch a log, use `tail -f`. After printing the end of the file, it keeps waiting for more to be appended. `-F` is the same as `--follow=name --retry`: even if the file is replaced, it follows the name again, so it keeps working after log rotation.

```console
$ : > live.log; (sleep 0.3; echo 'added' >> live.log) & timeout 1 tail -n 0 -f live.log; echo $?
added
124
```

In the example above, another process appends one line after 0.3 seconds, and `timeout` stops `tail` after 1 second (exit status 124).

With `--pid=PID`, `tail` also exits when the specified process exits. Use it in a shell script to follow the output of another command until that command finishes.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ head -n -10 access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
$ tail -n +11 access.log
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
$ head -n 1 a.txt b.txt
==> a.txt <==
1

==> b.txt <==
x
$ tail -c 12 access.log
.1" 404 196
```
