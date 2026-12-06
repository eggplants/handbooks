# `-F`: search for a literal string

You want to find the string `[tasks.build]` in the configuration file. If you pass it as it is, `[` and `]` are read as a character class, and every line that contains any one of `t`, `a`, `s`, `k`, `.`, `b`, `u`, `i`, `l`, `d` matches.

```console
$ rg '[tasks.build]' acme.toml
1:[server]
2:host = "127.0.0.1"
3:port = 8080
5:[tasks.build]
6:cmd = "make build"
7:timeout = 120
9:[tasks.test]
10:cmd = "pytest -q"
11:timeout = 60
13:[tasks.deploy]
14:cmd = "bin/acme-deploy production"
15:timeout = 300
```

With `-F` (`--fixed-strings`), the pattern is searched for as a plain string, without interpreting regular expression symbols.

```console
$ rg -F '[tasks.build]' acme.toml
5:[tasks.build]
```

When you search for a string that contains symbols such as `.`, `*`, `(`, `[`, and `$`, you can add `-F` instead of putting a backslash before each one. `-F` can be combined with `-e` and `-f`, and it treats all the patterns you pass as strings.

```console
$ rg -F -e 'load_config(' -e 'get_timeout(' src/acme/tasks.py
12:    config = config or load_config()
13:    timeout = get_timeout(config, name)
26:    config = config or load_config()
```

Even with `-F`, you can still use `-i` (ignore case), `-w` (match whole words), and `-x` (match whole lines). However, only the pattern is treated as a string: a search with `-F` does not change the filtering of files or the output format.
