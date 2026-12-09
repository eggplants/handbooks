# Setting up Asterisk for WebRTC

A browser does not let a page use the microphone over an unencrypted connection. So the way in for WebRTC is built on HTTPS (TLS). The certificates are the private CA and the certificate for `pbx.example.com` created in [`ast_tls_cert`: create certificates](../secure/certificates.md).

## Listening with HTTPS

The WebSocket of Asterisk runs on the built-in HTTP server. Add a TLS listener to `http.conf`.

```ini
; /etc/asterisk/http.conf
[general]
enabled=yes
bindaddr=127.0.0.1
bindport=8088
tlsenable=yes
tlsbindaddr=0.0.0.0:8089
tlscertfile=/etc/asterisk/keys/asterisk.crt
tlsprivatekey=/etc/asterisk/keys/asterisk.key
```

| Option | Meaning |
|---|---|
| `tlsenable` | Enable HTTPS |
| `tlsbindaddr` | The address and port to listen on for HTTPS. Port 8089 is the convention |
| `tlscertfile`, `tlsprivatekey` | The server certificate and private key |

Port 8088 (HTTP) of `bindaddr` and `bindport` stays on `127.0.0.1`, unchanged, for ARI.

## A `wss` `transport` and a WebRTC endpoint

Add a `transport` with `protocol=wss` to `pjsip.conf`, and put `webrtc=yes` on the endpoint.

```ini

[transport-wss]
type=transport
protocol=wss
bind=0.0.0.0

[webuser]
type=endpoint
webrtc=yes
transport=transport-wss
context=internal
disallow=all
allow=ulaw
aors=webuser
auth=webuser

[webuser]
type=aor
max_contacts=1
remove_existing=yes

[webuser]
type=auth
auth_type=userpass
username=webuser
password=web-pass
```

Unlike a UDP or TLS `transport`, a `transport` with `protocol=wss` does not open a port itself. The listening is done by the HTTPS of `http.conf`, and `bind` is there only because the definition of a `transport` needs it. `webrtc=yes` enables, all together, the endpoint settings that WebRTC needs.

```console
$ chown -R asterisk:asterisk /etc/asterisk/keys
$ asterisk -rx 'module reload http'
Module 'http' reloaded successfully.
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ bash -c "asterisk -rx 'http show status' | grep -E 'HTTPS?|ws'"
HTTP Server Status:
/phoneprov/... => Asterisk HTTP Phone Provisioning Tool
/ws => Asterisk HTTP WebSocket
$ ss -ltn 'sport = :8089'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
LISTEN 0      10           0.0.0.0:8089      0.0.0.0:*
$ asterisk -rx 'pjsip show transports'

Transport:  <TransportId........>  <Type>  <cos>  <tos>  <BindAddress....................>
==========================================================================================

Transport:  transport-udp             udp      0      0  0.0.0.0:5060
Transport:  transport-wss             wss      0      0  0.0.0.0:5060

Objects found: 2
```

HTTPS is listening on port 8089, and `/ws` is enabled as the WebSocket URI. The URL that a browser connects to is `wss://pbx.example.com:8089/ws`.

## The settings that `webrtc=yes` enables

```console
$ bash -c "asterisk -rx 'pjsip show endpoint webuser' | grep -E '^ (bundle|dtls_setup|dtls_verify|dtls_auto_generate_cert|ice_support|media_encryption|media_use_received_transport|rtcp_mux|use_avpf) '"
 bundle                             : true
 dtls_auto_generate_cert            : Yes
 dtls_setup                         : actpass
 dtls_verify                        : Fingerprint
 ice_support                        : true
 media_encryption                   : dtls
 media_use_received_transport       : true
 rtcp_mux                           : true
 use_avpf                           : true
```

| Option | Value | Meaning |
|---|---|---|
| `media_encryption` | `dtls` | Encrypt the audio with DTLS-SRTP. Browsers do not use unencrypted RTP |
| `dtls_verify` | `Fingerprint` | Verify the DTLS certificate by the fingerprint in the SDP, because the certificate of a browser is disposable and not signed by a certificate authority |
| `dtls_setup` | `actpass` | Either side may start the DTLS connection |
| `dtls_auto_generate_cert` | `Yes` | Generate the DTLS certificate automatically. `dtls_cert_file` does not have to be specified |
| `ice_support` | `true` | Find a route that works with ICE |
| `rtcp_mux` | `true` | Carry RTP and RTCP on one port |
| `use_avpf` | `true` | Use RTCP feedback (the WebRTC profile) |
| `media_use_received_transport` | `true` | Return the transport specified in the received SDP unchanged |
| `bundle` | `true` | Bundle several media onto one transport |

