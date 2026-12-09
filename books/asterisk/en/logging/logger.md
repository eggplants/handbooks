# `logger.conf`: log destinations and levels

Once Asterisk has started, which logs go where? First check the state right after building from source and running `make samples`.

```console
$ asterisk -rx 'logger show channels'
Logger queue limit: 1000

Channel                             Type     Formatter  Status    Configuration
-------                             ----     ---------  ------    -------------
/var/log/asterisk/full              File     default    Enabled    - NOTICE WARNING ERROR VERBOSE
/var/log/asterisk/messages.log      File     default    Enabled    - NOTICE WARNING ERROR
                                    Console  default    Enabled    - NOTICE WARNING ERROR VERBOSE
```

There are three destinations: the files `full` and `messages.log`, and the console. The `Configuration` column is the kinds (levels) of log that go to each destination. The configuration is written in `[logfiles]` of `/etc/asterisk/logger.conf`, in the form `destination => levels`.

## Deciding destinations and levels

Write the following in `logger.conf`.

```ini
; /etc/asterisk/logger.conf
[general]
dateformat=%F %T.%3q
rotatestrategy=sequential

[logfiles]
console => notice,warning,error
messages.log => notice,warning,error
full.log => notice,warning,error,verbose(3),dtmf
security.log => security
errors.json => [json]warning,error
plain.log => [plain]notice,warning,error
```

`[general]` holds the settings for the whole.

| Option | Meaning |
|---|---|
| `dateformat` | How times are written. It is a `strftime(3)` format, and `%3q` is milliseconds |
| `rotatestrategy` | How `logger rotate` behaves (described later) |

A line in `[logfiles]` is `destination => [formatter]level,level,...`. The name of the destination decides its type.

| Destination | Type |
|---|---|
| `console` | The Asterisk console |
| A name like `syslog.local0` | A syslog facility |
| Anything else | A file. A relative path is taken from the log directory (`/var/log/asterisk`), and a path that starts with `/` is absolute |

The levels are as follows.

| Level | Meaning |
|---|---|
| `notice`, `warning`, `error` | Notices, warnings, and errors |
| `verbose(N)` | The progress of call handling. `N` is the verbosity (the larger, the more detailed), and if it is omitted, the current value of the console is followed |
| `debug`, `trace` | Details for developers. The verbosity of `debug` is set for the whole system with `core set debug N` |
| `dtmf`, `fax` | Key presses and fax records |
| `security` | Security events such as authentication failures |
| `*` | All levels |

```console
$ asterisk -rx 'logger reload'
$ asterisk -rx 'logger show channels'
Logger queue limit: 1000

Channel                             Type     Formatter  Status    Configuration
-------                             ----     ---------  ------    -------------
/var/log/asterisk/plain.log         File     plain      Enabled    - NOTICE WARNING ERROR
/var/log/asterisk/errors.json       File     json       Enabled    - WARNING ERROR
/var/log/asterisk/security.log      File     default    Enabled    - SECURITY
/var/log/asterisk/full.log          File     default    Enabled    - NOTICE WARNING ERROR VERBOSE DTMF
/var/log/asterisk/messages.log      File     default    Enabled    - NOTICE WARNING ERROR
                                    Console  default    Enabled    - NOTICE WARNING ERROR VERBOSE
```

`logger reload` rereads `logger.conf` and recreates the destinations.

## Formatters: choose the shape of the log

Putting `[default]`, `[plain]`, or `[json]` in front of the levels changes how the log is written. See how the same warning comes out at the three destinations. A dialplan that plays a sound file that does not exist triggers the warning.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 990,1,Answer()
 same => n,Playback(no-such-sound-file)
 same => n,Hangup()
