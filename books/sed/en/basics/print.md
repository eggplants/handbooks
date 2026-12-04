# `-n` / `p`: print only the lines you need

You want to see only the lines in `access.log` whose status is 404.

```console
$ cat access.log
192.0.2.10 - - [04/Dec/2026:10:15:01 +0900] "GET /index.html HTTP/1.1" 200 1024
192.0.2.24 - - [04/Dec/2026:10:15:07 +0900] "GET /missing.html HTTP/1.1" 404 312
203.0.113.5 - - [04/Dec/2026:10:16:40 +0900] "POST /login HTTP/1.1" 302 0
192.0.2.10 - - [04/Dec/2026:10:17:02 +0900] "GET /style.css HTTP/1.1" 200 2048
203.0.113.5 - - [04/Dec/2026:10:17:30 +0900] "GET /admin HTTP/1.1" 403 199
```

If you specify nothing, sed prints every line. The `p` command prints a line too, but it overlaps with the automatic printing of each line (autoprint), so if you use it without thinking, lines come out twice.

```console
$ sed '/ 404 /p' access.log
192.0.2.10 - - [04/Dec/2026:10:15:01 +0900] "GET /index.html HTTP/1.1" 200 1024
192.0.2.24 - - [04/Dec/2026:10:15:07 +0900] "GET /missing.html HTTP/1.1" 404 312
192.0.2.24 - - [04/Dec/2026:10:15:07 +0900] "GET /missing.html HTTP/1.1" 404 312
203.0.113.5 - - [04/Dec/2026:10:16:40 +0900] "POST /login HTTP/1.1" 302 0
192.0.2.10 - - [04/Dec/2026:10:17:02 +0900] "GET /style.css HTTP/1.1" 200 2048
203.0.113.5 - - [04/Dec/2026:10:17:30 +0900] "GET /admin HTTP/1.1" 403 199
```

The 404 line appears twice. Add `-n`, which turns off autoprint, and only the lines that `p` applies to are printed.

```console
$ sed -n '/ 404 /p' access.log
192.0.2.24 - - [04/Dec/2026:10:15:07 +0900] "GET /missing.html HTTP/1.1" 404 312
```

`/ 404 /` is a condition that checks whether the line contains ` 404 `; it is called an "address". When you write an address, the command runs only on the lines that meet the condition. If you omit the address, every line is a target.

## Select by line number

An address can also be a line number.

```console
$ sed -n '2p' access.log
192.0.2.24 - - [04/Dec/2026:10:15:07 +0900] "GET /missing.html HTTP/1.1" 404 312
$ sed -n '2,4p' access.log
192.0.2.24 - - [04/Dec/2026:10:15:07 +0900] "GET /missing.html HTTP/1.1" 404 312
203.0.113.5 - - [04/Dec/2026:10:16:40 +0900] "POST /login HTTP/1.1" 302 0
192.0.2.10 - - [04/Dec/2026:10:17:02 +0900] "GET /style.css HTTP/1.1" 200 2048
$ sed -n '$p' access.log
203.0.113.5 - - [04/Dec/2026:10:17:30 +0900] "GET /admin HTTP/1.1" 403 199
```

`2,4` means lines 2 through 4, and `$` refers to the last line.

## `d`: delete lines

Conversely to `p`, `d` deletes lines. You can use it for tasks such as removing comment lines and blank lines.

```console
$ sed '/^#/d' server.conf
port=8080
host=localhost
debug=false
log_level=info
```

`/^#/` matches lines that start with `#` (`^` stands for the start of the line). This example deleted line 1, which starts with `#`, and printed the rest. The chapter [Addresses: choose the lines to process](../address/README.md) covers addresses in detail.
