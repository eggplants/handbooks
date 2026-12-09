# Pattern matching

With a hundred extensions, writing the hundred lines from `exten => 100,...` to `exten => 199,...` is not practical. You also want rules like those for outside numbers, where only the leading digits are fixed and anything may follow. With a number pattern, one line covers many numbers.

## Writing patterns

When a number starts with `_`, the line is treated as a pattern.

| Symbol | Meaning |
|---|---|
| `X` | One digit from 0 to 9 |
| `Z` | One digit from 1 to 9 |
| `N` | One digit from 2 to 9 |
| `[1-5]`, `[135]` | One of the digits in the brackets (a range or a list) |
| `.` | One or more characters of any kind |
| `!` | Zero or more characters of any kind |

`_1XX` matches the three-digit numbers from 100 to 199, and `_9X.` matches numbers that start with 9 and one digit and have one or more characters after them.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,NoOp(exact ${EXTEN})
exten => _1XX,1,NoOp(1XX ${EXTEN})
exten => _[2-5]XX,1,NoOp(2-5XX ${EXTEN})
exten => _9X.,1,NoOp(outbound ${EXTEN} -> ${EXTEN:1})
exten => _0Z.,1,NoOp(zero ${EXTEN})
exten => _N.,1,NoOp(N. ${EXTEN})
```

`dialplan show <number>@<context>` prints every line that matches the number.

```console
$ asterisk -rx 'dialplan show 100@internal'
[ Context 'internal' created by 'pbx_config' ]
  '100' =>          1. NoOp(exact ${EXTEN})                       [extensions.conf:3]
  '_1XX' =>         1. NoOp(1XX ${EXTEN})                         [extensions.conf:4]

-= 2 extensions (2 priorities) in 1 context. =-
$ asterisk -rx 'dialplan show 350@internal'
[ Context 'internal' created by 'pbx_config' ]
  '_[2-5]XX' =>     1. NoOp(2-5XX ${EXTEN})                       [extensions.conf:5]
  '_N.' =>          1. NoOp(N. ${EXTEN})                          [extensions.conf:8]

-= 2 extensions (2 priorities) in 1 context. =-
$ asterisk -rx 'dialplan show 9005551234@internal'
[ Context 'internal' created by 'pbx_config' ]
  '_9X.' =>         1. NoOp(outbound ${EXTEN} -> ${EXTEN:1})      [extensions.conf:6]
  '_N.' =>          1. NoOp(N. ${EXTEN})                          [extensions.conf:8]

-= 2 extensions (2 priorities) in 1 context. =-
```

## When several lines match

`100` matches both `100` (an exact match) and `_1XX`. `350` matches both `_[2-5]XX` and `_N.`. In practice, the more specific pattern takes precedence. The exact match `100` wins over `_1XX`, and `_[2-5]XX` wins over `_N.`. The order in which `dialplan show` prints the lines is the order of precedence.

Check by placing real calls.

```console
$ grep 'NoOp' /var/log/asterisk/full
[Dec  7 13:00:02] VERBOSE[51575][C-00000001] pbx.c: Executing [100@internal:1] NoOp("PJSIP/alice-00000000", "exact 100") in new stack
[Dec  7 13:00:04] VERBOSE[51576][C-00000002] pbx.c: Executing [350@internal:1] NoOp("PJSIP/alice-00000001", "2-5XX 350") in new stack
[Dec  7 13:00:06] VERBOSE[51577][C-00000003] pbx.c: Executing [9005551234@internal:1] NoOp("PJSIP/alice-00000002", "outbound 9005551234 -> 005551234") in new stack
```

For `100` the exact-match line was executed, for `350` the `_[2-5]XX` line, and for `9005551234` the `_9X.` line.

## `${EXTEN:1}`: take part of the number

Some sites have users dial a leading `9` to get an outside line. The `9` is a signal to use an outside line, and the number actually passed to the outside line does not need it. `${EXTEN:1}` takes what remains of `${EXTEN}` after skipping its first character (the string with one character dropped from the front). `9005551234` becomes `005551234` (the right side of `->` above). A second number specifies the length to take, as in `${EXTEN:2:3}`. [Outbound and inbound calls](../trunks/routing.md) uses this notation.

## Cautions when writing patterns

**A pattern that is too broad matches numbers you did not intend.** If you put a pattern that matches anything, such as `_N.`, in a context that can call from extensions to outside lines, misdialed calls go out over the outside line too. For patterns that permit calls to outside lines, narrow the number of digits and the leading digits as far as you can.