```

```console
$ bash -c "grep WARNING /var/log/asterisk/messages.log | tail -n 1"
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001] app_playback.c: Playback failed on Local/990@internal-00000000;2 for no-such-sound-file
$ bash -c "grep WARNING /var/log/asterisk/plain.log | tail -n 1"
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001]: app_playback.c:523 playback_exec: Playback failed on Local/990@internal-00000000;2 for no-such-sound-file
$ bash -c "grep WARNING /var/log/asterisk/errors.json | tail -n 1"
{"hostname":"","timestamp":"2026-12-07 13:45:12.630","identifiers":{"lwp":62960,"callid":"[C-00000001]"},"logmsg":{"location":{"filename":"app_playback.c","function":"playback_exec","line":523},"level":"WARNING","message":"Playback failed on Local/990@internal-00000000;2 for no-such-sound-file\n"}}
```

`[default]` is one readable line. `[plain]` also adds the source location (`app_playback.c:523 playback_exec`) and emits no color control characters. `[json]` is one JSON object per line, which is easy to feed into log collection systems (ELK, Loki, and so on).

## Following one call by its call ID

A call ID such as `[C-00000001]` is attached at the head of a log line. The lines of the same call (all the channels that the call creates) carry the same ID, so you can pull the course of one call out of a log where other calls are mixed in. The ID is attached when `use_callids` in `logger.conf` is `yes` (the default).

```console
$ bash -c "grep -o '\[C-[0-9a-f]*\]' /var/log/asterisk/full.log | sort -u"
[C-00000001]
$ bash -c "grep 'C-00000001' /var/log/asterisk/full.log | cut -c1-150"
[2026-12-07 13:45:12.129] VERBOSE[62960][C-00000001] pbx.c: Executing [990@internal:1] Answer("Local/990@internal-00000000;2", "") in new stack
[2026-12-07 13:45:12.630] VERBOSE[62960][C-00000001] pbx.c: Executing [990@internal:2] Playback("Local/990@internal-00000000;2", "no-such-sound-file")
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001] file.c: File no-such-sound-file does not exist in any format
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001] file.c: Unable to open no-such-sound-file (format (slin))
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001] app_playback.c: Playback failed on Local/990@internal-00000000;2 for no-such-sound-file
[2026-12-07 13:45:12.630] VERBOSE[62960][C-00000001] pbx.c: Executing [990@internal:3] Hangup("Local/990@internal-00000000;2", "") in new stack
[2026-12-07 13:45:12.630] VERBOSE[62960][C-00000001] pbx.c: Spawn extension (internal, 990, 3) exited non-zero on 'Local/990@internal-00000000;2'
```

## The security log

The `security` level carries security events, such as a failed registration of a phone. Have alice's phone register with a wrong password.

```console
$ bash -c "grep -o 'SecurityEvent=\"[A-Za-z]*\"\|AccountID=\"[^\"]*\"' /var/log/asterisk/security.log | paste - - | head -n 3"
SecurityEvent="ChallengeSent"	AccountID="alice"
SecurityEvent="ChallengeResponseFailed"	AccountID="alice"
SecurityEvent="ChallengeResponseFailed"	AccountID="alice"
$ bash -c "grep -m1 'Failed to authenticate' /var/log/asterisk/messages.log | cut -c1-210"
[2026-12-07 13:45:16.297] NOTICE[62856] res_pjsip/pjsip_distributor.c: Request 'REGISTER' from '<sip:alice@192.168.50.10>' failed for '192.168.50.31:5060' (callid: 0decaeb462601d1c) - Failed to authenticate
```

`ChallengeResponseFailed` (the password was wrong) is recorded in `security.log`, and a `Failed to authenticate` notice also appears in `messages.log`. That line contains the source address and port, so it is a clue for spotting brute-force attacks ([Narrowing the ways in for an attack](../security/hardening.md)).

## Rotation

Left alone, log files grow. `logger rotate` moves the file being written aside and starts writing to a new one.

```console
$ asterisk -rx 'logger rotate'
$ bash -c "ls /var/log/asterisk | grep -E '^(full|messages)\.log'"
full.log
full.log.0
messages.log
messages.log.0
```

`rotatestrategy` decides the names of the files moved aside.

| Value | Behavior |
|---|---|
| `sequential` (the default) | Number the files moved aside `.0`, `.1`, and so on, with larger numbers for newer files |
| `rotate` | The older the file, the larger its number (the behavior familiar to Unix administrators) |
| `timestamp` | Attach the time instead of a number |
| `none` | Do not rotate. Leave it to an external tool such as `logrotate` |

A further option, `exec_after_rotate`, runs a command after the rotation (such as `gzip -9 ${filename}.2`).

After a file has been moved aside from outside Asterisk (with `logrotate` or `mv`), have Asterisk reopen the files with `logger reload`. Otherwise Asterisk keeps writing to the file that was moved aside.

## Adding a destination while Asterisk runs

Without rewriting `logger.conf`, you can add a temporary destination and remove it when it is no longer needed.

```console
$ asterisk -rx 'logger add channel /var/log/asterisk/extra.log notice,warning'
$ bash -c "asterisk -rx 'logger show channels' | grep extra"
/var/log/asterisk/extra.log         File     default    Enabled    - NOTICE WARNING
$ asterisk -rx 'logger remove channel /var/log/asterisk/extra.log'
Removed dynamic logger channel '/var/log/asterisk/extra.log'
```

## Things to watch out for

- **Do not leave `debug` and `trace` on all the time on a production PBX.** The output is heavy and fills the disk in a short time. Enable them with `core set debug N` only while you investigate, and put them back when you finish.
- Passwords and the content of calls do not normally appear in the logs. With SIP messages in `debug` output, though, authentication information can be included. Check the output before handing it to anyone else.
- Log writing goes through one queue. When the output outpaces the processing, messages beyond `logger_queue_limit` (default 1000) are discarded.

Not run: output to syslog, such as `syslog.local0`. The environment of this book has no syslog.
