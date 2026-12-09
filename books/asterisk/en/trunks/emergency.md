# Emergency numbers

Emergency numbers such as 110 and 119 (in Japan) must reliably go out when someone dials them. They must not get lost among the extension numbers, or fail to connect because someone forgot the leading `0` for an outside line.

## Giving emergency calls top priority

Write the emergency numbers as extensions that pass the number to the outside line unchanged, without the leading `0`. An exact-match extension takes precedence over patterns, so no other pattern gets in the way.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => _0XXXXXXX,1,Dial(PJSIP/${EXTEN:1}@itsp,8)
 same => n,Hangup()

; Emergency calls. Pass the number to the provider as it is
exten => 110,1,Dial(PJSIP/${EXTEN}@itsp,60)
 same => n,Hangup()
exten => 118,1,Dial(PJSIP/${EXTEN}@itsp,60)
 same => n,Hangup()
exten => 119,1,Dial(PJSIP/${EXTEN}@itsp,60)
 same => n,Hangup()
```

Add extensions that accept the numbers on the provider side as well, and check. This `itsp` is not a real emergency service. It is a fake for checking the behavior.

```ini
; itsp: /etc/asterisk/extensions.conf
[from-acme]
exten => _5550XXX,1,NoOp(${EXTEN} from acme)
 same => n,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
exten => _11X,1,NoOp(emergency call test ${EXTEN})
 same => n,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

```console
$ grep -E 'Executing|answered' /var/log/asterisk/full
[Dec  7 13:08:17] VERBOSE[53485][C-00000001] pbx.c: Executing [119@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/119@itsp,60") in new stack
[Dec  7 13:08:17] VERBOSE[53485][C-00000001] app_dial.c: PJSIP/itsp-00000001 answered PJSIP/alice-00000000
$ grep -E 'NoOp' /var/log/asterisk/full
[Dec  7 13:08:17] VERBOSE[29261][C-00000001] pbx.c: Executing [119@from-acme:1] NoOp("PJSIP/acme-00000000", "emergency call test 119") in new stack
```

When alice dialed `119`, it reached the provider as `119`, with no leading `0` added.

**Never run this check with a real emergency number.** The `119` that was run has its destination fixed by `Dial(PJSIP/${EXTEN}@itsp)` so that it goes to the fake provider `itsp`. If you test on a PBX connected to a real provider, the call goes to the actual emergency service.

## Things to consider in operation

The dialplan alone does not make emergency calling work.

- Check whether the provider supports emergency numbers under your contract. Some IP telephony contracts do not support them.
- The location of the caller has to be conveyed to the emergency service. Unless the PBX side keeps a record of where in the building each internal phone is, the location does not reach the emergency service. Asterisk has the `res_geolocation` module for handling location information, but using it requires support from the provider.
- When the PBX is down because of a power outage or an internet failure, no calls work, emergency calls included. Keep a line that does not go through the PBX (such as a mobile phone) for emergencies.

The content of this section cannot be run in the test environment of this book (a real emergency service, location information, and provider support). Only the commands and the thinking are given.
