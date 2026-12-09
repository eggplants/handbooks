# Narrowing the ways in for an attack

Open a SIP port to the internet, and requests from unknown parties line up in the log. First, look at how such requests are handled.

## Requests from unknown parties

On the container `mallory`, which plays the attacker, put a simple script that sends one SIP request. The kind of request (`OPTIONS`, `REGISTER`, `INVITE`), the user name of the sender, the destination, and the display name are passed as arguments.

```python
# /usr/local/bin/sip-probe.py
import socket
import sys
import time

method, user, target = sys.argv[1], sys.argv[2], sys.argv[3]
display = sys.argv[4] if len(sys.argv) > 4 else ""
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(3)
sock.bind(("0.0.0.0", 0))
port = sock.getsockname()[1]
local_ip = socket.gethostbyname(socket.gethostname())
stamp = int(time.time() * 1000)
name = '"%s" ' % display if display else ""
msg = "\r\n".join([
    "%s sip:%s@192.168.50.10 SIP/2.0" % (method, target),
    "Via: SIP/2.0/UDP %s:%d;branch=z9hG4bK%d" % (local_ip, port, stamp),
    "Max-Forwards: 70",
    "From: %s<sip:%s@example.org>;tag=probe1" % (name, user),
    "To: <sip:%s@192.168.50.10>" % target,
    "Call-ID: probe-%s-%s-%d@probe" % (method, user, stamp),
    "CSeq: 1 %s" % method,
    "Contact: <sip:%s@%s:%d>" % (user, local_ip, port),
    "Content-Length: 0",
    "", "",
])
sock.sendto(msg.encode(), ("192.168.50.10", 5060))
seen = []
try:
    while True:
        data, _ = sock.recvfrom(4096)
        line = data.decode().split("\r\n")[0]
        if line not in seen:
            print(line)
            seen.append(line)
except socket.timeout:
    pass
```

The extension `alice` exists, and `nosuchuser` does not. Send an `OPTIONS` without authentication to both.

```console
$ python3 /usr/local/bin/sip-probe.py OPTIONS alice alice
SIP/2.0 401 Unauthorized
$ python3 /usr/local/bin/sip-probe.py OPTIONS nosuchuser nosuchuser
SIP/2.0 401 Unauthorized
```

Both got `401 Unauthorized` (authenticate yourself). An extension that does not exist gets the same response as one that does. An attacker cannot find out which extension numbers exist from a difference in the responses. The log of the PBX, however, records a difference.

```console
$ grep -a 'NOTICE' /var/log/asterisk/messages.log
[Dec  7 13:47:39] NOTICE[63517] res_pjsip/pjsip_distributor.c: Request 'OPTIONS' from '<sip:nosuchuser@example.org>' failed for '192.168.50.66:51612' (callid: probe-OPTIONS-nosuchuser-1796618859336@probe) - No matching endpoint found
```

Only the request for the user that does not exist produced the notice `No matching endpoint found`. It includes the source address and port.

## Do not create an `anonymous` endpoint

PJSIP decides the endpoint of a request by examining its sender in the order `ip`, `username`, `anonymous`.

```console
$ asterisk -rx 'pjsip show settings' | grep endpoint_identifier_order
 endpoint_identifier_order                  : ip,username,anonymous
```

The third, `anonymous`, assigns a request that matched nothing else to an endpoint named `[anonymous]`. Without that endpoint, the request is rejected as above. If you create it, **unauthenticated requests enter the `context` of that endpoint.** Try the case where it specifies `internal`, the same as the extensions.

```ini

[anonymous]
type=endpoint
context=internal
disallow=all
allow=ulaw
```

This leaves the outside calling (`_0XXXXXXX`) of the `internal` context, written in [Outbound and inbound calls](../trunks/routing.md), open for use. Call `05550123` from `mallory`.

```console
$ python3 /usr/local/bin/sip-probe.py INVITE mallory 05550123
SIP/2.0 100 Trying
SIP/2.0 200 OK
```

```console
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | head -n 2"
[05550123@internal:1] Dial("PJSIP/anonymous-00000000", "PJSIP/5550123@itsp,8") in new stack
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | head -n 1"
[5550123@from-acme:1] NoOp("PJSIP/acme-00000000", "5550123 from acme, caller acme") in new stack
```

The call from `mallory`, which did not authenticate, entered `[05550123@internal]` as `PJSIP/anonymous` and was sent on to the provider `itsp`. On a real outside line, this call would be charged.

