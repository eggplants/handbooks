# Change values in a configuration file

You want to change `port` in `server.conf` from 8080 to 80. In a file of `key=value` lines, narrowing the match by the start of the line, `key=`, leaves the other lines unaffected.

```console
$ sed -i.bak 's/^port=.*/port=80/' server.conf
$ cat server.conf
# server settings
port=80
host=localhost
debug=false
log_level=info
```

`^port=` matches `port=` at the start of the line, and `.*` replaces everything to the end of the line. You can rewrite the value without knowing the original one. `-i.bak` kept the original file.

## Add a line if the value is not found

`s` does nothing when no line matches. To add the line at the end when the key is missing, first check with `grep -q` whether it exists.

```console
$ grep -q '^timeout=' server.conf || echo 'timeout=30' >> server.conf
$ tail -2 server.conf
log_level=info
timeout=30
```

## Comment out and uncomment lines

```console
$ sed 's/^debug=/# debug=/' server.conf
# server settings
port=80
host=localhost
# debug=false
log_level=info
timeout=30
$ printf '# debug=false\n' | sed 's/^# *\(debug=\)/\1/'
debug=false
```

Both putting a comment mark at the start of a line (`^#`) and removing it can be done with `s`. To apply it to several lines at once, narrow the range with an address.

```console
$ sed '/^host=/,/^log_level=/s/^/# /' server.conf
# server settings
port=80
# host=localhost
# debug=false
# log_level=info
timeout=30
```

## Rewrite only inside a section

To rewrite a value only in a particular section of an INI-format configuration file, use a range.

```console
$ printf '[db]\nport=1\n[web]\nport=2\n' | sed '/^\[web\]/,/^\[/s/^port=.*/port=80/'
[db]
port=1
[web]
port=80
```

Only the range from `[web]` to the heading of the next section (`[`) is affected. The heading line at the end of the range does not contain `port=`, so it is printed as it is.

**When the section is the last one, the range continues to the end of the file.** In the example above, it works the same way even if no section follows `[web]`.