On an ordinary endpoint without `webrtc=yes` (alice, for example), `bundle`, `ice_support`, and the like are `false`, `media_encryption` is `no`, and `dtls_setup` is `active`. `webrtc=yes` switches them all together (`res/res_pjsip/pjsip_configuration.c` in the source). If no DTLS certificate is specified, one is generated automatically. `dtls_rekey` cannot be used with WebRTC, so even if it is specified, Asterisk warns and disables it.

## Registering over WebSocket

In place of a WebRTC browser, a Python WebSocket client connects to `wss://127.0.0.1:8089/ws` and sends a SIP REGISTER. The subprotocol is `sip`. The first REGISTER is rejected with 401, and the second authenticates with digest authentication using the nonce.

```python
# /usr/local/bin/ws-register.py
import asyncio
import hashlib
import re
import ssl
import subprocess

import websockets

URI = "wss://127.0.0.1:8089/ws"
USER, PASSWORD = "webuser", "web-pass"

def register(cseq, auth=None):
    lines = [
        "REGISTER sip:pbx.example.com SIP/2.0",
        "Via: SIP/2.0/WSS abc123.invalid;branch=z9hG4bK%d" % cseq,
        "Max-Forwards: 70",
        "From: <sip:webuser@pbx.example.com>;tag=web1",
        "To: <sip:webuser@pbx.example.com>",
        "Call-ID: web-call-id-1",
        "CSeq: %d REGISTER" % cseq,
        "Contact: <sip:web1@abc123.invalid;transport=ws>;expires=300",
    ]
    if auth:
        lines.append(auth)
    return "\r\n".join(lines) + "\r\nContent-Length: 0\r\n\r\n"

def digest(nonce, realm):
    h1 = hashlib.md5(f"{USER}:{realm}:{PASSWORD}".encode()).hexdigest()
    h2 = hashlib.md5(b"REGISTER:sip:pbx.example.com").hexdigest()
    response = hashlib.md5(f"{h1}:{nonce}:{h2}".encode()).hexdigest()
    return (f'Authorization: Digest username="{USER}", realm="{realm}", '
            f'nonce="{nonce}", uri="sip:pbx.example.com", response="{response}"')

async def main():
    ctx = ssl.create_default_context(cafile="/etc/asterisk/keys/ca.crt")
    async with websockets.connect(URI, ssl=ctx, server_hostname="pbx.example.com",
                                  subprotocols=["sip"]) as ws:
        print("subprotocol:", ws.subprotocol)
        await ws.send(register(1))
        reply = await ws.recv()
        print(reply.split("\r\n")[0])
        nonce = re.search(r'nonce="([^"]+)"', reply).group(1)
        realm = re.search(r'realm="([^"]+)"', reply).group(1)
        await ws.send(register(2, digest(nonce, realm)))
        reply = await ws.recv()
        print(reply.split("\r\n")[0])
        await asyncio.sleep(1)
        out = subprocess.run(["asterisk", "-rx", "pjsip show contacts"],
                             capture_output=True, text=True).stdout
        print("\n".join(l for l in out.splitlines() if "webuser" in l))

asyncio.run(main())
```

This is a direct transcription of what the SIP library of a browser does internally. The host names in `Via` and `Contact` end in `.invalid` because a browser does not know its own address and so puts in a name that does not exist.

```console
$ python3 /usr/local/bin/ws-register.py
subprotocol: sip
SIP/2.0 401 Unauthorized
SIP/2.0 200 OK
  Contact:  webuser/sip:web1@127.0.0.1:46266;transport=ws; a521b52816 NonQual        -nan
```

The WebSocket was established with `subprotocol: sip`, the first REGISTER got `401 Unauthorized`, and the second, with authentication, got `200 OK`. A `Contact` of `webuser` appeared in `pjsip show contacts`, with the host name `abc123.invalid` rewritten to the source address and port of the connection.

Closing the WebSocket connection removes this `Contact`.

```console
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c webuser"
0
```

Because the registration is tied to the WebSocket connection, closing the browser tab makes the phone absent.

## What was not run

- Actual outgoing and incoming calls with a browser (SIP.js, JsSIP).
- The ICE (STUN, TURN) settings. For a browser and a PBX behind NAT to connect, `stunaddr` and `turnaddr` in `rtp.conf` are needed. The default of `icesupport` in the sample is `false`, but an endpoint with `webrtc=yes` gets `ice_support=true`.
- Opus. `core show codecs` has Opus defined, but the environment of this book has no module that converts between Opus and G.711. Browsers can also use G.711 (PCMU, PCMA).

## Things to watch out for

- **The certificate shown to browsers must be from a certificate authority that browsers trust.** With a private CA, the connection is refused unless the browser has been made to trust it beforehand. For a public PBX, use a certificate from Let's Encrypt or the like.
- **If you expose the HTTPS port (8089) to the internet, it comes under brute-force attacks on SIP registration.** Protect the WebSocket way in, like UDP SIP, with strong passwords and a restriction on where connections come from ([Security](../security/README.md)).
