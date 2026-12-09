# `VoiceMail()` and `VoiceMailMain()`: use voicemail

A mailbox is of no use without a dialplan that connects unanswered calls to it and an entry point for listening to the messages.

## Recording when there is no answer

When `Dial()` returns without an answer, the next line executes `VoiceMail()`.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,10)
 same => n,VoiceMail(100@default,u)
 same => n,Hangup()
exten => 200,1,Dial(PJSIP/bob,6)
 same => n,VoiceMail(200@default,u)
 same => n,Hangup()
exten => *98,1,VoiceMailMain(@default)
 same => n,Hangup()
```

`VoiceMail(200@default,u)` lets the caller leave a message in mailbox `200` of the `default` context. The option `u` in the second argument plays the prompt that says the person cannot take the call right now (`unavailable`). `b` plays the prompt that says the person is busy (`busy`), and `s` skips the prompt that explains how to leave a message (`vm-intro`).

Here alice calls `200`, and bob does not answer. The ringing stops after 6 seconds, and the recording prompt plays. After the prompt, alice sends a few seconds of voice and hangs up.

```console
$ grep -E 'Executing|Recording|vm-' /var/log/asterisk/full
[Dec  7 13:10:35] VERBOSE[54065][C-00000001] pbx.c: Executing [200@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,6") in new stack
[Dec  7 13:10:41] VERBOSE[54065][C-00000001] pbx.c: Executing [200@internal:2] VoiceMail("PJSIP/alice-00000000", "200@default,u") in new stack
[Dec  7 13:10:41] VERBOSE[54065][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'vm-theperson.ulaw' (language 'en')
[Dec  7 13:10:46] VERBOSE[54065][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'vm-isunavail.ulaw' (language 'en')
[Dec  7 13:10:47] VERBOSE[54065][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'vm-intro.ulaw' (language 'en')
[Dec  7 13:10:53] VERBOSE[54065][C-00000001] app_voicemail.c: Recording the message
$ asterisk -rx 'voicemail show users'
Context    Mbox  User                      Zone       NewMsg
default    100   Alice                                     0
default    200   Bob                                       1
default    300   Carol                                     0
3 voicemail users configured.
```

`VoiceMail()` played `vm-isunavail` (is unavailable) and `vm-intro` (please leave your message after the tone). After the beep, `Recording the message` appeared and recording began. Recording ends when the caller hangs up. The count of new messages in mailbox `200`, which belongs to bob, became 1.

```console
$ ls -l /var/spool/asterisk/voicemail/default/200/INBOX
total 40
-rw-rw-rw- 1 asterisk asterisk   271 Dec  7 13:10 msg0000.txt
-rw-r--r-- 1 asterisk asterisk 34604 Dec  7 13:10 msg0000.wav
$ cat /var/spool/asterisk/voicemail/default/200/INBOX/msg0000.txt
;
; Message Information file
;
[message]
origmailbox=200
context=internal
exten=200
rdnis=unknown
priority=2
callerchan=PJSIP/alice-00000000
callerid=alice
origdate=Mon Dec  7 04:10:53 AM UTC 2026
origtime=1796616653
category=
msg_id=1796616653-00000000
flag=
duration=2
```

A recording is saved under `INBOX` as two files: the audio file (`msg0000.wav`) and an information file (`msg0000.txt`). The information file holds the caller's number (`callerid`), the time of the call (`origdate`, `origtime`), and the length (`duration`, in seconds). `origdate` is written in UTC (Coordinated Universal Time). Besides `INBOX` (new messages), a mailbox has other folders, such as `Old` for messages that have been heard.

Only `msg0000.txt` is `-rw-rw-rw-`, because the voicemail module sets the permissions of the information file to 0666 regardless of `umask` (`VOICEMAIL_FILE_MODE` in the source). `msg0000.wav` follows `umask` and is `-rw-r--r--`.

## MWI: light the lamp on the phone

The feature that makes a phone show the number of messages on its screen or its lamp is called MWI (Message Waiting Indication). There are two MWI methods, and they are written in different places in `pjsip.conf`.

| Method | Where to write it | What happens |
|---|---|---|
| Subscription (solicited) | `mailboxes` in the `aor` | The phone asks to subscribe with `SUBSCRIBE`, and Asterisk notifies it with `NOTIFY` |
| Notification only (unsolicited) | `mailboxes` in the `endpoint` | Asterisk sends `NOTIFY` even if the phone does not subscribe |

**For one extension, do not write `mailboxes` in both the `endpoint` and the `aor`.** If you write it in both, the subscription from the phone is rejected with `500 Server Internal Error`. The Asterisk log (debug) shows `Endpoint 'bob' already configured for unsolicited MWI ... Denying MWI subscription`. If the phone subscribes, write it only in the `aor`.

The phone of bob uses the subscription method. Write `mailboxes` in the `aor`.

```console
$ sed -i '/^\[bob\](aor-phone)/a mailboxes=200@default' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

When the phone subscribes, Asterisk sends the state of the mailbox to the phone with `NOTIFY`. Check it in the log on the phone side (bob's phone has one new message at this point).

```console
$ bash -c "grep -A2 'MWI for' /var/log/baresip.log | tail -n 3"
----- MWI for sip:bob@192.168.50.10 -----
Messages-Waiting: yes
Voice-Message: 1/0 (0/0)
```

`Messages-Waiting: yes` shows that there are new messages, and `Voice-Message: 1/0` shows one new message and zero heard.

## Listening to messages: `VoiceMailMain()`

Calling `*98` runs `VoiceMailMain(@default)`. It asks for the mailbox number and the password, entered with the keys of the phone.

```console
$ grep -E 'Executing|Playing' /var/log/asterisk/full | sed -n '1,4p;/msg0000/p'
[Dec  7 13:11:04] VERBOSE[54114][C-00000002] pbx.c: Executing [*98@internal:1] VoiceMailMain("PJSIP/bob-00000002", "@default") in new stack
[Dec  7 13:11:04] VERBOSE[54114][C-00000002] file.c: <PJSIP/bob-00000002> Playing 'vm-login.ulaw' (language 'en')
[Dec  7 13:11:08] VERBOSE[54114][C-00000002] file.c: <PJSIP/bob-00000002> Playing 'vm-password.ulaw' (language 'en')
[Dec  7 13:11:12] VERBOSE[54114][C-00000002] file.c: <PJSIP/bob-00000002> Playing 'vm-youhave.ulaw' (language 'en')
[Dec  7 13:11:25] VERBOSE[54114][C-00000002] file.c: <PJSIP/bob-00000002> Playing '/var/spool/asterisk/voicemail/default/200/INBOX/msg0000.slin' (language 'en')
```

When bob enters the mailbox `200` (the number followed by `#`) and the password `1234` (also followed by `#`), a prompt says that there is one new message. Pressing `1` plays the new messages. The last line of the log shows that the stored `msg0000` was played.

The prompts after a message (`vm-advopts` and others) read out the keys for each operation. Here `7` is pressed to delete the message.

```console
$ asterisk -rx 'voicemail show users' | head -n 4
Context    Mbox  User                      Zone       NewMsg
default    100   Alice                                     0
default    200   Bob                                       0
default    300   Carol                                     0
$ ls /var/spool/asterisk/voicemail/default/200/INBOX
$ grep -E 'Messages-Waiting' /var/log/baresip.log | tail -n 1
Messages-Waiting: no
```

The count of new messages is 0, `INBOX` is empty, and the lamp on the phone has gone out (`Messages-Waiting: no`).

**By default, mailbox passwords are simple values like `1234`, which can be brute-forced with the keys of a phone.** The voicemail entry point (`*98`) is often set up so that it can also be reached from outside lines. Set strong passwords (numbers with many digits) for an entry point that can be called from outside.

## Going straight into your own mailbox

`VoiceMailMain(@default)` asks for the mailbox number. To spare the owner of an extension from entering the number when calling from their own phone, specify the mailbox, as in `VoiceMailMain(200@default)`, so that only the password is asked for. The `s` option skips the password check as well. Skipping the password check is dangerous where people other than the owner can use the phone, so if you use it, limit it to a context that only the internal phones can enter.
