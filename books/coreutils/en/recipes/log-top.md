# Tally the top entries in an access log

The log has several million lines. You want to know which IP address accesses the server most often and which paths return 404.

```console
$ cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -n 3
      4 192.0.2.10
      3 198.51.100.7
      3 192.0.2.11
$ awk '$9 == 404 {print $7}' access.log | sort | uniq -c | sort -rn
      2 /missing.html
$ cut -d' ' -f9 access.log | sort | uniq -c | sort -k2n
      6 200
      1 301
      2 304
      2 404
      1 500
$ awk '{s += $10} END {print s}' access.log
15770
$ cut -d'"' -f2 access.log | cut -d' ' -f1 | sort | uniq -c
     10 GET
      2 POST
```

The first command counts requests per client (column 1) and lists them from most to fewest, and the second uses `awk` to pick out only the 404 lines and count the paths (`awk` is not part of coreutils). The third counts requests per status code, in code order. The fourth adds up the bytes transferred, again with `awk`. The fifth extracts the HTTP method from the request line and counts it.

## Variations and cautions

**`uniq -c` does not count correctly unless you `sort` first.** The standard idiom is to extend `sort | uniq -c` to `sort | uniq -c | sort -rn`, which puts the most frequent line first. Lines with the same count come out in reverse name order, because `-r` also reverses the last-resort comparison.

With `LC_ALL=C`, sorting uses byte order instead of the locale's collation rules, so the result does not vary between environments.

```console
$ cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -k1,1nr -k2,2 | head -n 3
      4 192.0.2.10
      3 192.0.2.11
      3 198.51.100.7
```

`sort -k1,1nr -k2,2` orders by count, highest first, and by name in ascending order when counts are equal. The result is the same every time.

## In uutils

The commands used here produce the same output in uutils as in GNU.

```console
$ cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -k1,1nr -k2,2 | head -n 3
      4 192.0.2.10
      3 192.0.2.11
      3 198.51.100.7
```
