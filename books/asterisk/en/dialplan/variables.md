# Variables

When a dialplan needs to use the caller's number partway through a prompt, or you want to write the company name in one place, use variables. Referring to a variable as `${name}` replaces the reference with its value.

## Channel variables: `Set()`

`Set(name=value)` puts a value in a variable of the channel. The value is valid only inside that channel, until the call ends.

```ini
; /etc/asterisk/extensions.conf
[globals]
COMPANY=Acme

[internal]
exten => 700,1,Answer()
 same => n,Set(greeting=Hello)
 same => n,NoOp(${greeting} ${COMPANY} ${EXTEN} ${CALLERID(num)} ${CHANNEL})
 same => n,Wait(10)
```

```console
$ grep NoOp /var/log/asterisk/full
[Dec  7 12:59:11] VERBOSE[51309][C-00000001] pbx.c: Executing [700@internal:3] NoOp("PJSIP/alice-00000000", "Hello Acme 700 alice PJSIP/alice-00000000") in new stack
```

`${greeting}` was replaced by `Hello`, `${COMPANY}` by the `Acme` written in `[globals]`, and `${EXTEN}` by `700`, the number dialed. `${CALLERID(num)}` is the caller's number, which is the name of alice's extension (`alice`). `${CHANNEL}` is the name of this channel.

Variables that Asterisk provides in advance, such as `${EXTEN}` and `${CHANNEL}`, are called built-in variables. `CALLERID(num)` is not a variable but a function, and the name in the parentheses specifies which item to retrieve ([Expressions and dialplan functions](../dialplan-advanced/expressions.md)).

`core show channel` shows the variables that a channel in a call holds.

```console
$ asterisk -rx 'core show channel PJSIP/alice-00000000' | sed -n '/Variables:/,/CDR Variables/p' | grep -v 'CDR Variables'
      Variables:
greeting=Hello
SIPDOMAIN=192.168.50.10
```

`greeting=Hello` is there as a variable of this channel.

## Global variables

A variable written in `[globals]` can be referenced from any channel, with the same value. To change the value inside the dialplan, use `Set(GLOBAL(name)=value)`. Make global variables of the values that the dialplan uses in several places, such as the company name or an outside line number that changes often, and write them in one place.

## `__`: inherit into the channels being called

A variable set with `Set(name=value)` is not inherited by the channel of the other party that `Dial()` creates. To have it inherited, put `_` (one) or `__` (two) before the name. With one, it is inherited only by the channels created directly from the current channel. With two, it is inherited by those channels and by every channel created from them onward.

```ini

exten => 701,1,Set(local=1)
 same => n,Set(__badge=staff)
 same => n,Dial(PJSIP/bob,20)
```

```console
$ bash -c "for c in PJSIP/alice-00000001 PJSIP/bob-00000002; do echo \"== \$c\"; asterisk -rx \"core show channel \$c\" | grep -E '^(badge|local)='; done"
== PJSIP/alice-00000001
badge=staff
local=1
== PJSIP/bob-00000002
badge=staff
```

`badge` is in alice's channel and also in the channel on bob's side that `Dial()` created. `local` is only in alice's channel. Use `__` when information about the caller is also needed beyond `Dial()`.
