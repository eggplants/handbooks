# Expressions and dialplan functions

You want to branch on the number of digits in the caller's number. You want to turn a date into the form `2026/12/07` and read it out. You want to find out whether a call lasted more than 40 seconds. To compute values and process strings, use expressions (`$[ ]`) and functions (`${FUNCTION()}`).

## Expressions: `$[ ]`

What is inside `$[ ]` is evaluated as an expression in which you can write arithmetic, comparisons, and string matching.

| Form | Example | Result |
|---|---|---|
| The four arithmetic operations and the remainder | `$[6*7]`, `$[17%5]` | 42, 2 |
| Comparison | `$[3>2]` | 1 (true). 0 if false |
| Regular expression match | `$["abc123" : "abc"]` | 3 (the length matched). 0 if there is no match |

Write an expression where a value is made, as in `Set(n=$[6*7])`. Expressions are also used as the condition of `GotoIf()` ([`GotoIf()` and `GotoIfTime()`: branch on a condition](branching.md)).

## Functions: `${FUNCTION(arguments)}`

Written as `${FUNCTION(arguments)}`, a function is replaced by a value. Written as `Set(FUNCTION(arguments)=value)`, it writes a value to whatever the function represents. For example, `${CALLERID(num)}` reads the caller's number, and `Set(CALLERID(num)=5550100)` rewrites it. `core show functions` lists the available functions, and this build has 212. See `core show function <name>` for how to use one.

The following dialplan prints commonly used functions and expressions with `NoOp()`.

```ini
; /etc/asterisk/extensions.conf
[globals]
LIMIT=40

[internal]
exten => 820,1,Answer()
 same => n,Set(n=$[6*7])
 same => n,Set(path=2026-12-07)
 same => n,Set(name=Alice Smith)
 same => n,NoOp(n=${n} len=${LEN(${name})} year=${CUT(path,-,1)} month=${CUT(path,-,2)})
 same => n,NoOp(upper=${TOUPPER(${name})} replace=${STRREPLACE(name,Smith,Jones)} qty=${FIELDQTY(path,-)})
 same => n,NoOp(math=${MATH(7*6,int)} mod=$[17%5] cmp=$[3>2] if=${IF($[${n}>${LIMIT}]?large:small)})
 same => n,NoOp(date=${STRFTIME(1796606400,Asia/Tokyo,%Y/%m/%d %H:%M)})
 same => n,NoOp(regex=${REGEX("^[0-9]+$" ${EXTEN})} sub=${name:0:5} tail=${name:-5})
 same => n,NoOp(match=$["abc123" : "abc"] nomatch=$["xyz" : "abc"])
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
n=42 len=11 year=2026 month=12
upper=ALICE SMITH replace=Alice Jones qty=3
math=42 mod=2 cmp=1 if=large
date=2026/12/07 10:20
regex=1 sub=Alice tail=Smith
match=3 nomatch=0
```

| Function or form | Meaning |
|---|---|
| `${LEN(${name})}` | The length of the string (11) |
| `${TOUPPER(${name})}` | Convert to uppercase |
| `${CUT(path,-,1)}` | The first field of the value of `path` when split at `-` (2026) |
| `${STRREPLACE(name,Smith,Jones)}` | Replace `Smith` with `Jones` in the value of `name` |
| `${FIELDQTY(path,-)}` | How many fields the value of `path` has when split at `-` (3) |
| `${MATH(7*6,int)}` | Calculate and return an integer |
| `${IF(expression?true-value:false-value)}` | Choose a value by a condition |
| `${STRFTIME(seconds,timezone,format)}` | Turn a UNIX time into a date and time string |
| `${REGEX("pattern" string)}` | 1 if the string matches the pattern |
| `${name:0:5}`, `${name:-5}` | Substrings (5 characters from the start, 5 characters from the end) |

**Some functions take a value as an argument, and others take the name of a variable.** `LEN` and `TOUPPER` take a value, so to use the value of a variable you write `${LEN(${name})}`. `${LEN(name)}` gives the length of the four-character string `name` (4). `CUT`, `STRREPLACE`, and `FIELDQTY` take the name of a variable, so you write them without `${}`, as in `${CUT(path,-,1)}`. Check which kind a function takes in the arguments that `core show function <name>` describes.

The result of `MATH()` is a decimal unless you specify a type (`42.000000`). When you want an integer, specify `int` as the second argument or use an expression, `$[ ]`.

## Trying out values from the CLI

Without rewriting the dialplan, `dialplan eval function` evaluates a single function.

```console
$ asterisk -rx 'dialplan eval function LEN(abcde)'
Return Value: Success (0)
Result: 5
$ asterisk -rx 'dialplan eval function STRFTIME(1796606400,Asia/Tokyo,%Y-%m-%d)'
Return Value: Success (0)
Result: 2026-12-07
```

Only functions that need no values from a channel can be used. A function that reads a variable, such as `${CUT(path,-,1)}`, can be tried only inside a call that has the variable.

## Keeping functions from being abused

If you pass values that a caller can decide (the display name of the calling number, the digits entered) straight to a function that runs an external command, such as `SHELL()`, or to an application such as `System()`, unintended commands are executed. Always validate input from a phone before using it ([Dialplan pitfalls](../security/dialplan.md)).
