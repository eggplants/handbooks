# Paging

You want to call out to everyone at once through the speakers of every phone in the office. It is a broadcast that expects no reply, like "Please gather in the meeting room".

## `Page()`: play to several phones at once

`Page(destination&destination...)` calls every destination and plays the caller's voice one way to the phones that answer. If the phones are set to answer automatically without ringing (auto-answer), it sounds like a broadcast.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 710,1,Page(PJSIP/bob&PJSIP/carol)
 same => n,Hangup()
```

When alice calls `710`, bob and carol answer automatically.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             710@internal:1                   Up      ConfBridge(319739287)
CBAnn/319739287-00000000;2                                       s@default:1                      Up      (None)
CBAnn/319739287-00000000;1                                       s@default:1                      Up      (None)
PJSIP/bob-00000001                                               s@internal:1                     Up      ConfBridge(319739287)
PJSIP/carol-00000002                                             s@internal:1                     Up      ConfBridge(319739287)
5 active channels
1 active call
1 call processed
$ asterisk -rx 'confbridge list'
Conference Bridge Name           Users  Marked Locked Muted
================================ ====== ====== ====== =====
319739287                             3      1 No     No
```

Inside, `Page()` is a conference room. It creates a conference room with an automatically assigned name, as in `ConfBridge(319739287)`, and alice joins it together with bob and carol, who were called. The person who created the conference room is alice (`Marked` is 1). `CBAnn` is an internal channel that plays the announcements of the conference room.

`Page()` does not add the SIP headers that make the destination phones answer automatically (`Alert-Info` or `Call-Info`). The SIP messages, when examined, had no such headers. Whether the page sounds like a broadcast is decided by the settings on the destination phones (auto-answer). A phone that is not set to auto-answer rings as for an ordinary incoming call.

## Options

List options in the second argument of `Page()`.

| Option | Meaning |
|---|---|
| `d` | Full duplex. The caller also hears the voices from the destination phones. The default is one-way |
| `i` | Ignore attempts by a destination phone to forward the call to another number |
| `q` | Do not play the beep to the caller |
| `r` | Record the page to a file |
| `s` | Call only the destinations whose device state is not in use (`NOT_INUSE`) |
| `A(x)` | Play an announcement (`x`) to all the destinations first |

The third argument of `Page()` is the number of seconds to keep ringing. `core show application Page` describes all the options.

## When to use it

Gather the destinations for paging in one context, by number or by floor. Restrict who can use which paging number ([Security](../security/README.md)). **A page is heard by the people around every destination phone.** The content of a private call, or a page made by mistake, is heard by everyone. Put the paging numbers only in the contexts of the extensions that have permission.
