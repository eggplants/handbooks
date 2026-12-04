# `-f`: write a script in a file

When a script has more than three commands, or when you reuse a complex procedure, write the script in a file. By convention, the extension is `.sed`. In the file, separate commands with newlines and write comments with `#`.

```console
$ cat > fix.sed <<'EOF'
# Adjust the config file for production
s/localhost/example.com/
s/^debug=.*/debug=false/
/^port=/s/8080/80/
EOF
$ sed -f fix.sed server.conf
# server settings
port=80
host=example.com
debug=false
log_level=info
```

Writing `-f -` reads the script from standard input.

## Make an executable script with a shebang

If you write a shebang (`#!`) at the top of the file, you can make a sed script an executable file.

```console
$ cat > upper.sed <<'EOF'
#!/usr/bin/env -S sed -f
s/hello/HELLO/
EOF
$ chmod +x upper.sed
$ ./upper.sed hello.txt
HELLO world
HELLO sed
goodbye world
```

`env -S` is used because some operating systems do not allow several arguments on a shebang line. `-S` splits a single argument at whitespace into several arguments. If you write the path directly, as in `/usr/bin/sed`, write `#!/usr/bin/sed -f`.

**Always put `-f` last on the shebang line.** When you combine `-n` and `-f`, as in `#!/usr/bin/sed -nf`, put the `f` last. `-f` takes the string that follows it as a file name, and the script's file name is added after the shebang.

```console
$ cat > only.sed <<'EOF'
#!/usr/bin/env -S sed -nf
/hello/p
EOF
$ chmod +x only.sed
$ ./only.sed hello.txt
hello world
hello sed
```
