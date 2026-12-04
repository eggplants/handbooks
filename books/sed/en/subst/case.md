# `\U` / `\L` / `\u` / `\l` / `\E`: change letter case

GNU sed has extensions that switch between uppercase and lowercase in the replacement.

| Syntax | Effect |
|---|---|
| `\U` | Convert what follows to uppercase |
| `\L` | Convert what follows to lowercase |
| `\u` | Convert only the next character to uppercase |
| `\l` | Convert only the next character to lowercase |
| `\E` | End the effect of `\U` or `\L` |

To convert the whole line to uppercase, put `\U` before `&`, which stands for the whole match.

```console
$ echo 'hello world' | sed 's/.*/\U&/'
HELLO WORLD
$ echo 'Hello World' | sed 's/.*/\L&/'
hello world
```

To capitalize each word, use `\u`.

```console
$ echo 'hello world' | sed 's/\w\+/\u&/g'
Hello World
```

Stop the effect with `\E` to convert only part of the text.

```console
$ echo 'hello world' | sed -E 's/(\w+) (\w+)/\U\1\E \2/'
HELLO world
```

Characters without case, such as Japanese, are unaffected.
