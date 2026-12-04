# Extract what you need from a log

You want to extract only the source IP address and the path from `access.log`.

```console
$ sed -E 's/^([0-9.]+) .*"[A-Z]+ ([^ ]+) .*/\1 \2/' access.log
192.0.2.10 /index.html
192.0.2.24 /missing.html
203.0.113.5 /login
192.0.2.10 /style.css
203.0.113.5 /admin
```

The command splits the whole line into the form `(IP) ... "method (path) ..." ...` and outputs only `\1` and `\2`. The parts not used in the replacement are left to `.*` and discarded.

## Narrow down by time window

If you use two regular expressions as the addresses of a range, you can cut out a time window of the log.

```console
$ sed -n '/10:16:/,/10:17:/p' access.log
203.0.113.5 - - [04/Dec/2026:10:16:40 +0900] "POST /login HTTP/1.1" 302 0
192.0.2.10 - - [04/Dec/2026:10:17:02 +0900] "GET /style.css HTTP/1.1" 200 2048
```

The range ends at the first line that matches the end address `10:17:` (`10:17:02`), so the next line in the same minute (`10:17:30`) is not included.

## Select only 4xx statuses

```console
$ sed -n -E '/" 4[0-9][0-9] /p' access.log
192.0.2.24 - - [04/Dec/2026:10:15:07 +0900] "GET /missing.html HTTP/1.1" 404 312
203.0.113.5 - - [04/Dec/2026:10:17:30 +0900] "GET /admin HTTP/1.1" 403 199
```

The pattern looks for a three-digit number between `"` and a space, so it does not match a 4xx anywhere other than the status position.

## Count the lines for each status

sed alone cannot count, so leave that to `sort` and `uniq`.

```console
$ sed -E 's/.*" ([0-9]{3}) .*/\1/' access.log | sort | uniq -c
      2 200
      1 302
      1 403
      1 404
```

## Mask personal information

Hide the last field of the IP address so the log can be shared.

```console
$ sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+)\.[0-9]+/\1.xxx/' access.log | head -3
192.0.2.xxx - - [04/Dec/2026:10:15:01 +0900] "GET /index.html HTTP/1.1" 200 1024
192.0.2.xxx - - [04/Dec/2026:10:15:07 +0900] "GET /missing.html HTTP/1.1" 404 312
203.0.113.xxx - - [04/Dec/2026:10:16:40 +0900] "POST /login HTTP/1.1" 302 0
```
