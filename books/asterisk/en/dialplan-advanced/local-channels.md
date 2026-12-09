# `Local` channels: split one call into two

You want to use, as a destination of `Dial()`, a way of ringing that is gathered under one number, such as "ringing 100 rings several extensions in turn, as the dialplan decides". What you can write as a destination of `Dial()` is a channel. `Local` channels exist so that an extension of the dialplan can be called like a channel.

## `Local/extension@context`

`Dial(Local/841@internal)` calls `841` in `[internal]` as if it were a phone. When it is called, a `Local` channel splits into two (`;1` and `;2`). The `;2` side executes `841` in the dialplan, and the `;1` side is tied to the calling side.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 840,1,Dial(Local/841@internal/n,20)
 same => n,Hangup()
exten => 841,1,NoOp(Running ${EXTEN} on the far side of Local)
 same => n,Answer()
 same => n,Wait(20)
```

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
Local/841@internal-00000000;2                                    841@internal:3                   Up      Wait(20)
Local/841@internal-00000000;1                                    (None)                           Up      AppDial((Outgoing Line))
PJSIP/alice-00000000                                             840@internal:1                   Up      Dial(Local/841@internal/n,20)
3 active channels
2 active calls
2 calls processed
```

Besides alice's channel, there are two more, `Local/841@internal-…;1` and `;2`. The `;2` side is executing `Wait(20)` of `841` in the dialplan. `;1` is the other party of alice's `Dial()`. In other words, alice's call is connected to one extension of the dialplan by way of the two `Local` channels.

## Optimization and `/n`

If `Dial(PJSIP/bob)` is then executed inside the `Local` channel, `;2` talks to bob. Once the call has started, the two `Local` channels just sit in the middle and serve no purpose. By default, when the call starts, Asterisk removes the two and connects alice and bob directly (optimization).

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Dial(PJSIP/bob,20)
exten => 850,1,Dial(Local/200@internal,20)
exten => 851,1,Dial(Local/200@internal/n,20)
```

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000001                                             850@internal:1                   Up      Dial(Local/200@internal,20)
PJSIP/bob-00000002                                               (None)                           Up      AppDial((Outgoing Line))
2 active channels
1 active call
4 calls processed
```

`850` is in the optimized state: the `Local` channels are gone, and only the two channels of alice and bob remain. Adding `/n` to the destination of `Dial()` turns the optimization off.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
Local/200@internal-00000002;2                                    200@internal:1                   Up      Dial(PJSIP/bob,20)
Local/200@internal-00000002;1                                    (None)                           Up      AppDial((Outgoing Line))
PJSIP/alice-00000003                                             851@internal:1                   Up      Dial(Local/200@internal/n,20)
PJSIP/bob-00000004                                               (None)                           Up      AppDial((Outgoing Line))
4 active channels
2 active calls
6 calls processed
```

With `851`, four channels remain, including the two `Local` ones. The dialplan on the `;2` side keeps running until the end of the call. If you want to do some processing at the end of a call (logging or cleanup), add `/n` to keep the `Local` channels.

## When to use them

- List several extensions in `Dial()`, each as one destination (`Dial(Local/100@a&Local/200@b)`).
- Have a call originated from outside (`channel originate Local/...`, call files, `Originate` in AMI). `Local` is used so that the dialplan decides whom to ring ([Call files and AMI](../ami/README.md)).
- Put dialplan processing in front of queue members ([Tuning a queue](../queues/advanced.md)).
