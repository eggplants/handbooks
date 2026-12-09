# Migrating from older versions

Copying a configuration example from an old article sometimes does not work. The phones written in `sip.conf` do not show up. `Macro()` is not found. `Monitor()` does not record. Asterisk deprecates a feature and removes it several releases later, so material written for an old version does not necessarily describe the current one.

## Removed features and what to use instead

The following table lists the main features whose removal is recorded in the ChangeLogs of 21 and 23, and what replaces them. The number on the left is the series in which the feature was removed.

| Series | What was removed | What to use instead |
|---|---|---|
| 21 | `chan_sip` (`sip.conf`) | `chan_pjsip` (`pjsip.conf`) ([Connecting phones](../pjsip/README.md)) |
| 21 | `Macro()` (`app_macro`) | `Gosub()` ([`Gosub()`: use subroutines](../dialplan-advanced/gosub.md)) |
| 21 | `Monitor()` (`res_monitor`) | `MixMonitor()` |
| 21 | `NoCDR()` | `CDR_PROP(disable)` |
| 21 | `SetAMAFlags()` | `CHANNEL(amaflags)` |
| 21 | `ImportVar()` | `IMPORT()` |
| 23 | `users.conf` | The configuration file of each channel driver. The configuration of `res_phoneprov` goes in `phoneprov_users.conf` |
| 23 | `DeadAGI()` | `AGI()` |
| 23 | `QUEUE_MEMBER_COUNT()` | `QUEUE_MEMBER(queue,logged)` |
| 23 | `VALID_EXTEN()` | `DIALPLAN_EXISTS()` |
| 23 | `random` and `application=r` in `musiconhold.conf` | `sort=random` |
| 23 | `maxmessage` and `minmessage` in `voicemail.conf` | `maxsecs`, `minsecs` |
| 23 | `rotatetimestamp` in `logger.conf` | `rotatestrategy` |
| 23 | `no debug channel` in the CLI | `core set debug channel` |

Series 21 also removed `chan_skinny`, `chan_mgcp`, `chan_alsa`, and `app_osplookup`. Nothing replaces them. `MeetMe()` is not included in the 24.0.0 build. Create conference rooms with `ConfBridge()` ([`ConfBridge()`: create a conference room](../features/confbridge.md)). In 21, the SLA applications were split out of `app_meetme` into `app_sla`.

## Checking in your own build

Run commands to check whether the features in the table are really absent from the 24.0.0 build, and whether their replacements exist.

```console
$ bash -c 'for a in Macro MeetMe Monitor NoCDR DeadAGI SetAMAFlags ImportVar; do printf "%s: " $a; asterisk -rx "core show application $a" | head -n 1; done'
Macro: Your application(s) is (are) not registered
MeetMe: Your application(s) is (are) not registered
Monitor: Your application(s) is (are) not registered
NoCDR: Your application(s) is (are) not registered
DeadAGI: Your application(s) is (are) not registered
SetAMAFlags: Your application(s) is (are) not registered
ImportVar: Your application(s) is (are) not registered
$ bash -c 'for m in chan_sip app_macro res_monitor chan_skinny chan_mgcp chan_alsa; do printf "%s: " $m; asterisk -rx "module show like $m" | tail -n 1; done'
chan_sip: 0 modules loaded
app_macro: 0 modules loaded
res_monitor: 0 modules loaded
chan_skinny: 0 modules loaded
chan_mgcp: 0 modules loaded
chan_alsa: 0 modules loaded
```

The applications are `not registered`, and the modules show `0 modules loaded`. The replacement applications and functions all exist.

```console
$ bash -c 'for a in Gosub Return ConfBridge MixMonitor AGI; do printf "%s: " $a; asterisk -rx "core show application $a" | grep -c "Info about"; done'
Gosub: 1
Return: 1
ConfBridge: 1
MixMonitor: 1
AGI: 1
$ bash -c 'for f in CDR_PROP IMPORT DIALPLAN_EXISTS QUEUE_MEMBER; do printf "%s: " $f; asterisk -rx "core show function $f" | grep -c "Info about"; done'
CDR_PROP: 1
IMPORT: 1
DIALPLAN_EXISTS: 1
QUEUE_MEMBER: 1
```

**Do not copy the configuration examples in old material unchanged.** In your own version, run `core show application name` or `core show function name`, and use the item only after confirming that it exists.

## The replacement for `NoCDR()`: `CDR_PROP(disable)`

For a call that you do not want recorded, write `1` to `CDR_PROP(disable)` of the channel. Place one ordinary call (`997`) and one call with recording disabled (`996`), and compare.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 996,1,Set(CDR_PROP(disable)=1)
 same => n,Answer()
 same => n,Wait(1)
 same => n,Hangup()
exten => 997,1,Answer()
 same => n,Wait(1)
 same => n,Hangup()
```

```console
$ awk -F, '{print $2, $3, $(NF-3)}' /var/log/asterisk/cdr-csv/Master.csv
"alice" "997" "ANSWERED"
```

Only `997` remained in the call records, and `996` did not.

## Converting `sip.conf` to a PJSIP configuration

If you have a `sip.conf` of `chan_sip`, the conversion script that comes with the source (`contrib/scripts/sip_to_pjsip/sip_to_pjsip.py`) can produce a draft of `pjsip.conf`. Convert the following `sip.conf`.

```ini
[general]
context=default
udpbindaddr=0.0.0.0:5060
allowguest=no

[alice]
type=friend
host=dynamic
secret=alice-pass
context=internal
disallow=all
allow=ulaw
allow=alaw
qualify=yes
callerid="Alice" <100>
nat=force_rport,comedia
```

```console
$ cd /tmp/mig
$ python3 /usr/src/asterisk-24.0.0/contrib/scripts/sip_to_pjsip/sip_to_pjsip.py sip.conf pjsip.conf
Please, report any issue at:
    https://github.com/asterisk/asterisk/issues/
Reading sip.conf
Converting to PJSIP...
Writing pjsip.conf
$ cat pjsip.conf
;--
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
Non mapped elements start
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

[general]
udpbindaddr = 0.0.0.0:5060

[alice]
qualify = yes

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
Non mapped elements end
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
--;


[transport-udp]
type = transport
protocol = udp
bind = 0.0.0.0:5060

[alice]
type = aor
max_contacts = 1

[alice]
type = auth
username = alice
password = alice-pass

[alice]
type = endpoint
context = internal
disallow = all
allow = ulaw
allow = alaw
rtp_symmetric = yes
force_rport = yes
rewrite_contact = yes
callerid = "Alice" <100>
auth = alice
outbound_auth = alice
aors = alice
```

The single `[alice]` with `type=friend` was split into several sections: `transport`, `aor`, `auth`, and `endpoint` ([Endpoints, AORs, and auths: the three sections that describe an extension](../pjsip/objects.md)). `nat=force_rport,comedia` was mapped to `rtp_symmetric`, `force_rport`, and `rewrite_contact`.

**Options that could not be converted are left unchanged under `Non mapped elements` at the top of the output.** In this example, `qualify=yes` (the check that a location is alive) was not converted. In PJSIP, `qualify_frequency` in the `aor` sets the interval of the check in seconds ([Checking registration](../pjsip/registration.md)). Use the output of the conversion script as a draft, read `Non mapped elements` one by one, and fix them by hand.

Not run: actual registration of phones and calls with the converted configuration.
