# `GotoIf()` and `GotoIfTime()`: branch on a condition

You want to ring the phones of the staff during the day and send calls to voicemail at night. If bob does not answer, ring carol, and if bob answers and the call ends, do not ring carol. The destination in the dialplan changes with a condition.

## `GotoIf()`: branch on an expression

`GotoIf(expression?if-true:if-false)` moves to the first destination if the expression is true and to the second if it is false. Destinations are written in the same way as for `Goto()` (`[[context,]extension,]priority`) and can be labels. If you omit one of them, the dialplan does not move in that case and goes on to the next line.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 821,1,Set(x=${EXTEN})
 same => n,GotoIf($["${x}" = "821"]?yes:no)
 same => n(yes),NoOp(yes branch)
 same => n,Goto(end)
 same => n(no),NoOp(no branch)
 same => n(end),NoOp(end)
 same => n,Hangup()

exten => 824,1,Set(empty=)
 same => n,NoOp(a=${IF($[${empty} = "a"]?y:n)})
 same => n,NoOp(b=${IF($["${empty}" = "a"]?y:n)})
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
yes branch
end
```

The `yes` branch was executed, `Goto(end)` skipped the `no` branch, and execution went on to `end`.

When you compare the value of a variable as a string in an expression, enclose it in quotes, as in `"${x}"`. Check what happens with and without the quotes when the value is empty.

```console
$ bash -c "grep -E 'NoOp|WARNING' /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//; s/.*WARNING.[0-9]*.[^ ]* //' | cut -c1-110"
ast_expr2.fl: ast_yyerror():  syntax error: syntax error, unexpected '=', expecting $end; Input:
ast_expr2.fl: If you have questions, please refer to https://docs.asterisk.org/Configuration/Dialplan/Variable
a=
b=n
```

The line `a`, without quotes, gave the warning `syntax error: unexpected '='`, and its result was empty. With an empty value, the expression becomes `$[ = "a"]`, which has no left-hand side. The line `b`, with quotes, was evaluated as `$["" = "a"]` and came out false (`n`). **When you compare the value of a variable in an expression, always enclose it in quotes.**

## Branching on the result of a call

[`Dial()`: call an extension](../dialplan/dial.md) showed that when `Dial()` lines follow one another, the dialplan goes on to the next line even after a call has ended. Examine `${DIALSTATUS}`, and if the call was connected, end there.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 500,1,Dial(PJSIP/bob,4)
 same => n,GotoIf($["${DIALSTATUS}" = "ANSWER"]?done)
 same => n,Dial(PJSIP/carol,15)
 same => n(done),Hangup()
```

When bob answers and the call ends, carol is not rung. Here bob answers and then hangs up first.

```console
$ grep -E 'Executing|answered' /var/log/asterisk/full
[Dec  7 13:18:31] VERBOSE[55772][C-00000003] pbx.c: Executing [500@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,4") in new stack
[Dec  7 13:18:33] VERBOSE[55772][C-00000003] app_dial.c: PJSIP/bob-00000001 answered PJSIP/alice-00000000
```

After `Dial(PJSIP/bob,4)` was answered and ended, `GotoIf()` moved to `done`, and `Dial(PJSIP/carol,15)` was not executed.

## `GotoIfTime()`: branch on the time of day

`GotoIfTime(times,weekdays,mdays,months?if-true:if-false)` branches on whether the current time is in the specified range. Write the time like `9:00-18:00`, the days of the week like `mon-fri`, and the day and the month like `*` (all). The time is judged by the clock of the computer that runs Asterisk (`/etc/localtime`).

Try the behavior within business hours and outside them, with one window that covers the whole day and one that covers a single minute.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 822,1,GotoIfTime(00:00-23:59,*,*,*?open:closed)
 same => n(open),NoOp(within business hours now)
 same => n,Hangup()
 same => n(closed),NoOp(outside business hours now)
 same => n,Hangup()

exten => 823,1,GotoIfTime(00:00-00:01,*,*,*?open:closed)
 same => n(open),NoOp(within business hours now)
 same => n,Hangup()
 same => n(closed),NoOp(outside business hours now)
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
within business hours now
outside business hours now
```

`822`, which specifies the whole day, came out within business hours, and `823`, which covers only the one minute from midnight, came out outside business hours. Business hours can also be judged by switching contexts. Writing `include => context,times,weekdays,mdays,months` pulls in the context only during that time range. The time range is specified in the same format as for `GotoIfTime()`.

**The time is judged in the time zone of the computer that runs Asterisk.** If Asterisk runs on a server in a different time zone from the office, the business hours shift. Set `/etc/localtime` to the time zone of the office, as in this environment ([Directories and files: where configuration and sounds live](../architecture/files.md)). `GotoIfTime()` accepts a time zone as its fifth argument, and with it the result does not depend on the settings of the server.
