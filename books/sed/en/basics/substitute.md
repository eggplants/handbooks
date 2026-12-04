# `s`: substitute strings

Suppose you want to change `localhost` in the configuration file `server.conf` to the production host name.

```console
$ cat server.conf
# server settings
port=8080
host=localhost
debug=false
log_level=info
```

You write the `s` command in the form `s/search/replacement/`.

```console
$ sed 's/localhost/example.com/' server.conf
# server settings
port=8080
host=example.com
debug=false
log_level=info
```

The output now has `host=example.com`, but `server.conf` itself has not changed. Check the file to confirm.

```console
$ grep host server.conf
host=localhost
```

sed only reads the input file; what it rewrites is the output. To keep the result, save it to another file with a redirect.

```console
$ sed 's/localhost/example.com/' server.conf > server.new
$ grep host server.new
host=example.com
```

If you redirect to the same file as the input, the shell empties the file first, so its contents are lost. To rewrite a file directly, use the method in [`-i`: edit files in place](in-place.md).

## Only the first match is replaced

`s` replaces only the first match in each line. When a string appears several times in a line, add the `g` flag to replace all of them.

```console
$ echo 'a-b-c-d' | sed 's/-/+/'
a+b-c-d
$ echo 'a-b-c-d' | sed 's/-/+/g'
a+b+c+d
```

There are other flags besides `g`. The chapter [`s`: substitution](../subst/README.md) explains them in detail.

## Read from standard input

If you omit the file name, sed reads standard input. You can pass it the output of another command through a pipe.

```console
$ echo 'hello world' | sed 's/world/sed/'
hello sed
```

## The delimiter does not have to be `/`

When you replace a string that contains `/`, such as a path, escaping every `/` with a backslash makes the script hard to read. The character right after `s` becomes the delimiter, so you can change it to another character.

```console
$ echo '/usr/local/bin' | sed 's/\/usr\/local/\/opt/'
/opt/bin
$ echo '/usr/local/bin' | sed 's|/usr/local|/opt|'
/opt/bin
```

You can use any character that does not appear in the strings of the substitution, such as `|`, `#`, `,`, or `:`.
