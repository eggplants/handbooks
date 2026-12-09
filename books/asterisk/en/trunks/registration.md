# Registration trunks

The provider has given you a server address, an account name, and a password. Have the PBX register with that server so that it receives calls to your number and can also call out.

## The provider side

`itsp`, in the role of the provider, has an `endpoint` ready to accept the registration from the PBX. The account name is `acme`, and the password is `trunk-pass`.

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
auth=acme
aors=acme

[acme]
type=auth
auth_type=userpass
username=acme
password=trunk-pass

[acme]
type=aor
max_contacts=1
remove_existing=yes
```

```ini
; itsp: /etc/asterisk/extensions.conf
[from-acme]
exten => _5550XXX,1,NoOp(${EXTEN} from acme, caller ${CALLERID(num)})
 same => n,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

## The PBX side

Add five objects that represent the trunk to the `pjsip.conf` of the PBX.

```ini

[itsp]
type=registration
outbound_auth=itsp-auth
server_uri=sip:192.168.50.20
client_uri=sip:acme@192.168.50.20
retry_interval=30

[itsp-auth]
type=auth
auth_type=userpass
username=acme
password=trunk-pass

[itsp]
type=aor
contact=sip:192.168.50.20

[itsp]
type=endpoint
transport=transport-udp
context=from-itsp
from_user=acme
disallow=all
allow=ulaw
outbound_auth=itsp-auth
aors=itsp

[itsp]
type=identify
endpoint=itsp
match=192.168.50.20
```

| Object | Role |
|---|---|
| `registration` | The registration with the provider's server. `server_uri` is where to register, and `client_uri` is your own location to register (it includes the account name) |
| `auth` (`itsp-auth`) | The account name and password to present to the provider. Unlike the `auth` of a phone, **here you are the side being authenticated**, and the `endpoint` refers to it from `outbound_auth` |
| `aor` | The location of the provider's server. Unlike the `aor` of a phone, it has a fixed URI in `contact` |
| `endpoint` | How the trunk behaves. `context` is the context that handles incoming calls from the provider |
| `identify` | Decides by source IP address which `endpoint` a call from the provider is treated as belonging to |

There are two differences from the configuration of a phone. With a phone, the phone is the one that has the `auth`, and Asterisk authenticates it. With a trunk, the provider authenticates the PBX, so the trunk uses `outbound_auth`. The other difference is `identify`. An incoming call from the provider has no user name in `From` like that of one of your extensions, so the `endpoint` is identified by the source IP address.

Applying the configuration starts the registration.

```console
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 itsp/sip:192.168.50.20                                  itsp-auth                   Unregistered      (exp. 4s)

Objects found: 1
```

```console
$ asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 itsp/sip:192.168.50.20                                  itsp-auth                   Registered        (exp. 3579s)

Objects found: 1
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  acme/sip:s@192.168.50.10:5060                  191607e23c NonQual        -nan

Objects found: 1
```

Right after the configuration is applied, the status is `Unregistered`. Registration happens asynchronously after the configuration is applied, so wait a while. In this environment it became `Registered` in about 10 seconds. On the provider side, the location of the PBX is recorded as a Contact. The user part of the Contact (`s`) is the default name that the PBX gave when it registered, and `contact_user` in the `registration` changes it.

## Presenting your name to the provider

**Without `from_user`, the provider rejects outbound calls.** When the `endpoint` does not have it, Asterisk puts the name of the calling extension (alice) in `From`. The provider looks up the account by the user name in `From`, cannot find an account named `alice`, and rejects the call with `No matching endpoint found`. `from_user=acme` makes Asterisk write the account name in `From`.

## Writing it with the wizard

With `type=wizard` in `pjsip_wizard.conf`, one section creates the five objects described so far.

```ini

; Add to /etc/asterisk/pjsip_wizard.conf
[itsp]
type=wizard
transport=transport-udp
sends_auth=yes
sends_registrations=yes
remote_hosts=192.168.50.20
outbound_auth/username=acme
outbound_auth/password=trunk-pass
endpoint/context=from-itsp
endpoint/from_user=acme
endpoint/disallow=all
endpoint/allow=ulaw
```

`sends_auth` creates the `outbound_auth`, and `sends_registrations` creates the `registration`. When you write the provider's host in `remote_hosts`, the Contact of the `aor` and the `match` of the `identify` are created from that same host. If you write several hosts, a `registration` is created for each.

Here the wizard replaces the handwritten objects. Delete the five handwritten ones so that `itsp` is not created twice under the same name.

```console
$ sed -i '/^\[itsp\]$/,$d' /etc/asterisk/pjsip.conf
$ tail -n 4 /etc/asterisk/pjsip.conf
auth_type=userpass
username=bob
password=bob-pass
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'module reload res_pjsip_config_wizard.so'
Module 'res_pjsip_config_wizard.so' reloaded successfully.
```

```console
$ asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 itsp-reg-0/sip:192.168.50.20                            itsp-oauth                  Registered        (exp. 3585s)

Objects found: 1
$ asterisk -rx 'pjsip show identifies'

 Identify:  <Identify/Endpoint...........................................................>
      Match:  <criteria...........................>
==========================================================================================

 Identify:  itsp-identify/itsp
      Match: 192.168.50.20/32


Objects found: 1
```

The wizard creates the objects by adding suffixes to the section name, such as `itsp-reg-0` (registration), `itsp-oauth` (authentication), and `itsp-identify` (identification). The registration succeeds, and the `identify` points at the provider's IP address.
