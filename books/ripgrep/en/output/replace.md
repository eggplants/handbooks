# `-o` / `-r`: extract and replace the matched part

Sometimes you need only the matched part of an output line. `-o` (`--only-matching`) prints only the matched part.

```console
$ rg -o 'timeout = \d+' acme.toml
7:timeout = 120
11:timeout = 60
15:timeout = 300
```

## `-r`: print with replacement

`-r` (`--replace`) replaces the matched part with the string you give, and prints the result.

```console
$ rg -r 'T' 'timeout' acme.toml
7:T = 120
11:T = 60
15:T = 300
```

**`-r` is not an option for recursion.** `rg` searches recursively by default, so `-r` has no role there. If you write `rg -rn PATTERN`, the matched part is replaced with `n`. If you want line numbers, write `rg -n PATTERN`.

The replacement applies only to the matched part of a line. To replace a whole line, include the whole line in the pattern.

```console
$ rg -r 'TASK' '^.*task.*$' src/acme/tasks.py
11:TASK
17:TASK
20:TASK
25:TASK
27:TASK
```

With `-o`, only the replaced part is printed.

```console
$ rg -o -r 'TASK' 'task' src/acme/tasks.py | head -3
TASK
TASK
TASK
```

## Using groups

You can use the parts captured by groups in the pattern by writing `$1`, `$2`, and so on in the replacement string. `$0` stands for the whole match.

```console
$ rg -r '$1' 'timeout = (\d+)' acme.toml
7:120
11:60
15:300
```

If you give a group a name, you can refer to it in the form `$name`.

```console
$ rg -o -r '$v:$k' '(?P<k>\w+) = (?P<v>\d+)' acme.toml
3:8080:port
7:120:timeout
11:60:timeout
15:300:timeout
```

`$1a` is read not as group 1 followed by `a` but as a group named `1a`. There is no such group, so it is replaced with an empty string. When a character follows the group number, write `${1}a`.

```console
$ rg -r '$1a' '(t)ime' src/acme/utils.py
1:import 
18:            .sleep(delay)
$ rg -r '${1}a' '(t)ime' src/acme/utils.py
1:import ta
18:            ta.sleep(delay)
```

To print a literal `$`, write `$$`.

## Files are not rewritten

**`-r` changes only the output, not the contents of files.** `rg` has no feature to rewrite files. To rewrite files, narrow the target files down with `rg` and pass them to something like `sed` ([Replace in bulk with `xargs` and `sed`](../recipes/replace-files.md)).

## `--passthru`: print the lines that do not match too

With `--passthru`, `rg` prints all the lines of the input, including those that do not match. Combined with `-r`, it can print the whole file with the replacements applied.

```console
$ rg --passthru -r 'TIMEOUT' 'timeout' acme.toml
1-[server]
2-host = "127.0.0.1"
3-port = 8080
4-
5-[tasks.build]
6-cmd = "make build"
7:TIMEOUT = 120
8-
9-[tasks.test]
10-cmd = "pytest -q"
11:TIMEOUT = 60
12-
13-[tasks.deploy]
14-cmd = "bin/acme-deploy production"
15:TIMEOUT = 300
```
