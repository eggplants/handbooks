# `Background()` and `WaitExten()`: branch on a key press

A phone line announces "Press 1 for sales, 2 for support", and the caller should be able to choose the destination with a key. In the dialplan, you build this by accepting key presses while the prompt plays and moving to the extension with the number of the key pressed.

## Accepting key presses

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 610,1,Answer()
 same => n,Background(demo-thanks)
 same => n,WaitExten(5)

exten => 1,1,Verbose(1,1 was pressed)
 same => n,Hangup()

exten => 2,1,Verbose(1,2 was pressed)
 same => n,Hangup()

exten => i,1,Verbose(1,invalid input)
 same => n,Hangup()

exten => t,1,Verbose(1,timed out)
 same => n,Hangup()
```

- `Background(demo-thanks)`: plays a sound. A key pressed while the sound plays is accepted on the spot and stops the sound.
- `WaitExten(5)`: after the sound ends, waits a further 5 seconds for a key.
- `1`, `2`: the dialplan moves, within the same context, to the extension with the same number as the key pressed.
- `i` (invalid): where the dialplan goes when no extension matches the number pressed.
- `t` (timeout): where the dialplan goes when it waited and nothing was pressed.

From alice's phone, call `610` and press `1` while the sound plays.

```console
$ grep -E 'Executing|app_verbose' /var/log/asterisk/full
[Dec  7 12:55:50] VERBOSE[50567][C-00000001] pbx.c: Executing [610@internal:1] Answer("PJSIP/alice-00000000", "") in new stack
[Dec  7 12:55:50] VERBOSE[50567][C-00000001] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000000", "demo-thanks") in new stack
[Dec  7 12:55:53] VERBOSE[50567][C-00000001] pbx.c: Executing [1@internal:1] Verbose("PJSIP/alice-00000000", "1,1 was pressed") in new stack
[Dec  7 12:55:53] VERBOSE[50567][C-00000001] app_verbose.c: 1 was pressed
[Dec  7 12:55:53] VERBOSE[50567][C-00000001] pbx.c: Executing [1@internal:2] Hangup("PJSIP/alice-00000000", "") in new stack
```

When `1` was pressed partway through `Background()`, the dialplan moved to `[1@internal:1]`. `Background()` stops the sound at that point.

## Invalid input and timeouts

Pressing a number that has no extension, such as `9`, moves to `i`.

```console
$ grep -E 'Executing|app_verbose' /var/log/asterisk/full
[Dec  7 12:55:55] VERBOSE[50581][C-00000002] pbx.c: Executing [610@internal:1] Answer("PJSIP/alice-00000001", "") in new stack
[Dec  7 12:55:55] VERBOSE[50581][C-00000002] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000001", "demo-thanks") in new stack
[Dec  7 12:55:57] VERBOSE[50581][C-00000002] pbx.c: Executing [i@internal:1] Verbose("PJSIP/alice-00000001", "1,invalid input") in new stack
[Dec  7 12:55:57] VERBOSE[50581][C-00000002] app_verbose.c: invalid input
[Dec  7 12:55:57] VERBOSE[50581][C-00000002] pbx.c: Executing [i@internal:2] Hangup("PJSIP/alice-00000001", "") in new stack
```

If you wait without pressing anything, the dialplan moves to `t` once the length of the sound plus the 5 seconds of `WaitExten(5)` has passed. Here `WaitExten(5)` is the last line of `610`.

```console
$ grep -E 'Executing|app_verbose' /var/log/asterisk/full
[Dec  7 12:55:59] VERBOSE[50594][C-00000003] pbx.c: Executing [610@internal:1] Answer("PJSIP/alice-00000002", "") in new stack
[Dec  7 12:55:59] VERBOSE[50594][C-00000003] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000002", "demo-thanks") in new stack
[Dec  7 12:56:05] VERBOSE[50594][C-00000003] pbx.c: Executing [610@internal:3] WaitExten("PJSIP/alice-00000002", "5") in new stack
[Dec  7 12:56:10] VERBOSE[50594][C-00000003] pbx.c: Executing [t@internal:1] Verbose("PJSIP/alice-00000002", "1,timed out") in new stack
[Dec  7 12:56:10] VERBOSE[50594][C-00000003] app_verbose.c: timed out
[Dec  7 12:56:10] VERBOSE[50594][C-00000003] pbx.c: Executing [t@internal:2] Hangup("PJSIP/alice-00000002", "") in new stack
```

**If a line follows `WaitExten()`, then after the timeout the dialplan goes on to that next line, not to `t`.** `t` is used when `WaitExten()` is the last line of its extension. [Building an auto attendant](../auto-attendant/build.md) uses the other approach: go on to the next line and write the return to the menu there.

**Without `i` and `t`, a call where the caller pressed the wrong key or pressed nothing is cut off silently in the middle of the prompt.** Cut off without a word, the caller cannot tell why. It is usual for `i` and `t` to play a prompt and return to the first prompt.

## `Goto()`: return to the start

`Goto(context,extension,priority)` moves to another place in the dialplan. The leading arguments can be omitted: `Goto(610,1)` keeps the context, and `Goto(1)` moves to priority 1 within the same extension. Returning from `i` and `t` to the first prompt looks like this.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 610,1,Answer()
 same => n(menu),Background(demo-thanks)
 same => n,WaitExten(5)

exten => 1,1,Verbose(1,1 was pressed)
 same => n,Hangup()

exten => 2,1,Verbose(1,2 was pressed)
 same => n,Hangup()

exten => i,1,Playback(pbx-invalid)
 same => n,Goto(610,menu)

exten => t,1,Goto(610,menu)
```

`same => n(menu),...` gives the next line the name `menu`. `Goto(610,menu)` moves to the line labeled `menu` in the extension `610`. With a label, you do not have to rewrite the destination when the line numbers change.

```console
$ grep -E 'Executing' /var/log/asterisk/full | grep -E 'BackGround|Playback|Goto|WaitExten'
[Dec  7 12:56:13] VERBOSE[50624][C-00000004] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000003", "demo-thanks") in new stack
[Dec  7 12:56:16] VERBOSE[50624][C-00000004] pbx.c: Executing [i@internal:1] Playback("PJSIP/alice-00000003", "pbx-invalid") in new stack
[Dec  7 12:56:20] VERBOSE[50624][C-00000004] pbx.c: Executing [i@internal:2] Goto("PJSIP/alice-00000003", "610,menu") in new stack
[Dec  7 12:56:20] VERBOSE[50624][C-00000004] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000003", "demo-thanks") in new stack
```

Pressing `9` played `pbx-invalid` (a sound that announces invalid input) and returned to `menu`, and the prompt played once more.
