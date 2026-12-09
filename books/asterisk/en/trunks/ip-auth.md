# IP-authenticated trunks

Under a contract that connects to the provider from a fixed IP address, you need neither registration nor a password. The provider accepts calls that come from the IP address of the PBX as the subscriber's.

## The provider side

The provider `itsp` treats calls that come from `192.168.50.10` (the PBX) as calls of `acme`.

```ini
; itsp: /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0

[acme]
type=endpoint
context=from-acme
disallow=all
allow=ulaw
aors=acme

[acme]
type=aor
contact=sip:192.168.50.10

[acme]
type=identify
endpoint=acme
match=192.168.50.10
```

```ini
; itsp: /etc/asterisk/extensions.conf
[from-acme]
exten => _5550XXX,1,NoOp(${EXTEN} from acme)
 same => n,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

## The PBX side

The PBX configuration is that of the registration trunk without the `registration` and the `auth`.

```ini

[itsp]
type=aor
contact=sip:192.168.50.20

[itsp]
type=endpoint
transport=transport-udp
context=from-itsp
disallow=all
allow=ulaw
aors=itsp

[itsp]
type=identify
endpoint=itsp
match=192.168.50.20
```

The `endpoint` has neither `auth` nor `outbound_auth`. The identity of the other party is decided only by the source IP address in `identify`. Some providers require your phone number in `From`. In that case, write the phone number in `from_user`.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => _0X.,1,Dial(PJSIP/${EXTEN:1}@itsp,60)
 same => n,Hangup()

[from-itsp]
exten => 5550100,1,Dial(PJSIP/alice,30)
 same => n,Hangup()
exten => _X.,1,Hangup()
```

```console
$ asterisk -rx 'pjsip show identifies'

 Identify:  <Identify/Endpoint...........................................................>
      Match:  <criteria...........................>
==========================================================================================

 Identify:  itsp/itsp
      Match: 192.168.50.20/32


Objects found: 1
```

From alice's phone, call an outside number (`0` followed by `5550123`).

```console
$ grep -E 'Executing|answered' /var/log/asterisk/full
[Dec  7 13:03:32] VERBOSE[52441][C-00000001] pbx.c: Executing [05550123@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/5550123@itsp,60") in new stack
[Dec  7 13:03:32] VERBOSE[52441][C-00000001] app_dial.c: PJSIP/itsp-00000001 answered PJSIP/alice-00000000
$ grep -E 'NoOp' /var/log/asterisk/full
[Dec  7 13:03:32] VERBOSE[28148][C-00000001] pbx.c: Executing [5550123@from-acme:1] NoOp("PJSIP/acme-00000000", "5550123 from acme") in new stack
```

The provider side answered the `Dial(PJSIP/5550123@itsp,60)` of the PBX at `5550123` in `from-acme`.

## Narrowing the way in

**`identify` accepts a call on its IP address alone. There is no check by password, so the wider the range of `match`, the wider the range open to attack.** Limit `match` to the IP addresses of the provider's hosts or to the small network ranges that the provider publishes. A broad value such as `match=0.0.0.0/0` accepts calls from anywhere on the internet as the provider's. A call from anyone other than the provider does not match the `identify` and is treated as an anonymous call (see the chapter [Security](../security/README.md)).
