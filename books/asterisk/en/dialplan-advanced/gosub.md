# `Gosub()`: use subroutines

You are copying the same steps into the dialplan of one number after another: a few lines such as "log the call, then ring the extension". When copied lines need fixing, every copy has to be fixed. A subroutine gathers such repetition in one place.

## How to write one

A subroutine is written as an ordinary extension. By convention it goes in a context reserved for subroutines, with `s` as the extension name. The caller uses `Gosub(context,extension,priority(arguments,...))`. Inside the subroutine, the arguments are read as `${ARG1}`, `${ARG2}`, and so on, and the number of arguments as `${ARGC}`. `Return()` goes back to the line after the place of the call.

```ini
; /etc/asterisk/extensions.conf
[sub-greet]
exten => s,1,NoOp(subroutine: arg1=${ARG1} arg2=${ARG2} argc=${ARGC})
 same => n,Return(done-${ARG1})

[internal]
exten => 830,1,Gosub(sub-greet,s,1(Alice,Bob))
 same => n,NoOp(return value is ${GOSUB_RETVAL})
 same => n,Hangup()
```

A value passed to `Return()` can be read on the calling side as `${GOSUB_RETVAL}`.

```console
$ bash -c "grep -E 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | grep -E 'Gosub|sub-greet|830@internal:2' | sed 's/(\"[^\"]*\", /(/; s/ in new stack//'"
[830@internal:1] Gosub("sub-greet,s,1(Alice,Bob)")
[s@sub-greet:1] NoOp("subroutine: arg1=Alice arg2=Bob argc=2")
[s@sub-greet:2] Return("done-Alice")
[830@internal:2] NoOp("return value is done-Alice")
```

The `Gosub()` of `830` moved to line 1 of `s` in `sub-greet`, where `ARG1` was `Alice`, `ARG2` was `Bob`, and `ARGC` was 2. `Return(done-Alice)` went back to the line after the place of the call (`830@internal:2`), and `GOSUB_RETVAL` is `done-Alice`.

## Conditional calls

`GosubIf(expression?call-if-true:call-if-false)` chooses the subroutine to call by an expression. As in `GosubIf($[${DIALSTATUS}=NOANSWER]?sub-vm,s,1(200))`, you can leave the handling that depends on the result of `Dial()` to a subroutine.

## Running a subroutine before or after `Dial()`

The `Dial()` option `U(subroutine^arguments)` runs a subroutine on the channel of the called party right after the called party answers. `B(...)` runs one before the call on the calling side, and `b(...)` runs one before the other side is rung. If you write steps such as logging the start of a call or starting a recording in a subroutine, every line that uses `Dial()` can call the same steps. `core show application Dial` describes all the options of `Dial()`.

## The removal of `Macro()`

Some old configurations write subroutines with `Macro()`. `Macro()` was removed in Asterisk 21 ([Migrating from older versions](../appendix/migration.md)). It cannot be used in 24, so rewrite it with `Gosub()`. `Macro(name,arguments)` called `s` in the context `[macro-name]`. Replace it with `Gosub(sub-name,s,1(arguments))` and `Return()`. The arguments are read in the same way, as `${ARG1}`.
