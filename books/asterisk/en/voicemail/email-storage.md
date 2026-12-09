# Email notification and storage

You want to receive voicemail recordings by email, not only listen to them on the phone when you are back at your desk. You want to play a recording on a smartphone while you are out.

## Notifying by email

In `[general]` of `voicemail.conf`, write `attach=yes` and the command that sends mail (`mailcmd`). `mailcmd` is the command that Asterisk runs with the full text of the email on standard input, and its default is `/usr/sbin/sendmail -t`. This environment has no mail server, so a small script that only saves the full text of the email to a file is set as `mailcmd`, to check what the notification contains.

```console
$ bash -c "printf '#!/bin/sh\ncat > /tmp/last-mail.txt\n' > /usr/local/bin/mail-to-file && chmod +x /usr/local/bin/mail-to-file"
$ sed -i 's/^attach=no/attach=yes\nmailcmd=\/usr\/local\/bin\/mail-to-file/' /etc/asterisk/voicemail.conf
$ sed -n 1,9p /etc/asterisk/voicemail.conf
; /etc/asterisk/voicemail.conf
[general]
format=wav
serveremail=asterisk@pbx.example.com
attach=yes
mailcmd=/usr/local/bin/mail-to-file
maxsecs=60
minsecs=2
$ asterisk -rx 'module reload app_voicemail.so'
Module 'app_voicemail.so' reloaded successfully.
```

When alice leaves a message in bob's mailbox, a notification email is created.

```console
$ bash -c "grep -aE '^(From|To|Subject|X-Asterisk-CallerID|Content-Type|Content-Description)' /tmp/last-mail.txt"
From: Asterisk PBX <asterisk@pbx.example.com>
To: "Bob" <bob@example.com>
Subject: [PBX]: New message 1 in mailbox 200
X-Asterisk-CallerID: alice
Content-Type: multipart/mixed; boundary="----voicemail_120054627255828599"
Content-Type: text/plain; charset=ISO-8859-1
Content-Type: audio/x-wav; name="msg0000.wav"
Content-Description: Voicemail sound attachment.
$ bash -c "sed -n '/^Dear/,/Thanks/p' /tmp/last-mail.txt"
Dear Bob:

	Just wanted to let you know you were just left a 0:04 long message (number 1)
in mailbox 200 from alice, on Monday, December 07, 2026 at 01:14:36 PM so you might
want to check it when you get a chance.  Thanks!
```

The sender is the value of `serveremail`, and the recipient is the email address written for the mailbox. The body contains the length of the message (`0:04`), the mailbox, the caller, and the time received. Because of `attach=yes`, the recording is a base64-encoded attachment named `msg0000.wav` (`Content-Type: audio/x-wav`).

The subject and body can be changed with `emailsubject` and `emailbody`. Variables such as `${VM_NAME}`, `${VM_DUR}`, and `${VM_CALLERID}` can be used in the body.

Whether the recording in the mailbox is kept or deleted after the email notification is decided by the mailbox settings. Even after you receive it by email, the recording stays in `INBOX` until you listen to it on the phone.

## Where recordings are stored

By default, recordings are saved as files under `/var/spool/asterisk/voicemail` (file system storage). For a large PBX, or when several Asterisk servers share the messages, the storage can be changed.

| Storage | Description |
|---|---|
| File system | The default. `/var/spool/asterisk/voicemail/<context>/<number>/` |
| IMAP | Saves to a mailbox on a mail server (IMAP). You can listen to recordings in your email inbox |
| Database (ODBC) | Saves recordings in a database table |

IMAP and ODBC storage are separate modules of `app_voicemail` (`app_voicemail_imap` and `app_voicemail_odbc`), chosen at build time. The sample `modules.conf` sets these two to `noload` ([Modules: the units that add and remove features](../architecture/modules.md)). Neither is built in the environment of this book, so they were not verified by running them.

Recording files contain what was said in calls, so make the storage directory unreadable by anyone other than the `asterisk` user.