If you have no reason to create `anonymous`, do not create it. If there is a requirement to accept IP phone calls from anyone, set `context` to a dedicated context that cannot call outside lines ([Dialplan pitfalls](dialplan.md)).

Delete `[anonymous]` and send the same request.

```console
$ sed -i '/^\[anonymous\]/,$d' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ python3 /usr/local/bin/sip-probe.py INVITE mallory 05550123
SIP/2.0 401 Unauthorized
```

It was rejected with 401.

## ACL: restrict where connections come from

The internal phones come from a known place (the company network). You want to reject requests from anywhere else, even when the password is right. An ACL (Access Control List) decides the source addresses to allow. PJSIP has two kinds of ACL.

| Kind | How to write it | Scope |
|---|---|---|
| Global ACL | Write a `type=acl` section in `pjsip.conf` | Every SIP request that PJSIP receives. It is checked before the endpoint is decided |
| Per-endpoint ACL | Write a named ACL in `acl.conf` and point to it by name from `acl` of the endpoint | Only the requests of that endpoint. It is checked after the endpoint is decided |

### The global ACL

At first, on purpose, configure it to allow only a range that does not include alice's phone (192.168.50.31).

```ini

[office-only]
type=acl
deny=0.0.0.0/0.0.0.0
permit=10.0.0.0/255.0.0.0
```

`deny` refuses everything first, and then `permit` opens only the range to allow. The rules are examined in the order written, and a later rule overrides an earlier one. That is why `deny` comes first and `permit` after it.

What happens to alice's registration? Send a request for a user that does not exist from `mallory` as well.

```console
$ python3 /usr/local/bin/sip-probe.py OPTIONS nosuchuser nosuchuser
SIP/2.0 403 Forbidden
$ bash -c "grep -a -E 'ACL' /var/log/asterisk/messages.log | head -n 2 | cut -c1-170"
[Dec  7 13:47:55] NOTICE[63522] acl.c: SIP ACL: Rejecting '192.168.50.31' due to a failure to pass ACL '(BASELINE)'
[Dec  7 13:47:55] WARNING[63522] res_pjsip_acl.c: Incoming SIP message from 192.168.50.31:5060 did not pass ACL test
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c 'alice/'"
0
```

`mallory` got `403 Forbidden`. The registration of alice was refused by the ACL too, and no `Contact` was created. The global ACL is checked before the endpoint is decided, so a request for a user that does not exist is rejected with the same 403. Change the allowed range to the company network (192.168.50.0/24) and try again.

```console
$ sed -i 's|^permit=10.0.0.0/255.0.0.0|permit=192.168.50.0/255.255.255.0|' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ python3 /usr/local/bin/sip-probe.py OPTIONS nosuchuser nosuchuser
SIP/2.0 401 Unauthorized
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c 'alice/'"
1
```

This time alice could register. `mallory` is on the company network too, so it passed the ACL and went back to the earlier `401` response. An ACL protects only against requests from outside the network. It does nothing against an attacker on the same company network.

### The per-endpoint ACL

Remove the global ACL and put an ACL on alice's endpoint only. Write a named ACL (`office`) in `acl.conf` and point to it from alice's endpoint in `pjsip.conf`.

```ini
; /etc/asterisk/acl.conf
[office]
deny=0.0.0.0/0.0.0.0
permit=10.0.0.0/255.0.0.0
```

