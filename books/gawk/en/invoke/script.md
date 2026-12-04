# Shebang and `ARGV`: write a script that takes arguments

You want to run a summary you use every week just by typing `./report.awk`. Like programs in other scripting languages, an awk program can become an executable file with a shebang (`#!`).

## Making an executable file with a shebang

Write `#!/usr/bin/gawk -f` on the first line and give the file execute permission. The path of `gawk` differs between systems, so going through `env` is more portable.

```console
$ cat > report.awk <<'EOF'
#!/usr/bin/env -S gawk -f
# Print the names of people who worked overtime
$3 > 0 { print $1 }
EOF
$ chmod +x report.awk
$ ./report.awk staff.txt
alice
carol
erin
```

`env -S` lets a one-line shebang pass several arguments (`gawk` and `-f`).

## `ARGC` / `ARGV`: read the command-line arguments

The arguments passed to gawk go into the array `ARGV`. `ARGV[0]` is `gawk`, and the program text and options such as `-f` are not included. The number of arguments is `ARGC`.

```console
$ gawk 'BEGIN { for (i = 0; i < ARGC; i++) print i, ARGV[i] }' staff.txt x=1
0 gawk
1 staff.txt
2 x=1
```

After `BEGIN`, gawk takes the elements from `ARGV[1]` onward, in order, and reads them as files. You can therefore change which files are read by modifying `ARGV` inside `BEGIN`.

```console
$ gawk 'BEGIN { ARGV[1] = "staff.txt"; ARGC = 2 } END { print NR }' nofile
5
```

## Parsing options: the `getopt` library

To give a script its own options other than `-v`, load the `getopt` library that gawk ships with, using `@include`.

```console
$ cat > greet.awk <<'EOF'
#!/usr/bin/env -S gawk -E
@include "getopt"
BEGIN {
  while ((c = getopt(ARGC, ARGV, "n:u")) != -1) {
    if (c == "n") name = Optarg
    else if (c == "u") upper = 1
  }
  msg = "hello, " name
  print upper ? toupper(msg) : msg
}
EOF
$ chmod +x greet.awk
$ ./greet.awk -n alice
hello, alice
$ ./greet.awk -u -n alice
HELLO, ALICE
```

`getopt()` puts the position of the options it has finished reading in `Optind`. `@include` searches `AWKPATH` for `getopt.awk` and pulls it in at that spot.

## Caution: with `-f` in the shebang, `gawk` takes options such as `-n` for itself

**With `-f` in the shebang, gawk reads any option you give the script that has the same name as a gawk option as its own option.** `-n` corresponds to gawk's `--non-decimal-data`, so the `alice` in `-n alice` does not arrive as a value. This is why the shebang in the example above uses `-E`. Like `-f`, `-E` reads the program from a file, and it passes all later arguments to the program as they are.

```console
$ sed 's/ -E$/ -f/' greet.awk > greet-f.awk
$ chmod +x greet-f.awk
$ ./greet-f.awk -n alice
hello, 
```

With `-E`, you can no longer assign variables with `var=value` in the file position.
