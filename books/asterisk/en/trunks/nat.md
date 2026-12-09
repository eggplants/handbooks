# A PBX behind NAT

You call out through the provider, and the call connects, but neither side hears the other. This often happens when the PBX is behind NAT (network address translation).

## What happens

The PBX has a private address such as `192.168.50.10`. When this PBX sends SIP messages to a provider across the internet, the private address is written inside the messages (in `Via`, `Contact`, and the `c=` line of the SDP). The provider tries to send replies and audio to that address, but a private address cannot be reached over the internet.

The fix has two parts. One is to rewrite the addresses inside the messages to the address on the outside of the router (the public address). The other is to configure the router to forward the SIP and audio ports to the PBX. The first is Asterisk configuration, and the second is router configuration.

## `local_net` and the external address

Write the following three options in the `transport`.

| Option | Meaning |
|---|---|
| `local_net` | The inside (LAN) network, written in CIDR notation. It can be written more than once |
| `external_signaling_address` | The external address to write in SIP messages (`Via`, `Contact`) |
| `external_media_address` | The external address for audio, written in the `c=` line of the SDP |

In this environment, `itsp`, in the role of the provider, is also inside the same `192.168.50.0/24`. So, to treat `itsp` as being "outside", `local_net` is limited to the ranges of the PBX itself and some of the phones (bob and carol). In a real environment, write the whole LAN network (such as `192.168.0.0/16`) in `local_net`. The public address used here is `203.0.113.10`, which is reserved for documentation.

```console
$ sed -i 's/^bind=0.0.0.0$/bind=0.0.0.0\nlocal_net=192.168.50.0\/28\nlocal_net=192.168.50.32\/27\nexternal_media_address=203.0.113.10\nexternal_signaling_address=203.0.113.10/' /etc/asterisk/pjsip.conf
$ sed -n 1,10p /etc/asterisk/pjsip.conf
; /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0
local_net=192.168.50.0/28
local_net=192.168.50.32/27
external_media_address=203.0.113.10
external_signaling_address=203.0.113.10
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

Look at the `INVITE` that the PBX sends to the provider when bob calls an outside line (`itsp`).

```console
$ bash -c "grep -A25 -m1 'Transmitting SIP request.*UDP:192.168.50.20' /var/log/asterisk/full | grep -E '^(INVITE|Via|Contact|c=IN)'"
INVITE sip:5550123@192.168.50.20 SIP/2.0
Via: SIP/2.0/UDP 203.0.113.10:5060;rport;branch=z9hG4bKPj36da6bf4-498c-411c-803d-24215f8f5a45
Contact: <sip:acme@203.0.113.10:5060>
c=IN IP4 203.0.113.10
```

`192.168.50.10` in `Via` and `Contact` has been rewritten to `203.0.113.10`, and `c=IN IP4` in the SDP now says `203.0.113.10` as well. The provider is told the public address as the place to send audio.

When the same PBX calls carol (extension `300`), who is inside `local_net`, no rewriting takes place.

```console
$ bash -c "grep -A25 -m1 'Transmitting SIP request.*UDP:192.168.50.33' /var/log/asterisk/full | grep -E '^(INVITE|Contact|c=IN)'"
INVITE sip:carol-0x5d1455cd8b80@192.168.50.33:5060 SIP/2.0
Contact: <sip:asterisk@192.168.50.10:5060>
c=IN IP4 192.168.50.10
```

The destination is inside `local_net`, so the addresses stay internal. **Rewriting happens under two conditions. One is that the destination is outside `local_net` (for rewriting `Via` and `Contact`), and the other is that the address of the PBX itself is inside `local_net` (for rewriting the SDP).** If the address of the PBX is not in `local_net`, only the SIP headers are rewritten, and the SDP keeps the internal address. In that case no voice gets through. In a test, writing `local_net` without the address of the PBX produced exactly this state.

## Router settings and the phone side

Besides the Asterisk configuration, set up forwarding to the PBX on the router.

- The SIP listening port (UDP 5060, or TCP 5061 for TLS)
- The range of audio ports (`rtpstart` and `rtpend` in `rtp.conf`. The sample has 10000 through 20000, UDP)

To make a phone outside the NAT (such as a smartphone away from the office) an extension, write the following options in the `endpoint`.

| Option | Meaning |
|---|---|
| `rewrite_contact=yes` | Rewrite the registered Contact to the source address of the REGISTER (used in [TLS: encrypt the signaling](../secure/tls.md)) |
| `force_rport=yes` | Send responses back to the port written in `rport` of `Via` (enabled by default) |
| `rtp_symmetric=yes` | Send audio back to the source of the first RTP that arrives |
| `direct_media=no` | Route the audio through Asterisk ([The first call](../pjsip/first-call.md)) |

Calls that cross NAT can also use ICE (`ice_support=yes`), in which the devices search for each other's addresses, or STUN and TURN.

The environment of this book runs on a Docker bridge and does not actually have NAT in between. The configuration above was verified as far as the addresses in the messages being rewritten. Whether audio actually reaches the public address was not verified by running it.
