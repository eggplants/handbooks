# Configuration files

Configuration files go in `/etc/asterisk`. `make samples` installs the samples ([Directories and files: where configuration and sounds live](../architecture/files.md)). This appendix is a quick reference to the files used in this book, grouped by purpose. In 24.0.0, `sip.conf` and `users.conf` do not exist ([Migrating from older versions](migration.md)).

## The whole system and startup

| File | Contents |
|---|---|
| `asterisk.conf` | The locations of directories, the user to run as, and runtime options |
| `modules.conf` | The modules to load and those not to load (`noload`) ([Modules: the units that add and remove features](../architecture/modules.md)) |
| `logger.conf` | Log destinations and levels ([`logger.conf`: log destinations and levels](../logging/logger.md)) |

## Phones and outside lines

| File | Contents |
|---|---|
| `pjsip.conf` | Phones, outside lines, `transport`, and ACLs ([Connecting phones](../pjsip/README.md) and [Connecting to outside lines](../trunks/README.md)) |
| `pjsip_wizard.conf` | Creates several objects of `pjsip.conf` from one definition |
| `acl.conf` | Named ACLs ([Narrowing the ways in for an attack](../security/hardening.md)) |
| `rtp.conf` | The range of RTP ports, ICE, STUN, and TURN |
| `codecs.conf` | Codec settings |
| `indications.conf` | The tones of each country, such as the dial tone and the busy tone |

## The dialplan and features

| File | Contents |
|---|---|
| `extensions.conf` | The dialplan ([Dialplan basics](../dialplan/README.md)) |
| `features.conf` | In-call feature codes and parking ([Hold, parking, paging, and conferences](../features/README.md)) |
| `confbridge.conf` | Profiles of conference rooms |
| `musiconhold.conf` | Classes of music on hold |
| `voicemail.conf` | Voicemail mailboxes ([Voicemail](../voicemail/README.md)) |
| `queues.conf` | Queues and members ([Queues](../queues/README.md)) |
| `say.conf` | Rules for reading out numbers, dates, and times |

## Databases and external integration

| File | Contents |
|---|---|
| `res_odbc.conf` | ODBC connections ([Database integration](../database/README.md)) |
| `func_odbc.conf` | Definitions that turn SQL into dialplan functions |
| `extconfig.conf` | The mapping of tables for realtime configuration |
| `sorcery.conf` | Where objects such as those of PJSIP are read from |
| `manager.conf` | AMI ([Call files and AMI](../ami/README.md)) |
| `http.conf` | The built-in HTTP server (including the HTTPS listener) |
| `ari.conf` | ARI users ([ARI](../ari/README.md)) |

## Call records

| File | Contents |
|---|---|
| `cdr.conf` | The overall settings of CDR (`unanswered`, `congestion`, and so on) ([CDR and CEL: call records](../logging/cdr-cel.md)) |
| `cdr_custom.conf` | Output in which you decide the CDR fields and their order freely |
| `cdr_adaptive_odbc.conf` | Writes CDRs to fit the columns of a database table |
| `cel.conf`, `cel_custom.conf` | The overall settings of CEL, and its destination |

Other configuration files that this book did not cover, such as `iax.conf` (IAX2), `agents.conf`, and `amd.conf` (answering machine detection), are installed as samples too.

## Applying configuration changes

After you rewrite a configuration file, how to apply the change depends on the file.

| What changed | How to apply it |
|---|---|
| `extensions.conf` | `dialplan reload` |
| `pjsip.conf`, `acl.conf` | `module reload res_pjsip.so`, `module reload acl` |
| `logger.conf` | `logger reload` |
| `manager.conf` | `module reload manager` |
| `extconfig.conf`, `sorcery.conf` | A restart of Asterisk is needed |
| `cel_custom.conf`, `cdr_custom.conf` | If Asterisk started with the configuration empty, `module load` is needed |
| `features.conf` | `core reload` |

When in doubt, `core reload` rereads all the configuration. `extconfig.conf` and `sorcery.conf`, however, are not applied by `core reload`.
