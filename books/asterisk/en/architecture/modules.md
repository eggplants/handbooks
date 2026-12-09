# Modules: the units that add and remove features

A phone will not connect over SIP. When you look for the cause, the first thing you want to know is probably whether the module that handles SIP is loaded. The CLI shows the state of the modules.

## Kinds of modules

The prefix of the file name tells the kind of module. The table also shows how many modules of each kind are loaded in this build.

| Prefix | Role | Count |
|---|---|---|
| `chan_` | Channel drivers. They handle communication with phones and outside lines (`chan_pjsip`) | 7 |
| `app_` | Dialplan applications (`app_dial`, `app_voicemail`, `app_queue`) | 76 |
| `func_` | Dialplan functions (`func_strings`, `func_odbc`) | 59 |
| `res_` | Resources that other modules use: the SIP implementation (`res_pjsip*`), music on hold, parking, ARI, and so on | 127 |
| `codec_` | Audio conversion (`codec_ulaw`, `codec_gsm`) | 11 |
| `format_` | Reading and writing sound files (`format_wav`, `format_gsm`) | 27 |
| `bridge_` | Kinds of bridges (two-party calls, conferences) | 7 |
| `cdr_` | Destinations for call detail records (CDR) | 6 |
| `cel_` | Destinations for channel event logging (CEL) | 4 |
| `pbx_` | Ways of writing the dialplan (`pbx_config`, `pbx_ael`, `pbx_lua`) | 6 |

The count for `res_` stands out. The SIP features are split into `res_pjsip` and the dozens of `res_pjsip_*` modules built on it.

## `module show`: list the loaded modules

```console
$ asterisk -rx 'module show like pbx_'
Module                         Description                              Use Count  Status      Support Level
pbx_ael.so                     Asterisk Extension Language Compiler     0          Running          extended
pbx_config.so                  Text Extension Configuration             0          Running              core
pbx_dundi.so                   Distributed Universal Number Discovery ( 0          Running          extended
pbx_loopback.so                Loopback Switch                          0          Running              core
pbx_realtime.so                Realtime Switch                          0          Running          extended
pbx_spool.so                   Outgoing Spool Support                   0          Running              core
6 modules loaded
```

Only the modules whose names contain the string after `like` are listed. `Use Count` is the number of things (calls or other modules) using the module now, and the module cannot be unloaded while it is not 0. `Support Level` shows how far the project maintains the module and is one of `core`, `extended`, or `deprecated`. A `deprecated` module will be removed in a future version.

`module show` without arguments lists every module.

```console
$ asterisk -rx 'module show' | tail -n 1
335 modules loaded
```

## `module unload` / `module load`: swap modules

You can remove a module without stopping Asterisk. Removing a module that provides an application makes the application disappear.

```console
$ asterisk -rx 'core show application PlayTones' | head -n 2

  -= Info about Application 'PlayTones' =-
$ asterisk -rx 'module unload app_playtones.so'
Unloaded app_playtones.so
$ asterisk -rx 'core show application PlayTones'
Your application(s) is (are) not registered
Command 'core show application PlayTones' failed.
$ asterisk -rx 'module load app_playtones.so'
Loaded app_playtones.so
$ asterisk -rx 'core show application PlayTones' | head -n 2

  -= Info about Application 'PlayTones' =-
```

**A module in use is not removed even if you run `module unload`.** For example, the module of a codec that a channel is using in a call cannot be removed until the call ends. If you only want to reread the configuration, `module reload` is safer than unloading the module and loading it again.

```console
$ asterisk -rx 'module reload res_musiconhold.so'
Module 'res_musiconhold.so' reloaded successfully.
```

## `modules.conf`: decide which modules load at startup

`/etc/asterisk/modules.conf` decides which modules are loaded at startup. `make samples` installs the following.

```console
$ grep -v '^;' /etc/asterisk/modules.conf | grep -v '^$'
[modules]
autoload=yes
noload = res_hep.so
noload = res_hep_pjsip.so
noload = res_hep_rtcp.so
noload = app_voicemail_imap.so
noload = app_voicemail_odbc.so
```

`autoload=yes` loads every module in the module directory. Only the modules listed with `noload` are excluded. Here `res_hep` and the two voicemail modules that store messages in IMAP and ODBC are left out. Listing the modules you do not use under `noload` makes startup faster and reduces the surface open to attack. The opposite approach also exists: set `autoload=no` and list each module to load with `load`.

Which modules are built is chosen at build time (`make menuselect`). [Building from source](../install/build.md) covers this.
