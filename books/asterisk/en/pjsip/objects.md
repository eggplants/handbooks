# Endpoints, AORs, and auths: the three sections that describe an extension

Why does creating one extension take three sections in `pjsip.conf`? It looks as if one would do, but there are three because their roles differ.

## The configuration that creates extensions

Here is a `pjsip.conf` that creates the extensions of alice and bob.

```ini
; /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0

[alice]
type=endpoint
context=internal
disallow=all
allow=ulaw
auth=alice
aors=alice

[alice]
type=auth
auth_type=userpass
username=alice
password=alice-pass

[alice]
type=aor
max_contacts=1

[bob]
type=endpoint
context=internal
disallow=all
allow=ulaw
auth=bob
aors=bob

[bob]
type=auth
auth_type=userpass
username=bob
password=bob-pass

[bob]
type=aor
max_contacts=1
```

`[alice]` appears three times. Sections with the same name are separate objects when their `type` differs. If you keep the names the same, the `auth` and `aors` options of the `endpoint` just take the endpoint's own name.

| `type` | Role |
|---|---|
| `transport` | How Asterisk listens. Here it listens on all addresses over UDP. The port is 5060 unless you write one |
| `endpoint` | How the extension behaves: which dialplan context its incoming calls enter, and which audio codecs it uses |
| `auth` | Authentication information: a user name and a password |
| `aor` | The container for registered locations (Contacts) |

![The endpoint referring by name to the auth for authentication, the aor for locations, and the dialplan context](../images/pjsip-objects.svg)

The `endpoint` is at the center. Writing names in its `auth` and `aors` options ties the authentication and the locations to it. `context=internal` means that calls arriving from alice's phone are handled starting at `[internal]` in the dialplan.

### What the options mean

| Option | Meaning |
|---|---|
| `context` | The dialplan context that incoming calls enter. `default` if omitted |
| `disallow=all`, `allow=ulaw` | Forbid every codec first, then allow only `ulaw` (G.711 µ-law). Covered in [Choosing codecs](codecs.md) |
| `auth` | The name of the `auth` used for verification. **An `endpoint` without `auth` accepts connections without verification.** On a public network, forgetting it opens a way in for fraudulent use |
| `aors` | The name of the `aor` in which to look up locations |
| `max_contacts` | The number of Contacts that can register to the `aor`. It limits only the locations added by registration |

## Applying the configuration and checking it

After writing the configuration file, have Asterisk load it. For the PJSIP configuration alone, `module reload res_pjsip.so` is enough.

```console
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show endpoints'

 Endpoint:  <Endpoint/CID.....................................>  <State.....>  <Channels.>
    I/OAuth:  <AuthId/UserName...........................................................>
        Aor:  <Aor............................................>  <MaxContact>
      Contact:  <Aor/ContactUri..........................> <Hash....> <Status> <RTT(ms)..>
  Transport:  <TransportId........>  <Type>  <cos>  <tos>  <BindAddress..................>
   Identify:  <Identify/Endpoint.........................................................>
        Match:  <criteria.........................>
    Channel:  <ChannelId......................................>  <State.....>  <Time.....>
        Exten: <DialedExten...........>  CLCID: <ConnectedLineCID.......>
==========================================================================================

 Endpoint:  alice                                                Unavailable   0 of inf
     InAuth:  alice/alice
        Aor:  alice                                              1

 Endpoint:  bob                                                  Unavailable   0 of inf
     InAuth:  bob/bob
        Aor:  bob                                                1


Objects found: 2
```

It is normal for `alice` and `bob` to show as `Unavailable` at this point. The phones have not registered yet, so Asterisk does not know where the two are. `Unavailable` means that the `aor` holds no location at all.

`pjsip show endpoint alice` shows every option of the `endpoint`. In this build it prints 139 options, so pick out the ones you care about.

```console
$ asterisk -rx 'pjsip show endpoint alice' | grep -E '^ (allow|auth|aors|context|direct_media|dtmf_mode|rtp_symmetric|force_rport) '
 allow                              : (ulaw)
 aors                               : alice
 auth                               : alice
 context                            : internal
 direct_media                       : true
 dtmf_mode                          : rfc4733
 force_rport                        : true
 rtp_symmetric                      : false
```

`direct_media : true` in the output means that, when the conditions are met, the phones exchange audio directly with each other. It is enabled by default. [The first call](first-call.md) shows how this appears in a call.
