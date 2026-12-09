# Hints and extension states

You want other parts of Asterisk (the lamps of phones, branches in the dialplan) to know whether alice's extension is on a call or free.

## `hint`: tie a device to an extension number

When you write `exten => extension-number,hint,device` in the dialplan, the state of that extension number is derived from the state of the device.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,hint,PJSIP/alice
exten => 100,1,Dial(PJSIP/alice,20)
exten => 200,hint,PJSIP/bob
exten => 200,1,Dial(PJSIP/bob,20)
exten => 300,hint,PJSIP/carol&Custom:lunch
exten => 300,1,Dial(PJSIP/carol,20)
```

The hint of `300` joins two devices with `&`, and if either is in use, the extension is treated as in use. `Custom:lunch` is a device whose state you decide yourself, explained later.

```console
$ asterisk -rx 'core show hints'

    -= Registered Asterisk Dial Plan Hints =-
100@internal                  : PJSIP/alice                                                   State:Idle            Presence:not_set         Watchers  1
200@internal                  : PJSIP/bob                                                     State:Idle            Presence:not_set         Watchers  1
300@internal                  : PJSIP/carol&Custom:lunch                                      State:Idle            Presence:not_set         Watchers  1
----------------
- 3 hints registered
```

The three hints are `Idle`. `Watchers` is the number of parties subscribed to changes in the state of the hint. The lamps of phones and other modules are counted.

## State changes during a call

Watch the states change from alice calling bob to bob answering.

```console
$ bash -c "asterisk -rx 'core show hints' | grep -E '^(100|200)'"
100@internal                  : PJSIP/alice                                                   State:InUse           Presence:not_set         Watchers  1
200@internal                  : PJSIP/bob                                                     State:Ringing         Presence:not_set         Watchers  1
```

```console
$ bash -c "asterisk -rx 'core show hints' | grep -E '^(100|200)'"
100@internal                  : PJSIP/alice                                                   State:InUse           Presence:not_set         Watchers  1
200@internal                  : PJSIP/bob                                                     State:InUse           Presence:not_set         Watchers  1
```

The state of alice is `InUse` both while calling and during the call. The state of bob is `Ringing` while the phone rings and becomes `InUse` on answering. If the receptionist's phone subscribes to these hints, its lamps show whether a colleague is on the phone.

The state of an extension can also be read from the dialplan with `EXTENSION_STATE(200@internal)`. For example, `GotoIf($["${EXTENSION_STATE(200@internal)}" = "INUSE"]?busy)` branches to other handling when the other party is busy.

## `Custom:` devices: states you decide yourself

To represent a state that is not tied to a phone ("at lunch", "in a meeting"), use a `Custom:name` device. Change its value with `Set()` on `DEVICE_STATE(Custom:name)` in the dialplan, or with `devstate change` in the CLI.

```console
$ asterisk -rx 'devstate change Custom:lunch INUSE'
Changing lunch to INUSE
$ bash -c "asterisk -rx 'core show hints' | grep -E '^300'"
300@internal                  : PJSIP/carol&Custom:lunch                                      State:InUse           Presence:not_set         Watchers  1
```

The hint of `300` became `InUse` because `Custom:lunch` is `INUSE`, even though carol's phone is free. Use this device when you want a lamp to show "at lunch".

```console
$ asterisk -rx 'devstate change Custom:lunch NOT_INUSE'
Changing lunch to NOT_INUSE
```

## Showing the state on the lamp of a phone

For a phone to display the state of a hint, the phone has to subscribe to the hint. The subscription is made with a SIP `SUBSCRIBE` (Event: `dialog`), and on the Asterisk side `res_pjsip_exten_state` answers it. `allow_subscribe` in the `endpoint` is enabled by default, and the extensions to monitor are set on the subscribing phone. The phone in the environment of this book (baresip) does not support this subscription, so the lamp display was not verified by running it.

The state of a hint can also be used, through `Dial()` options, in how phones are rung. The states of queue members are derived from device states too ([Tuning a queue](../queues/advanced.md)).
