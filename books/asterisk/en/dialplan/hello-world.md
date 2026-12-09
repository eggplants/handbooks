# `Answer()` / `Playback()` / `Hangup()`: the first dialplan

Run the shortest dialplan that lets a phone hear something.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

When alice calls `600`, `hello-world` plays. The log records the three applications being executed.

```console
$ grep -E 'Executing|Playing' /var/log/asterisk/full
[Dec  7 12:54:59] VERBOSE[50324][C-00000001] pbx.c: Executing [600@internal:1] Answer("PJSIP/alice-00000000", "") in new stack
[Dec  7 12:54:59] VERBOSE[50324][C-00000001] pbx.c: Executing [600@internal:2] Playback("PJSIP/alice-00000000", "hello-world") in new stack
[Dec  7 12:54:59] VERBOSE[50324][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'hello-world.ulaw' (language 'en')
[Dec  7 12:55:00] VERBOSE[50324][C-00000001] pbx.c: Executing [600@internal:3] Hangup("PJSIP/alice-00000000", "") in new stack
```

## `Answer()`: answer the call

`Answer()` answers a call that has not been answered yet. If the call is already answered, it does nothing. Once Asterisk answers, the call begins on the phone's side. `Playback()` answers by itself unless you give it an option, so the dialplan works without `Answer()`. Write `Answer()` anyway, to record where in the dialplan the call is answered.

## `Playback()`: play a sound file

`Playback()` takes the file name without its extension as its argument. `Playing 'hello-world.ulaw' (language 'en')` in the log shows that `/var/lib/asterisk/sounds/en/hello-world.ulaw` was played. When several formats exist under the same name (`.ulaw`, `.gsm`, `.wav`), the format that fits the codec of the channel is chosen.

Joining names with `&` plays them one after another. If a file does not exist, `Playback()` fails and `${PLAYBACKSTATUS}` is set to `FAILED`.

```console
$ bash -c "ls /var/lib/asterisk/sounds/en/ | grep -E '^(hello-world|demo-thanks|demo-instruct)\\.'"
demo-instruct.gsm
demo-instruct.ulaw
demo-thanks.gsm
demo-thanks.ulaw
hello-world.gsm
hello-world.ulaw
```

`Playback(hello-world&demo-thanks)` plays the two in succession. `core show sounds` lists the sound files.

## `Hangup()`: hang up

`Hangup()` ends the call. When execution reaches the end of the dialplan, Asterisk hangs up the channel automatically, so the dialplan works without the final `Hangup()`. Writing it, though, shows the intent to end there.

## `NoOp()` and `Verbose()` for checking behavior

To check the value of a variable or the result of a branch partway through a dialplan, use `NoOp()` or `Verbose()`. Neither does anything to the call. Both emit a message.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()

exten => 603,1,NoOp(alice dialed 603)
 same => n,Verbose(1,This line appears when the verbose level is 1 or higher)
 same => n,Hangup()
```

```console
$ grep -E 'NoOp|Verbose|verbose' /var/log/asterisk/full
[Dec  7 12:55:02] VERBOSE[50362][C-00000002] pbx.c: Executing [603@internal:1] NoOp("PJSIP/alice-00000001", "alice dialed 603") in new stack
[Dec  7 12:55:02] VERBOSE[50362][C-00000002] pbx.c: Executing [603@internal:2] Verbose("PJSIP/alice-00000001", "1,This line appears when the verbose level is 1 or higher") in new stack
[Dec  7 12:55:02] VERBOSE[50362][C-00000002] app_verbose.c: This line appears when the verbose level is 1 or higher
```

`NoOp()` is an application that does nothing, and its argument appears in the execution log (`Executing [603@internal:1] NoOp(...)`). `Verbose()` takes the level at which to emit the message as its first argument and the message as its second. If you use a variable as an argument, its value appears in the log, which makes these applications handy for checking how a dialplan behaves ([Variables](variables.md)).
