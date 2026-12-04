# Basic usage

Look with `ls`, copy with `cp`, sort with `sort`. Everyday use of coreutils is almost entirely a combination of these three kinds of action.

This chapter covers the dozen or so commands you will use most often. They fall into three groups: commands for viewing, commands for managing files, and commands for connecting output. A short example for each shows how it works. The finer points of the options are covered in the chapters of Part 2.

The examples in this chapter use the following `access.log` (an excerpt from a web server's access log) and a small sample project, `proj`.

```console
$ cat access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
192.0.2.10 - - [03/Nov/2026:09:16:42 +0000] "GET /css/site.css HTTP/1.1" 200 812
198.51.100.7 - - [03/Nov/2026:09:17:03 +0000] "GET /missing.html HTTP/1.1" 404 196
192.0.2.12 - - [03/Nov/2026:09:18:19 +0000] "POST /api/login HTTP/1.1" 500 87
192.0.2.10 - - [03/Nov/2026:09:19:55 +0000] "GET /index.html HTTP/1.1" 304 0
198.51.100.7 - - [03/Nov/2026:09:20:31 +0000] "GET /about.html HTTP/1.1" 200 2048
192.0.2.11 - - [03/Nov/2026:09:21:08 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.12 - - [03/Nov/2026:09:22:40 +0000] "POST /api/login HTTP/1.1" 200 143
198.51.100.7 - - [03/Nov/2026:09:23:12 +0000] "GET /old.html HTTP/1.1" 301 0
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
```
