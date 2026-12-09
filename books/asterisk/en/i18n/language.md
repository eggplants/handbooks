# Switching the language of sound prompts

You want the prompts in Japanese. This section checks where you specify the language, and which one.

## Where the sound files live

The sounds are under `/var/lib/asterisk/sounds`, divided into directories named after the languages.

```console
$ ls /var/lib/asterisk/sounds
custom
en
ja
$ bash -c "ls /var/lib/asterisk/sounds/en | wc -l; ls /var/lib/asterisk/sounds/ja | wc -l"
726
373
```

There are `en` and `ja`. `ja` holds files with the same names as the prompts in `en` (`hello-world`, `vm-intro`, and so on), as Japanese audio. The file extension tells the format (`.ulaw`, `.gsm`), and the one that fits the codec of the channel is chosen. The Japanese sounds were installed by selecting `CORE-SOUNDS-JA-ULAW` in `menuselect` at build time ([Building from source](../install/build.md)).

## Three places to specify the language

| Place | How to write it | Scope |
|---|---|---|
| `asterisk.conf` | `defaultlanguage = ja` | The global default. Used when nothing else is specified |
| `endpoint` | `language=ja` | Calls that come from that extension |
| Dialplan | `Set(CHANNEL(language)=ja)` | That call, from that point on |

`core show settings` shows the current default.

```console
$ bash -c "asterisk -rx 'core show settings' | grep -i 'language'"
  Default language:            en
  Language prefix:             Enabled
```

`Default language` is `en`. A setting with a narrower scope takes precedence over one with a wider scope. Write `language=ja` in the `endpoint` and play `600` (`hello-world`) from alice.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()

exten => 801,1,Answer()
 same => n,Set(CHANNEL(language)=ja)
 same => n,Playback(hello-world)
 same => n,Hangup()

exten => 802,1,Answer()
 same => n,Set(CHANNEL(language)=fr)
 same => n,Playback(hello-world)
 same => n,Hangup()
```

```console
$ sed -i '/^\[endpoint-internal\](!)/a language=ja' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'dialplan reload'
Dialplan reloaded.
$ asterisk -rx 'pjsip show endpoint alice' | grep -E '^ language'
 language                           : ja
```

```console
$ bash -c "grep Playing /var/log/asterisk/full | sed 's/.*Playing //'"
'hello-world.ulaw' (language 'ja')
```

The log says `(language 'ja')`, and the `hello-world` in the `ja` directory was played. Just by specifying `language=ja` for the calling extension, the prompt became Japanese with no change to the dialplan.

To change the language partway through a call, use `Set(CHANNEL(language)=...)` in the dialplan. For example, ask "1 for English, 2 for Japanese" with `Background()`, call `Set()` according to the number pressed, and switch the prompts that follow.

## When the language directory has no file

What happens if you specify a language that does not exist? Specify `fr` (French). There is no `/var/lib/asterisk/sounds/fr`.

```console
$ bash -c "grep Playing /var/log/asterisk/full | sed 's/.*Playing //'"
'hello-world.ulaw' (language 'fr')
```

The log says `(language 'fr')`, but what was played is the English `hello-world`. Files are searched for in this order: the specified language (for a form with a region, such as `fr_CA`, also `fr`, with everything from the `_` dropped), then no language, then the default language (`en`) (`main/file.c` in the source). **If the specified language has no file, there is no error, and the English sound plays.** When the sound is not in the language you expected, do not go by the language name in the log. Check whether the file actually exists in the directory.

Besides the language directories, the sound file location also needs a place for sounds that you record yourself. [Building an auto attendant](../auto-attendant/build.md) covers recording your own prompts.
