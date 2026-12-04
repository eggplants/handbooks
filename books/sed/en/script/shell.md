# Shell variables and quoting

A sed script reaches sed through the shell. If you get the quoting wrong, the shell rewrites the script before it reaches sed.

## Enclose the script in single quotes

The shell also treats `$`, `\`, `` ` ``, `*`, and similar characters specially. If you enclose the script in single quotes, the shell passes the contents to sed as they are. As a rule, enclose scripts in single quotes.

You cannot put a single quote inside single quotes. For a script that contains `'`, close the quotes and sandwich the character as in `'"'"'`, or enclose the script in double quotes.

```console
$ echo "it's" | sed 's/'"'"'/Q/'
itQs
$ echo "it's" | sed "s/'/Q/"
itQs
```

## Embed shell variables

To embed the value of a variable in a script, use double quotes.

```console
$ name=world; sed "s/$name/there/" hello.txt | head -1
hello there
```

**The value of the variable is read as a regular expression as it is.** If the value contains `.`, `*`, or `/`, the script does not behave as you intended.

```console
$ v='a.b'; echo 'axb a.b' | sed "s/$v/X/"
X a.b
```

The `.` in `a.b` matches any single character, so the first `axb` was substituted. To search for the value as literal characters, escape the characters that have special meanings beforehand.

```console
$ v='a.b/c'
esc=$(printf '%s' "$v" | sed 's/[][\/.*^$]/\\&/g')
echo "$esc"
echo 'x a.b/c y' | sed "s/$esc/Z/"
a\.b\/c
x Z y
```

When you embed a variable in the replacement string, you must escape `/`, `\`, `&`, and newlines. If the value cannot be trusted, stop writing it directly into the sed script and consider another method (such as an awk variable).
