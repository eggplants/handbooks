# `sort` / `uniq` / `cut` / `wc`: chain commands with pipes

Most coreutils commands accept files as arguments or read standard input. A pipe (`|`) sends the standard output of one command to the standard input of the next, and chained this way, a set of individually small commands becomes a tool for tallying data.

Let's find out how many times each path was accessed, using `access.log`.

```console
$ cut -d' ' -f7 access.log
/index.html
/about.html
/css/site.css
/missing.html
/api/login
/index.html
/about.html
/index.html
/api/login
/old.html
/css/site.css
/missing.html
$ cut -d' ' -f7 access.log | sort
/about.html
/about.html
/api/login
/api/login
/css/site.css
/css/site.css
/index.html
/index.html
/index.html
/missing.html
/missing.html
/old.html
$ cut -d' ' -f7 access.log | sort | uniq -c
      2 /about.html
      2 /api/login
      2 /css/site.css
      3 /index.html
      2 /missing.html
      1 /old.html
$ cut -d' ' -f7 access.log | sort | uniq -c | sort -rn
      3 /index.html
      2 /missing.html
      2 /css/site.css
      2 /api/login
      2 /about.html
      1 /old.html
```

The first command, `cut -d' ' -f7`, extracts the 7th space-separated field (the path). If you pass it straight to `uniq -c`, only identical lines that sit next to each other are counted. So `sort` first brings identical lines together, `uniq -c` counts them, and `sort -rn` puts the highest counts first.

![cut, sort, uniq -c, and sort -rn chained like an assembly line](../images/pipeline.svg)

To see only the first three lines of the output, add `head`.

```console
$ cut -d' ' -f7 access.log | sort | uniq -c | sort -rn | head -n 3
      3 /index.html
      2 /missing.html
      2 /css/site.css
$ cut -d' ' -f9 access.log | sort | uniq -c | sort -rn
      6 200
      2 404
      2 304
      1 500
      1 301
$ cut -d' ' -f1 access.log | sort -u | wc -l
4
```

The second command tallies status codes, and the third counts the distinct clients.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ cut -d' ' -f7 access.log | sort | uniq -c | sort -rn | head -n 3
      3 /index.html
      2 /missing.html
      2 /css/site.css
```
