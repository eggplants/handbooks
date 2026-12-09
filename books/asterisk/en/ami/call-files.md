# Call files: originate a call by placing a file

Every morning at 9, you want to play "This is the morning check" on the phone of the person on duty. You want a script to make Asterisk place a call just by writing one file. A call file is a single text file that holds the instructions for a call, and you place it in `/var/spool/asterisk/outgoing`. The `pbx_spool` module watches that directory and places the call.

## How to write one

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

A call file is a file of `field: value` lines, and `Channel` is required.

```text
Channel: PJSIP/alice
CallerID: "Reminder" <5550100>
WaitTime: 15
MaxRetries: 1
RetryTime: 60
Context: internal
Extension: 600
Priority: 1
Archive: yes
```

| Field | Meaning |
|---|---|
| `Channel` | The destination to call. It is written like a destination of `Dial()`, and only one can be written |
| `CallerID` | The caller ID |
| `WaitTime` | The number of seconds to wait for an answer |
| `MaxRetries` | The number of retries when there is no answer |
| `RetryTime` | The wait before a retry, in seconds |
| `Context`, `Extension`, `Priority` | The dialplan to execute once the other party answers |
| `Application`, `Data` | Run an application directly instead of the dialplan |
| `Archive` | If `yes`, the finished file is kept in `outgoing_done` |

## Placing the file

**Do not put a half-written call file in `outgoing`.** Asterisk reads a file as soon as it appears in the directory, so it would read a file that is still being written and place a call from broken instructions. Finish writing the file somewhere else, and move it with `mv` within the same file system (`mv` makes the file appear all at once).

Before you place the file, make the user that runs Asterisk (`asterisk` here) its owner. Asterisk appends the record of each attempt and the result to this file.

```console
$ chown asterisk:asterisk /tmp/reminder.call
$ mv /tmp/reminder.call /var/spool/asterisk/outgoing/
```

```console
$ ls /var/spool/asterisk/outgoing /var/spool/asterisk/outgoing_done
/var/spool/asterisk/outgoing:

/var/spool/asterisk/outgoing_done:
reminder.call
$ bash -c "grep -E 'Executing|answered' /var/log/asterisk/full | sed 's/.*Executing //; s/.*dial.c: //; s/ in new stack//'"
PJSIP/alice-00000000 answered
[600@internal:1] Answer("PJSIP/alice-00000000", "")
[600@internal:2] Playback("PJSIP/alice-00000000", "hello-world")
[600@internal:3] Hangup("PJSIP/alice-00000000", "")
$ grep Status /var/spool/asterisk/outgoing_done/reminder.call
Status: Completed
```

The phone of alice answered automatically, and `hello-world` of `600@internal` was played. The finished file moved to `outgoing_done`, and `Status: Completed` was appended to it.

## When there is no answer

If the call file calls bob, who is not registered, the call fails. Asterisk retries every 5 seconds (`RetryTime`), as many times as `MaxRetries`, and then gives up.

```text
Channel: PJSIP/bob
WaitTime: 3
MaxRetries: 1
RetryTime: 5
Context: internal
Extension: 600
Priority: 1
Archive: yes
```

```console
$ chown asterisk:asterisk /tmp/fail.call
$ mv /tmp/fail.call /var/spool/asterisk/outgoing/
```

```console
$ grep -E 'StartRetry|Status' /var/spool/asterisk/outgoing_done/fail.call
StartRetry: 888 1 (1796833817)
StartRetry: 888 2 (1796833822)
Status: Expired
```

After the first attempt (`StartRetry: ... 1`) and the retry (`... 2`), it ended with `Status: Expired`.

**With a call file that Asterisk cannot write to, the retries never stop.** Asterisk counts the attempts from the lines it appends to the file. If you place a file created by root without `chown`, the `asterisk` user cannot append to it, so the count does not advance. In a test in this environment, the log showed the warning `Unable to set utime on ...: Operation not permitted`, and the first attempt was repeated every 5 seconds (`RetryTime`). When the other party answers, the `Status` line is not appended either.

## Directory permissions

Anyone who can write to the `outgoing` directory can ask the PBX to place calls. If the directory does not exist, `pbx_spool` creates it with the permissions `0777` minus the `umask` of the process (`ast_mkdir()` in `pbx/pbx_spool.c`). Start Asterisk again with `umask 022` and check the permissions of the newly created directory.

```console
$ bash -c 'umask 022; asterisk; sleep 4; stat -c "%A %U" /var/spool/asterisk/outgoing'
drwxr-xr-x asterisk
```

The permissions allow only the `asterisk` user to write. If the program that requests calls runs as another user, give it access by sharing a group and using `chmod 770` or the like. If Asterisk starts in an environment where `umask` is `000`, this directory becomes `drwxrwxrwx`, writable by anyone. Check `umask` before you start Asterisk.
