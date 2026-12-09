# `Directory()`: find an extension by name

Someone from a client company does not know the extension number and says "Please put me through to Bob". You want a prompt that finds an extension from a person's name and can be used with just the keys of a phone. `Directory()` searches the names written in `voicemail.conf` with the phone's keys to find an extension.

## Finding an extension by entering a name

It is used in the form `Directory(voicemail-context,dialplan-context,options)`. The candidate names come from the names of the mailboxes (the name field in `voicemail.conf`) in the voicemail context given as the first argument (`default`). The call is connected to the person found by using the mailbox number as the destination in the dialplan context given as the second argument.

```ini

exten => 411,1,Directory(default,internal,f)
 same => n,Hangup()
```

The option `f` searches by the front part of the name field (the first name). Without it, the search is by last name. When the name field in `voicemail.conf` has only one word, that name is not treated as a last name and cannot be found without `f`. In a test, a one-word name (`Bob`) was not found by the default last-name search. If you write the first and last names separated by a space (`Bob Smith`), the last-name search works with the defaults.

From alice's phone, call `411` and enter the first three letters of `Bob` with the keys. B is on key 2, O on 6, and B on 2, so press `262`.

```console
$ grep -E 'Executing|Playing' /var/log/asterisk/full | sed -n '1,2p;/letters/p;/dir-instr/p'
[Dec  7 13:13:11] VERBOSE[54510][C-00000001] pbx.c: Executing [411@internal:1] Directory("PJSIP/alice-00000000", "default,internal,f") in new stack
[Dec  7 13:13:11] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'dir-welcome.ulaw' (language 'en')
[Dec  7 13:13:17] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'letters/b.ulaw' (language 'en')
[Dec  7 13:13:17] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'letters/o.ulaw' (language 'en')
[Dec  7 13:13:18] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'letters/b.ulaw' (language 'en')
[Dec  7 13:13:19] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'dir-instr.ulaw' (language 'en')
```

`Directory()` reads out the three letters entered (`b`, `o`, `b`) and confirms the candidate (`dir-instr`). When `1` is pressed to confirm, `Directory()` goes on to `[200@internal]` and rings bob's extension.

```console
$ grep -E 'Executing|ringing' /var/log/asterisk/full | tail -n 2
[Dec  7 13:13:22] VERBOSE[54510][C-00000001] pbx.c: Executing [200@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,6") in new stack
[Dec  7 13:13:22] VERBOSE[54510][C-00000001] app_dial.c: PJSIP/bob-00000001 is ringing
```

**What you enter is the first three letters of the name.** When several people share the same three letters, the candidates are read out one at a time for the caller to choose. If the input matches no one, the prompt `dir-nomatch` (no match found) plays, and the caller is taken back to the start.

To keep an extension out of the candidates, exclude it with a mailbox option. The name of an extension is one field in `voicemail.conf`, used both in the voicemail prompts and in the name search, so make it a name that people can read and understand.
