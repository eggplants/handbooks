# Voicemail

You call an extension, but the person is not at their desk. Does the caller have to hang up without leaving anything? Voicemail in Asterisk (an answering machine) records the caller's voice when a call goes unanswered, so that the owner of the extension can listen to it later.

![The flow from an unanswered call through recording, storage, and the lamp lighting up, to playback](../images/voicemail-flow.svg)

The flow is as follows. When a call to an extension goes unanswered, the dialplan executes `VoiceMail()`. `VoiceMail()` plays a prompt and then records the caller's voice to a file. The recording is saved in the mailbox directory (`/var/spool/asterisk/voicemail`), and the lamp on the owner's phone (MWI, message waiting indication) lights up. The owner calls a number that runs `VoiceMailMain()` and listens to the messages. With the right settings, Asterisk can also send a notification by email with the recording attached.

Mailboxes are defined in `voicemail.conf`. They are tied to the phones in `pjsip.conf` (the lamp) and in the dialplan (recording and playback).
