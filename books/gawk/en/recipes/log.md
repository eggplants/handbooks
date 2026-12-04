# Summarizing an access log

From `access.log`, you want to know the number of requests for each status code, the most requested URLs, and the amount transferred for each IP address.

## Requests per status code

```console
$ gawk '{ n[$9]++ } END { PROCINFO["sorted_in"] = "@ind_num_asc"; for (s in n) print s, n[s] }' access.log
200 5
304 1
404 1
500 1
```

The program counts with `$9` as the key and prints the keys in ascending numeric order with `@ind_num_asc`.

## The most requested URLs

Count `$7` and sort by count in descending order. For equal counts, sort by URL in ascending order.

```console
$ gawk '
  function cmp(i1, v1, i2, v2) { return v2 - v1 ? v2 - v1 : (i1 < i2 ? -1 : 1) }
  { n[$7]++ }
  END { PROCINFO["sorted_in"] = "cmp"; for (u in n) print n[u], u }
' access.log | head -3
2 /about.html
2 /api/login
2 /index.html
```

The comparison function `cmp` first compares by the difference in counts (the values) and, if they are equal, by URL (the key).

## Bytes transferred per IP address

```console
$ gawk '{ bytes[$1] += $10 } END { for (ip in bytes) printf "%-15s %6d\n", ip, bytes[ip] }' access.log | sort
192.0.2.10        5632
192.0.2.11       22528
192.0.2.12        5120
198.51.100.7       384
```

## Error rate

Print the share of statuses of 400 or more as a percentage of the total.

```console
$ gawk '$9 >= 400 { err++ } END { printf "%.1f%% (%d/%d)\n", err / NR * 100, err, NR }' access.log
25.0% (2/8)
```

## Converting the time column to a date and time

The log time `[04/Dec/2026:09:00:01 +0900]` is not in a form that `mktime()` can read. Split it with `split()`, convert the month name to a number, and pass the result to `mktime()`.

```console
$ gawk '
  BEGIN { split("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", m, " "); for (i = 1; i <= 12; i++) mon[m[i]] = i }
  { split($4, t, /[\[\/: ]/); ts = mktime(t[4] " " mon[t[3]] " " t[2] " " t[5] " " t[6] " " t[7]); print strftime("%Y-%m-%d %H:%M:%S", ts), $7 }
' access.log | head -3
2026-12-04 09:00:01 /index.html
2026-12-04 09:00:04 /about.html
2026-12-04 09:01:13 /missing.html
```

`mktime()` interprets its argument in the local time zone, so this example was run in an environment with the same time zone as the `+0900` in the log. `split($4, t, /[\[\/: ]/)` splits at any of `[`, `/`, `:`, or a space. The empty string before the leading `[` becomes `t[1]`, so the day is `t[2]`, the month is `t[3]`, and the year is `t[4]`.
