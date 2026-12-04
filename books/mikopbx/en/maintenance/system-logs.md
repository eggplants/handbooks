# System logs: find the cause of a problem

"The call a moment ago got cut off." Even when you hear this, the call history holds only the result. Why the call was cut off is written in the logs. MikoPBX writes the Asterisk logs, the web server logs, and the system logs under `/storage`, and makes them readable from the web interface.

## Read them in the web interface

Open "System logs" in the menu and you see three tabs.

![The "View logs" tab of "System logs". You pick a file and narrow it down by time range and phrase to read it](../images/screen-syslog.png)

| Tab | What you can do |
|---|---|
| View logs | Choose a log file and read it. You can narrow it down by level, phrase, and time range |
| System information | Shows a list of the state of the system, such as the version, disk, and network |
| Network packet capture | Records traffic and downloads it. The button for downloading all logs together is also here |

The main logs you can choose with "File" on the "View logs" tab are as follows.

| File | Contents | When to look |
|---|---|---|
| `asterisk/messages` | Asterisk warnings and errors | A phone cannot register, or the provider cannot be reached |
| `asterisk/verbose` | A record of each step of the dialplan | A call does not go where you expected |
| `asterisk/security_log` | Authentication successes and failures | Whether someone is trying passwords |
| `system/messages` | MikoPBX's own operation | Settings you saved are not taking effect |
| `nginx/access.log`, `nginx/error.log` | Access to the web interface and the API | The web interface does not open |
| `fail2ban/fail2ban.log` | A record of blocks | Why an address was blocked |

## Follow a call

When a call does not go as you expected, follow it in `asterisk/verbose`. Lines that belong to one call carry the same mark, such as `[C-00000004]`. This mark is renumbered from 1 every time Asterisk starts, so combine it with the date and time to narrow down. For the call used in the outgoing route example, you can extract it like this.

```console
$ docker exec mikopbx sh -c "grep -F '[C-00000004]' /storage/usbdisk1/mikopbx/log/asterisk/verbose | grep -c '2026-12-03 22:30'"
112
$ docker exec mikopbx sh -c "grep -F '[C-00000004]' /storage/usbdisk1/mikopbx/log/asterisk/verbose | grep '2026-12-03 22:30' | grep 'Dial(' | cut -c1-150"
[2026-12-03 22:30:36] VERBOSE[237018][C-00000004] pbx.c: Executing [9501@SIP-TRUNK-FDB13588-22-outgoing:17] Dial("PJSIP/204-00000007", "PJSIP/501@SIP-
```

That one call has 112 lines of records. Picking out the `Dial(` line among them tells you which number was dialed and where. You can find the mark and the start time of a call with `verbose_call_id` and `start`, which the call history API returns.

## Read the files directly

The log files are under `/storage/usbdisk1/mikopbx/log/`. When you cannot open the web interface, read them directly inside the container.

```console
$ docker exec mikopbx ls /storage/usbdisk1/mikopbx/log
asterisk
debug-cdr-queries.log
debug-mikopbx-queries.log
fail2ban
nats
nginx
php
system
```

`docker logs mikopbx` shows only the progress of startup. Records made after it is running are written to the files here.

## Record the traffic

On the "Network packet capture" tab, press "Start", perform the operation that triggers the problem, and press "Stop and download", and you get a record of the traffic in between. If you open it in Wireshark, you can check the SIP exchanges one by one. Use it to investigate problems such as no audio, or audio that reaches only one side. How to watch traffic on the spot from the command line is explained in [Follow SIP exchanges with `sngrep`](../recipes/sngrep.md).

"Download all system logs" on the same tab downloads the logs bundled into one file. Attach it when you report a problem to the developers or the community. The bundled logs contain extension numbers and the phone numbers of other parties, so choose whom you give them to.
