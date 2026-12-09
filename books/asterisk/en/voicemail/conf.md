# `voicemail.conf`: create mailboxes

Create mailboxes for the three users alice, bob, and carol. Start by writing `voicemail.conf`.

## Writing the configuration file

```ini
; /etc/asterisk/voicemail.conf
[general]
format=wav
serveremail=asterisk@pbx.example.com
attach=no
maxsecs=60
minsecs=2

[default]
100 => 1234,Alice,alice@example.com
200 => 1234,Bob,bob@example.com
300 => 1234,Carol,carol@example.com
```

`voicemail.conf` has three parts.

- `[general]`: settings for voicemail as a whole
- `[zonemessages]`: time zones and formats for reading out the time a message was received (optional)
- Other sections, such as `[default]`: voicemail contexts, which list mailboxes

The options written in `[general]` mean the following.

| Option | Meaning |
|---|---|
| `format` | The format of the recording files: `wav` (uncompressed), `wav49` (GSM in a WAV container), `gsm`, and others. Joining formats with vertical bars, as in `wav49\|gsm\|wav`, saves in several formats |
| `serveremail` | The sender of the notification emails |
| `attach` | Whether to attach the recording to the notification email |
| `maxsecs` | The maximum length of one message, in seconds |
| `minsecs` | Messages shorter than this are not saved. In the sample, the default is no limit |

A mailbox is written in the form `number => password,name,email`. A fourth field can hold a pager address, and a fifth can hold settings for that mailbox alone (separated by vertical bars, as in `attach=no\|tz=central`). A mailbox is not identified by its number alone. The rest of the Asterisk configuration refers to it in the form `number@context` (`200@default`).

The `voicemail.conf` that `make samples` installs has a sample mailbox, `1234 => 4242,Example Mailbox,root@localhost`. On a PBX in real use, delete the sample, and do not leave passwords as they are in the sample.

## Applying and checking

```console
$ asterisk -rx 'module reload app_voicemail.so'
Module 'app_voicemail.so' reloaded successfully.
$ asterisk -rx 'voicemail show users'
Context    Mbox  User                      Zone       NewMsg
default    100   Alice                                     0
default    200   Bob                                       0
default    300   Carol                                     0
3 voicemail users configured.
```

`voicemail show users` lists the defined mailboxes and the number of new messages not yet heard (`NewMsg`). The time zone settings written in `[zonemessages]` can be checked with `voicemail show zones`. This file defines none, so the command reports that no zones are defined and fails.

Messages are stored in `/var/spool/asterisk/voicemail/<context>/<number>/`. The actual files are checked after a recording ([`VoiceMail()` and `VoiceMailMain()`: use voicemail](dialplan.md)).