```console
$ sed -i '0,/^\[alice\](endpoint-internal)/s//[alice](endpoint-internal)\nacl=office/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload acl'
Module 'acl' reloaded successfully.
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

**The `acl` of `type=acl` and the `acl` of an endpoint are written in different places.** A name written in `acl` of an endpoint points to a section heading in `acl.conf`, not to a `type=acl` in `pjsip.conf`. If you write the section name of a `type=acl` in `pjsip.conf` there, an `invalid ACL` warning appears and every request of that endpoint is rejected.

The range of this ACL does not include alice's phone either.

```console
$ bash -c "grep -a 'ACL' /var/log/asterisk/messages.log | head -n 2 | cut -c1-200"
[Dec  7 13:48:16] NOTICE[63517] acl.c: SIP ACL: Rejecting '192.168.50.31' due to a failure to pass ACL 'office'
[Dec  7 13:48:16] NOTICE[63517] res_pjsip/pjsip_distributor.c: Request 'REGISTER' from '<sip:alice@192.168.50.10>' failed for '192.168.50.31:5060' (callid: 473ab4afc47f29b5) - Not match Endpoint ACL
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c 'alice/'"
0
```

`failure to pass ACL 'office'` and `Not match Endpoint ACL` appeared, and the registration was refused. The latter is wording that the fail2ban filter picks up. Fix the range in `acl.conf`.

```console
$ sed -i 's|^permit=10.0.0.0/255.0.0.0|permit=192.168.50.0/255.255.255.0|' /etc/asterisk/acl.conf
$ asterisk -rx 'module reload acl'
Module 'acl' reloaded successfully.
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c 'alice/'"
1
```

Now alice could register. This ACL applies only to alice's endpoint. It does not apply to `bob` or to requests for users that do not exist.

## fail2ban: stop parties that keep failing

An attack that tries passwords by brute force sends failing requests again and again from the same source. The tool fail2ban finds such sources in the log and blocks them at the firewall, and it comes with a filter for Asterisk.

Three requests for a user that does not exist were sent from `mallory`. Use `fail2ban-regex` to check how many lines of the log the Asterisk filter picks up as failures.

```console
$ bash -c "fail2ban-regex /var/log/asterisk/messages.log asterisk | grep -E '^(Failregex|Lines)'"
Failregex: 3 total
Lines: 3 lines, 0 ignored, 3 matched, 0 missed
```

Three lines were picked up as failed requests. To run fail2ban, put a configuration like the following in `jail.local`.

```ini
[asterisk]
enabled  = true
filter   = asterisk
logpath  = /var/log/asterisk/messages.log
maxretry = 5
findtime = 600
bantime  = 3600
```

When `maxretry` failures from the same source occur within `findtime` seconds, that source is blocked at the firewall for `bantime` seconds. The actual blocking of a source with this configuration was not verified by running it. What was verified is only that the filter picks up the log lines.

What the filter picks up is `NOTICE` log lines. So send `notice` to `messages.log` in `logger.conf` ([`logger.conf`: log destinations and levels](../logging/logger.md)).

## Checking the listening ports

A PBX may listen to the outside on more ports than the features in use need. Look at the UDP ports below 10000 (ports above that are used for RTP audio and temporary communication).

```console
$ ss -lnu 'sport < :10000'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
UNCONN 0      0            0.0.0.0:4520      0.0.0.0:*
UNCONN 0      0            0.0.0.0:4569      0.0.0.0:*
UNCONN 0      0            0.0.0.0:5000      0.0.0.0:*
UNCONN 0      0            0.0.0.0:5060      0.0.0.0:*
```

Started with the configuration that `make samples` installed, Asterisk has UDP ports 4520, 4569, and 5000 open besides 5060 for SIP. The modules for DUNDi (`pbx_dundi.so`), IAX2 (`chan_iax2.so`), and UNIStim (`chan_unistim.so`) are loaded by default and are listening. If you do not use them, set them to `noload` in `modules.conf` so that they are not loaded ([Modules: the units that add and remove features](../architecture/modules.md)).

```console
$ grep -E '^noload => ' /etc/asterisk/modules.conf
noload => chan_iax2.so
noload => pbx_dundi.so
noload => chan_unistim.so
```

Restart Asterisk and check again.

```console
$ ss -lnu 'sport < :10000'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
UNCONN 0      0            0.0.0.0:5060      0.0.0.0:*
```

Only 5060 for SIP is left. In addition, AMI (5038) and HTTP (8088, 8089) do not listen by default. When you enable them, restrict them to `127.0.0.1` ([AMI: control the PBX over TCP](../ami/ami.md) and [Enabling ARI and trying it](../ari/quick-start.md)).

The range of ports that RTP audio uses is set in `rtp.conf`. When you open the firewall, match it to this range.

```console
$ bash -c "asterisk -rx 'rtp show settings' | grep 'Port'"
  Port start:      10000
  Port end:        20000
```

## Other measures

- Make passwords impossible to guess. `1234`, or a password that is the same as the extension number, is broken quickly by brute force. Use a random string of 16 characters or more.
- Keep Asterisk updated. Vulnerability information is published in the Security Advisories of `asterisk/asterisk` on GitHub. For an LTS series, fixes are distributed as updates ([Release series and choosing a version](../architecture/versions.md)).
- Put a firewall between the PBX and the outside world. Open SIP and RTP only to the addresses of the provider and of the sites that use them.

Not run: the actual blocking of a source by fail2ban.
