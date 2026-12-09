# Device states

You want the screen of the receptionist's phone to show whether a colleague's extension is on a call or free. This is the lamp feature called BLF (Busy Lamp Field). What lies behind the lamp is what Asterisk calls "device states" and "extension states (hints)".

A device state describes what one channel, such as `PJSIP/alice`, is doing now. It has six main values: not in use (`NOT_INUSE`), in a call (`INUSE`), busy (`BUSY`), ringing (`RINGING`), unreachable (`UNAVAILABLE`), and invalid (`INVALID`). For each extension number, you write in the dialplan which device's state to watch. That is a hint.

The following function reads a device state.

```console
$ asterisk -rx 'dialplan eval function DEVICE_STATE(PJSIP/alice)'
Return Value: Success (0)
Result: NOT_INUSE
```

If the phone is registered and has no call, `NOT_INUSE` is returned.
