# Outbound and inbound calls

The trunk is connected. Next, decide how numbers are written when an extension calls out, and which extension rings for a call from outside.

## Writing the dialplan

Put extensions and outside lines in separate contexts. Calls from the internal phones are handled in `[internal]`, and calls from the provider in `[from-itsp]` (the `context` of each `endpoint` in `pjsip.conf` decided this).

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => 300,1,Dial(PJSIP/carol,30)
exten => _0XXXXXXX,1,Dial(PJSIP/${EXTEN:1}@itsp,8)
 same => n,NoOp(DIALSTATUS=${DIALSTATUS})
 same => n,Hangup()

[from-itsp]
exten => 5550100,1,Dial(PJSIP/alice&PJSIP/bob,30)
 same => n,Hangup()
exten => _X.,1,NoOp(unknown number ${EXTEN})
 same => n,Hangup()
```

## Calling out: choose the outside line with a leading `0`

The scheme here is that extension numbers have three digits (`100`, `200`, `300`), and to reach an outside line you dial `0` followed by the other party's number (seven digits). `_0XXXXXXX` is a pattern that matches `0` followed by seven digits, and `${EXTEN:1}` drops the leading `0` before the number is passed to the provider. This is where the `${EXTEN:1}` described in [Pattern matching](../dialplan/patterns.md) is put to use.

From alice's phone, call `05550123`.

```console
$ grep -E 'Executing|answered' /var/log/asterisk/full
[Dec  7 13:05:07] VERBOSE[52822][C-00000001] pbx.c: Executing [05550123@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/5550123@itsp,8") in new stack
[Dec  7 13:05:07] VERBOSE[52822][C-00000001] app_dial.c: PJSIP/itsp-00000001 answered PJSIP/alice-00000000
$ grep -E 'NoOp' /var/log/asterisk/full
[Dec  7 13:05:07] VERBOSE[28512][C-00000001] pbx.c: Executing [5550123@from-acme:1] NoOp("PJSIP/acme-00000000", "5550123 from acme, caller acme") in new stack
```

`5550123`, without the leading `0`, arrives at the provider side. **With a narrow number pattern, numbers with a different number of digits never go out to the outside line in the first place.** For example, a number with too few digits, such as `0123`, does not match `_0XXXXXXX` and is rejected with `extension not found`. If you write the pattern for outside calls broadly (like `_0.`), even misdialed numbers are sent to the provider, and you can be charged for them.

## Calls from outside: choose the extension by number

The provider puts the number that the call is addressed to (the DID) in the destination of the `INVITE`. Write the extensions of `[from-itsp]` with that number. When a call arrives for `5550100`, ring alice and bob at once.

Place a call to `5550100` from the provider side.

```console
$ asterisk -rx 'channel originate PJSIP/5550100@acme application Playback hello-world'
```

```console
$ grep -E 'Executing|ringing|answered' /var/log/asterisk/full
[Dec  7 13:05:12] VERBOSE[52837][C-00000002] pbx.c: Executing [5550100@from-itsp:1] Dial("PJSIP/itsp-00000002", "PJSIP/alice&PJSIP/bob,30") in new stack
[Dec  7 13:05:12] VERBOSE[52837][C-00000002] app_dial.c: PJSIP/alice-00000003 is ringing
[Dec  7 13:05:12] VERBOSE[52837][C-00000002] app_dial.c: PJSIP/bob-00000004 is ringing
[Dec  7 13:05:12] VERBOSE[52837][C-00000002] app_dial.c: PJSIP/alice-00000003 answered PJSIP/itsp-00000002
```

`Dial()` was executed at `[5550100@from-itsp:1]`, and alice and bob were rung at once. The phone of alice answers automatically, and alice hears the `Playback` from the provider side.

## When a call arrives for an unknown number

Calls to numbers you have no contract for, or to mistyped numbers, are caught by the `_X.` line. Here it leaves a log entry and hangs up.

```console
$ asterisk -rx 'channel originate PJSIP/5550999@acme application Wait 3'
```

```console
$ grep -E 'NoOp|Hangup' /var/log/asterisk/full
[Dec  7 13:05:15] VERBOSE[52851][C-00000003] pbx.c: Executing [5550999@from-itsp:1] NoOp("PJSIP/itsp-00000005", "unknown number 5550999") in new stack
[Dec  7 13:05:15] VERBOSE[52851][C-00000003] pbx.c: Executing [5550999@from-itsp:2] Hangup("PJSIP/itsp-00000005", "") in new stack
```

Without `_X.`, an `extension not found` entry is logged and the call is rejected. Some sites play a prompt in addition to logging.

## When the provider does not respond

What happens to an outbound call if the provider's server is down? Stop `itsp` and call again.

```console
$ grep -E 'Executing|NOTICE|WARNING' /var/log/asterisk/full
[Dec  7 13:06:24] VERBOSE[53038][C-00000001] pbx.c: Executing [05550123@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/5550123@itsp,8") in new stack
[Dec  7 13:06:32] VERBOSE[53038][C-00000001] pbx.c: Executing [05550123@internal:2] NoOp("PJSIP/alice-00000000", "DIALSTATUS=NOANSWER") in new stack
[Dec  7 13:06:32] VERBOSE[53038][C-00000001] pbx.c: Executing [05550123@internal:3] Hangup("PJSIP/alice-00000000", "") in new stack
```

`Dial()` waited 8 seconds and returned with `DIALSTATUS=NOANSWER`. **When no reply comes from the provider, `Dial()` returns `NOANSWER`, not `CHANUNAVAIL`.** You cannot tell a stopped provider server or a broken network apart from `NOANSWER` (the other party did not answer). Check the state of the registration with `pjsip show registrations`. After a while the refresh of the registration fails too, and the `full` log shows `No response received from ... on registration attempt`.

## Caller ID

The caller ID sent to the provider can be changed with `callerid` in the `endpoint` or with `Set(CALLERID(num)=number)` in the dialplan. The caller IDs that the provider accepts, however, are fixed by the contract. If you send a number that differs from the contract, the call may be rejected or the number rewritten. Follow the form that the provider specifies (the `From` header or the `P-Asserted-Identity` header). The stand-in provider of this book has no such restriction, so this was not verified by running it.
