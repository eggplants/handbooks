# `Dial()`: call an extension

So far the dialplan has used `Dial(PJSIP/bob,30)`. What happens if the person called does not answer? What if the extension does not exist? And how do you ring two people at once?

## Syntax and the result of a call

```text
Dial(destination[&destination...],timeout,options)
```

A destination joins the channel type and the name of the extension with `/`, as in `PJSIP/bob`. The timeout is the number of seconds to keep ringing. If it is omitted, ringing continues until the other party answers or rejects the call.

When the ringing ends, `Dial()` puts the result in the channel variable `${DIALSTATUS}` and goes on to the next line. The values are as follows.

| `DIALSTATUS` | Meaning |
|---|---|
| `ANSWER` | The other party answered, and the call has ended |
| `NOANSWER` | The other party did not answer |
| `BUSY` | The other party was busy. This is when the other party's phone replied that it was busy |
| `CHANUNAVAIL` | The extension exists but cannot be reached now (it is not registered). Or the destination called does not exist |
| `CONGESTION` | The route is congested, or the other party does not respond |
| `CANCEL` | The caller hung up while the phone was ringing |

Check the results with the following dialplan.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Dial(PJSIP/bob,6)
 same => n,NoOp(DIALSTATUS=${DIALSTATUS})
 same => n,Hangup()

exten => 999,1,Dial(PJSIP/nobody,6)
 same => n,NoOp(DIALSTATUS=${DIALSTATUS})
 same => n,Hangup()
```

### When the other party does not answer

The phone of bob rings, but nobody answers.

```console
$ grep -E 'Dial|ringing|DIALSTATUS' /var/log/asterisk/full
[Dec  7 12:57:57] VERBOSE[51005][C-00000001] pbx.c: Executing [200@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,6") in new stack
[Dec  7 12:57:57] VERBOSE[51005][C-00000001] app_dial.c: PJSIP/bob-00000001 is ringing
[Dec  7 12:58:03] VERBOSE[51005][C-00000001] pbx.c: Executing [200@internal:2] NoOp("PJSIP/alice-00000000", "DIALSTATUS=NOANSWER") in new stack
```

`Dial()` stopped ringing after 6 seconds, and `DIALSTATUS` became `NOANSWER`.

### When the extension called does not exist

```console
$ grep -E 'Dial|NOTICE|DIALSTATUS' /var/log/asterisk/full
[Dec  7 12:58:07] VERBOSE[51020][C-00000002] pbx.c: Executing [999@internal:1] Dial("PJSIP/alice-00000002", "PJSIP/nobody,6") in new stack
[Dec  7 12:58:07] NOTICE[51020][C-00000002] app_dial.c: Unable to create channel of type 'PJSIP' (cause 3 - No route to destination)
[Dec  7 12:58:07] VERBOSE[51020][C-00000002] pbx.c: Executing [999@internal:2] NoOp("PJSIP/alice-00000002", "DIALSTATUS=CHANUNAVAIL") in new stack
```

No `endpoint` corresponds to `PJSIP/nobody`, so no channel could be created, and the result was `CHANUNAVAIL` at once. The result is the same when the `endpoint` exists but its phone is not registered. **A misspelled destination gives the same `CHANUNAVAIL`.** When a call fails, first check the name and the state of the destination with `pjsip show endpoints`.

## `&`: ring several extensions at once

Joining destinations with `&` rings all of them at once and connects the first one that answers. Ringing stops for the others at that moment.

```ini

exten => 400,1,Dial(PJSIP/bob&PJSIP/carol,15)
 same => n,NoOp(DIALSTATUS=${DIALSTATUS})
 same => n,Hangup()
```

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000003                                             400@internal:1                   Ring    Dial(PJSIP/bob&PJSIP/carol,15)
PJSIP/bob-00000004                                               400@internal:1                   Ringing AppDial((Outgoing Line))
PJSIP/carol-00000005                                             400@internal:1                   Ringing AppDial((Outgoing Line))
3 active channels
1 active call
3 calls processed
```

Besides alice's channel, there is one channel toward bob and one toward carol, and both are `Ringing`. Then carol answers.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000003                                             400@internal:1                   Up      Dial(PJSIP/bob&PJSIP/carol,15)
PJSIP/carol-00000005                                             (None)                           Up      AppDial((Outgoing Line))
2 active channels
1 active call
3 calls processed
$ grep -E 'ringing|answered' /var/log/asterisk/full
[Dec  7 12:58:09] VERBOSE[51049][C-00000003] app_dial.c: PJSIP/bob-00000004 is ringing
[Dec  7 12:58:09] VERBOSE[51049][C-00000003] app_dial.c: PJSIP/carol-00000005 is ringing
[Dec  7 12:58:12] VERBOSE[51049][C-00000003] app_dial.c: PJSIP/carol-00000005 answered PJSIP/alice-00000003
```

At the moment carol answered, the channel toward bob disappeared. This is the basic form of a ring group, which rings several extensions at once for an incoming call.

## Ringing in turn

When `Dial()` lines follow one another, the next one rings after the previous `Dial()` ends. The following rings bob for 4 seconds and, if there is no answer, rings carol.

```ini

exten => 500,1,Dial(PJSIP/bob,4)
 same => n,Dial(PJSIP/carol,15)
 same => n,Hangup()
```

```console
$ grep -E 'Executing|ringing|answered' /var/log/asterisk/full
[Dec  7 12:58:15] VERBOSE[51094][C-00000004] pbx.c: Executing [500@internal:1] Dial("PJSIP/alice-00000006", "PJSIP/bob,4") in new stack
[Dec  7 12:58:15] VERBOSE[51094][C-00000004] app_dial.c: PJSIP/bob-00000007 is ringing
[Dec  7 12:58:19] VERBOSE[51094][C-00000004] pbx.c: Executing [500@internal:2] Dial("PJSIP/alice-00000006", "PJSIP/carol,15") in new stack
[Dec  7 12:58:19] VERBOSE[51094][C-00000004] app_dial.c: PJSIP/carol-00000008 is ringing
[Dec  7 12:58:22] VERBOSE[51094][C-00000004] app_dial.c: PJSIP/carol-00000008 answered PJSIP/alice-00000006
```

When bob did not answer within 4 seconds, the `Dial()` on the second line rang carol, and carol answered.

**The line after `Dial()` is also executed after the other party answered and the call ended.** If the called party hangs up first, the caller is still on the line, so the example above goes on to ring carol. To hang up without going on once a call has ended, examine `DIALSTATUS` and branch ([`GotoIf()` and `GotoIfTime()`: branch on a condition](../dialplan-advanced/branching.md)).

## Options

Options listed in the third argument change the behavior of `Dial()`. Some options allow the calling side in-call features such as transfer and recording, some limit the length of a call, some run a subroutine before or after ringing, and there are more. `core show application Dial` lists them all.

```console
$ asterisk -rx 'core show application Dial' | sed -n 1,12p

  -= Info about Application 'Dial' =-

[Synopsis]
Attempt to connect to another device or endpoint and bridge the call.

[Provided By]
app_dial

[Since]
0.1.0
```
