# Character classes and GNU extensions

## `[...]`: a set of characters

A set of characters enclosed in square brackets matches any one of the characters inside. Starting with `^` negates the set. Write a range with `-`.

```console
$ echo 'cat cot cut' | sed 's/c[ao]t/X/g'
X X cut
$ echo 'a1b2' | sed 's/[^0-9]//g'
12
$ echo 'abc-123' | sed 's/[a-c]/_/g'
___-123
```

To include `]` itself, put it first. Put `-` first or last. Inside brackets, `.` and `*` have no special meaning and are ordinary characters. If you write `-` after `]`, as in `]-.`, it is read as a range and causes an error.

```console
$ echo 'a]b-c.d' | sed 's/[].-]/_/g'
a_b_c_d
$ echo 'a]b-c.d' | sed 's/[]-.]/_/g'
sed: -e expression #1, char 11: Invalid range end
```

## `[[:alpha:]]`: named character classes

Inside square brackets, `[:name:]` refers to a kind of character.

| Syntax | Kind of character |
|---|---|
| `[:digit:]` | Digits |
| `[:alpha:]` | Alphabetic characters |
| `[:alnum:]` | Alphanumeric characters |
| `[:upper:]` | Uppercase letters |
| `[:lower:]` | Lowercase letters |
| `[:space:]` | Whitespace (space, tab, newline, and so on) |
| `[:blank:]` | Space and tab |
| `[:punct:]` | Punctuation and symbols |

Write the square brackets twice. `[:digit:]` alone is not a character class; it would be a set of the characters `:`, `d`, and so on.

```console
$ echo 'tel 03-1234-5678' | sed 's/[[:digit:]]\+/N/g'
tel N-N-N
$ echo '  indent' | sed 's/^[[:space:]]*//'
indent
```

## GNU extension syntax

GNU sed provides shorthand forms of commonly used character classes.

| Syntax | Meaning |
|---|---|
| `\w` | Alphanumeric characters and underscore (`[_[:alnum:]]`) |
| `\W` | Characters other than `\w` |
| `\s` | Whitespace (`[[:space:]]`) |
| `\S` | Characters other than whitespace |
| `\b` | Word boundary |
| `\B` | A position that is not a word boundary |
| `\<` | Start of a word |
| `\>` | End of a word |
| `` \` `` | Start of the pattern space |
| `\'` | End of the pattern space |

`\b` and `\<` match a position, not a character. Use them to replace only whole words, not parts of words.

```console
$ echo 'cat concat cat' | sed 's/cat/X/g'
X conX X
$ echo 'cat concat cat' | sed 's/\bcat\b/X/g'
X concat X
$ echo 'cat concat cat' | sed 's/\<cat\>/X/g'
X concat X
```

`\w` and `\s` are GNU extensions, and POSIX sed does not have them. In scripts that need to be portable, write `[[:alnum:]_]` and `[[:space:]]`.

## Write characters by number or name

Besides `\t` (tab) and `\n` (newline), there are notations that refer to a character by its number.

| Syntax | Meaning |
|---|---|
| `\n` | Newline |
| `\t` | Tab |
| `\xHH` | The character with hexadecimal value HH |
| `\oNNN` | The character with octal value NNN |
| `\dNNN` | The character with decimal value NNN |
| `\cX` | Control-X |

```console
$ printf 'a\tb\n' | sed 's/\t/<TAB>/'
a<TAB>b
$ echo 'abc' | sed 's/\x62/X/'
aXc
```

## Regular expressions that contain newlines

When the pattern space holds several lines, `\n` matches the boundary between lines. You will use it in practice in [`n` / `N` / `D` / `P`: work with multiple lines](../hold/multiline.md).

```console
$ printf 'a\nb\n' | sed 'N;s/\n/+/'
a+b
```
