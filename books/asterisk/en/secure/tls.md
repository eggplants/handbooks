# TLS: encrypt the signaling

The certificates are ready. Add a listener to Asterisk so that phones can register over TLS and send the SIP messages of their calls encrypted.

## `transport-tls`: listen with TLS

In addition to the UDP `transport`, add a TLS `transport` to `pjsip.conf`.

```ini

[transport-tls]
type=transport
protocol=tls
bind=0.0.0.0:5061
cert_file=/etc/asterisk/keys/asterisk.crt
priv_key_file=/etc/asterisk/keys/asterisk.key
ca_list_file=/etc/asterisk/keys/ca.crt
method=tlsv1_2
```

| Option | Meaning |
|---|---|
| `protocol=tls` | Listen with TLS. By convention, SIP over TLS uses port 5061 (TCP) |
| `cert_file`, `priv_key_file` | The server certificate and the matching private key |
| `ca_list_file` | The file of the CA certificates to trust |
| `method` | The TLS version to use. If omitted, the PJSIP default applies. The official help says that the default is currently TLSv1 and may change in the future. **State it explicitly, as in `tlsv1_2`, so that old versions are not allowed** |

Asterisk runs as the `asterisk` user, so make the key files readable by that user. If you leave them as root created them, loading fails and the log shows `Transport: transport-tls: cert_file /etc/asterisk/keys/asterisk.crt is either missing or not readable`. **When a `transport` with a mistake in its configuration fails to load, Asterisk keeps running, with only that `transport` missing.** When a phone cannot connect over TLS, first check with `pjsip show transports` whether the `transport` exists.

```console
$ chown -R asterisk:asterisk /etc/asterisk/keys
$ ls -l /etc/asterisk/keys/asterisk.key
-rw------- 1 asterisk asterisk 1704 Dec  7 12:49 /etc/asterisk/keys/asterisk.key
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show transports'

Transport:  <TransportId........>  <Type>  <cos>  <tos>  <BindAddress....................>
==========================================================================================

Transport:  transport-tls             tls      0      0  0.0.0.0:5061
Transport:  transport-udp             udp      0      0  0.0.0.0:5060

Objects found: 2
```

`transport-tls` is listening on `0.0.0.0:5061`. With `openssl s_client`, as follows, you can check the TLS connection and the certificate verification without a phone.

```console
$ bash -c "echo | openssl s_client -connect 127.0.0.1:5061 -verify_hostname pbx.example.com -CAfile /etc/asterisk/keys/ca.crt 2>&1 | grep -E '^subject|^issuer|Verification:|Protocol  :'"
subject=CN=pbx.example.com, O=Acme
issuer=CN=Acme Private CA, O=Acme
Verification: OK
    Protocol  : TLSv1.2
```

`Verification: OK` shows that the certificate verification passed, and `Protocol` shows the TLS version.

## Registering a phone over TLS

Have alice's phone register with the server address `192.168.50.10` and TLS as the transport (port 5061). As before, bob registers over UDP.

```console
$ ss -tn state established '( sport = :5061 )'
Recv-Q Send-Q Local Address:Port  Peer Address:Port
0      0      192.168.50.10:5061 192.168.50.31:45656
```

The phone of alice holds one TCP connection to `192.168.50.10:5061`. The SIP messages travel over it. If the phone is not connected over TLS, this table is empty.

## Calling a phone registered over TLS

Write a dialplan so that alice (TLS) and bob (UDP) can call each other.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => 601,1,Answer()
 same => n,Wait(10)
 same => n,Hangup()
```

Call alice (`100`) from bob.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
0 active channels
0 active calls
1 call processed
$ grep -E 'WARNING' /var/log/asterisk/full | cut -c1-150
[Dec  7 12:50:34] WARNING[49025] pjproject: 	                   SSL SSL_ERROR_SSL (Handshake): Level: 0 err: <167773200> <error:0A000410:SSL routines:
```

The phone of alice does not ring, and a `WARNING` reports a failed TLS handshake. The Contact that alice registered is `192.168.50.31:5061` (the address the phone declared). To connect the call to alice, Asterisk tried to open a new TLS connection to that address. The phone only connects out to Asterisk and does not listen for TLS connections from outside, so the attempt fails.

The problem is solved if Asterisk can reuse the connection that the phone used to register. With `rewrite_contact=yes` in the `endpoint`, Asterisk rewrites the address of the registered Contact to the source address and port that the REGISTER arrived from. Calls from then on are sent toward that connection.

```console
$ sed -i '0,/^type=endpoint/s//type=endpoint\nrewrite_contact=yes/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

Have alice's phone register again and look at the stored Contact.

```console
$ bash -c "asterisk -rx 'database show registrar' | head -n 1 | tr ',' '\n' | grep -E '\"uri\"'"
"uri":"sip:alice-0x5f685e513530@192.168.50.31:5061;transport=tls"
$ grep 'max contacts' /var/log/asterisk/full
[Dec  7 12:50:39] WARNING[49020] res_pjsip_registrar.c: Registration attempt from endpoint 'alice' (192.168.50.31:45656) to AOR 'alice' will exceed max contacts of 1
```

The Contact was not rewritten. The rewritten Contact (with the source port of the connection) has a different URI from the existing Contact (with 5061, which the phone declared), so Asterisk treats the registration as an attempt to add another Contact. The `aor` with `max_contacts=1` refused it as a registration over the limit. **Right after you change `rewrite_contact`, registration does not succeed until the old Contact expires.** With `remove_existing=yes` in the `aor`, the new Contact can register and push out the old one.

```console
$ sed -i '0,/^type=aor/s//type=aor\nremove_existing=yes/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ bash -c "asterisk -rx 'database show registrar' | head -n 1 | tr ',' '\n' | grep -E '\"uri\"'"
"uri":"sip:alice-0x5f685e5f6030@192.168.50.31:45656;transport=TLS"
```

The Contact URI now has the source port of the connection, not the 5061 that the phone declared. Call again.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000003                                             (None)                           Up      AppDial((Outgoing Line))
PJSIP/bob-00000002                                               100@internal:1                   Up      Dial(PJSIP/alice,30)
2 active channels
1 active call
2 calls processed
```

The phone of alice rang, and the call went through. The same setting works for phones behind NAT ([A PBX behind NAT](../trunks/nat.md)).

## What TLS protects

TLS protects the SIP messages between a phone and Asterisk. It does not protect the RTP audio. To protect the audio as well, use SRTP ([SRTP: encrypt the audio](srtp.md)).
