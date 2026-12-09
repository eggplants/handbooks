# Directories and files: where configuration and sounds live

You want to fix a setting but do not know which file holds it. You want to retrieve a recording but do not know where it is saved. Asterisk keeps each kind of file in a fixed directory.

![The six locations: configuration, modules, sounds and keys, the spool, logs, and the control socket](../images/directories.svg)

## Locations

| Directory | What it holds |
|---|---|
| `/etc/asterisk` | Configuration files (`*.conf`) |
| `/usr/lib/asterisk/modules` | Modules (`*.so`) |
| `/var/lib/asterisk` | Sound files (`sounds`), music on hold (`moh`), AGI scripts (`agi-bin`), AstDB (`astdb.sqlite3`), keys (`keys`), and more |
| `/var/spool/asterisk` | Things waiting to be processed and things that were generated: voicemail (`voicemail`), call files (`outgoing`), and recordings (`monitor`, `recording`) |
| `/var/log/asterisk` | Logs: `full`, `messages.log`, call records (`cdr-csv`, `cdr-custom`), and `queue_log` |
| `/var/run/asterisk` | Files that exist only while Asterisk runs: `asterisk.ctl`, the socket that the CLI connects to, and `asterisk.pid` |

This is the default layout after `./configure` and `make install` from source. Distribution packages may put files elsewhere. The actual locations are set by `[directories]` in `/etc/asterisk/asterisk.conf`, which looks like this in the sample.

```console
$ grep -E '^(ast[a-z]+dir) =>' /etc/asterisk/asterisk.conf
astcachedir => /var/cache/asterisk
astetcdir => /etc/asterisk
astmoddir => /usr/lib/asterisk/modules
astvarlibdir => /var/lib/asterisk
astdbdir => /var/lib/asterisk
astkeydir => /var/lib/asterisk
astdatadir => /var/lib/asterisk
astagidir => /var/lib/asterisk/agi-bin
astspooldir => /var/spool/asterisk
astrundir => /var/run/asterisk
astlogdir => /var/log/asterisk
astsbindir => /usr/sbin
```

The sample `asterisk.conf` writes these as a template, `[directories](!)`. A section marked with `(!)` is not read as configuration, so the compile-time defaults apply. To change a location, rewrite this line as `[directories]`.

## What is actually there

```console
$ ls /var/lib/asterisk
agi-bin
astdb.sqlite3
documentation
firmware
images
keys
moh
phoneprov
rest-api
scripts
sounds
static-http
third-party
$ ls /var/spool/asterisk
dictate
meetme
monitor
outgoing
recording
system
tmp
voicemail
$ ls /var/log/asterisk
cdr-csv
cdr-custom
cel-custom
full
messages.log
queue_log
$ ls /var/run/asterisk
asterisk.ctl
asterisk.pid
```

Under `/var/lib/asterisk/sounds` there is one directory per language (`en`, `ja`). [Switching the language of sound prompts](../i18n/language.md) covers switching languages.

## The configuration files that `make samples` installs

`make samples` takes the 100-odd samples in `configs/samples/` and puts them in `/etc/asterisk` under names without `.sample`.

```console
$ ls /etc/asterisk | wc -l
106
$ ls /etc/asterisk | head -n 12
acl.conf
adsi.conf
aeap.conf
agents.conf
alarmreceiver.conf
amd.conf
app_skel.conf
ari.conf
ast_debug_tools.conf
asterisk.adsi
asterisk.conf
calendar.conf
```

The samples are mostly comments that describe each option. **`make samples` renames an existing configuration file of the same name to `.old` and then overwrites it.** Run on a PBX in service, it puts the configuration back to its initial state, so use it only on a new installation. `make samples OVERWRITE=n` skips existing files that you do not want replaced ([Building from source](../install/build.md) confirms this by running it).

The appendix lists the configuration files and the role of each in [Configuration files](../appendix/config-files.md).

## How configuration files are written

Every `*.conf` file uses the same INI-like format.

- `[name]` starts a section. Inside a section you list lines of the form `option = value`.
- A comment runs from `;` to the end of the line.
- `#include filename` pulls in another file.

```ini
; /etc/asterisk/example.conf (an example of the format)
[general]
setting = value ; a comment at the end of the line
#include "other.conf"
```
