# Locale and collation order

You give the same file to the same `sort`, and the order differs from machine to machine. The cause is usually the locale set in the environment variables.

```console
$ sort w.txt | tr '\n' ' '
1 A B _ a b 
$ LC_ALL=en_US.UTF-8 sort w.txt | tr '\n' ' '
_ 1 a A b B 
$ LC_ALL=C sort w.txt | tr '\n' ' '
1 A B _ a b 
```

A locale is a setting that determines the order of characters, the relation between uppercase and lowercase, the width of characters, and how numbers and dates are written. The locale is taken from `LC_ALL` first, then from the per-category variables such as `LC_COLLATE` and `LC_CTYPE`, and finally from `LANG`. The `C` locale sorts by the numeric value of the character code (byte order). `en_US.UTF-8` places the uppercase and lowercase forms of the same letter next to each other.

![How sort orders the same characters in the C locale and the en_US locale](../images/locale-sort.svg)

## Use `LC_ALL=C` in scripts

**If the result depends on the locale, the script behaves differently in different environments.** When you want a result fixed by byte order, put `LC_ALL=C` in front of the command. This applies to commands that involve ordering or collation, such as `sort`, `join`, `comm`, and `uniq`.

```console
$ LC_ALL=C comm x.txt y.sorted
	B
a
b
		c
	d
$ LC_ALL=en_US.UTF-8 comm x.txt y.sorted
a
b
	B
		c
	d
```

`comm` compares two sorted files and prints the lines found only in the first file in column 1, the lines found only in the second file in column 2, and the lines found in both in column 3. In the example above, the only line found in both is `c`, and it appears in column 3. With the same input, uppercase `B` comes before `a` under `LC_ALL=C`, and after `b` under `en_US.UTF-8`. Run the `sort` that precedes `comm` or `join` under the same locale as well, so that the order matches.

## Character count and byte count

```console
$ printf 'é\n' | LC_ALL=C wc -m
3
$ printf 'é\n' | LC_ALL=C.UTF-8 wc -m
2
$ printf 'é\n' | wc -c
3
```

In `printf 'é\n'`, `é` is 2 bytes and the newline is 1 byte. If the locale is not UTF-8, `wc -m` counts characters as bytes and prints 3. In a UTF-8 locale, it counts characters and prints 2. `wc -c` always prints the byte count, regardless of the locale.

Check the available locales with `locale -a`.

```console
$ locale -a | tr '\n' ' '
C C.utf8 POSIX en_US.utf8 ja_JP.utf8 
```

## In uutils

When you set a locale, the resulting order may not match between GNU and uutils. With `ja_JP.UTF-8`, GNU sorts in the same byte order as `C`. `sort --debug` first prints which collation rules it used, and GNU names `C.UTF-8`.

```console
$ LC_ALL=ja_JP.UTF-8 sort w.txt | tr '\n' ' '
1 A B _ a b 
$ sort --debug w.txt 2>&1 | head -n 1
sort: text ordering performed using ‘C.UTF-8’ sorting rules
```

With the same `ja_JP.UTF-8`, uutils gives the same order as `en_US.UTF-8`, and it names `und.UTF-8` as its collation rules.

```console
$ LC_ALL=ja_JP.UTF-8 sort w.txt | tr '\n' ' '
_ 1 a A b B 
$ LC_ALL=en_US.UTF-8 sort w.txt | tr '\n' ' '
_ 1 a A b B 
$ sort --debug w.txt 2>&1 | head -n 1
sort: text ordering performed using ‘und.UTF-8’ sorting rules
```
