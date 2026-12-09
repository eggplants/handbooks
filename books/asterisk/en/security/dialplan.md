# Dialplan pitfalls

Even when SIP authentication and ACLs narrow the way in, how far a call that got in can go inside the dialplan is a separate question. In [Narrowing the ways in for an attack](hardening.md), creating an `[anonymous]` endpoint let unauthenticated calls go out to an outside line. This section looks at three problems on the dialplan side.

## Narrowing what a call can reach with contexts

The `context` of an endpoint is the range of the dialplan that its calls can enter. Make sure that only the internal phones can enter a context that can call outside lines. Put an endpoint that has to let anyone in (such as `anonymous`) in a context that has no outside calling.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => _0XXXXXXX,1,Dial(PJSIP/${EXTEN:1}@itsp,8)
 same => n,Hangup()

[from-anonymous]
exten => 100,1,Dial(PJSIP/alice,30)
exten => _X.,1,Hangup()
```

`[from-anonymous]` connects only to `100`, alice's extension. It hangs up on any other number. Point `[anonymous]` at this context and send the same request.

```ini

[anonymous]
type=endpoint
context=from-anonymous
disallow=all
allow=ulaw
```

```console
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //'"
[05550123@from-anonymous:1] Hangup("PJSIP/anonymous-00000000", "") in new stack
$ bash -c "grep -c 'Executing' /var/log/asterisk/full"
0
```

The request from `mallory` hit `_X.` in `[from-anonymous]` and was hung up, and nothing reached `itsp`. Even with the same `anonymous`, narrowing `context` keeps calls from going out to an outside line.

## Do not pass entered values to a shell

Some values are decided by the caller: the display name of the caller (`CALLERID(name)`) and the digits entered with the keys. If you pass such a value straight to an application that starts a shell, such as `System()`, the caller can execute commands on the PBX.

Write a dialplan that records the name of the caller in a file.

```ini
; /etc/asterisk/extensions.conf
[from-anonymous]
exten => 200,1,Answer()
 same => n,System(echo ${CALLERID(name)} >> /tmp/callers.log)
 same => n,Hangup()
exten => 201,1,Answer()
 same => n,Set(SAFE=${FILTER(0-9a-zA-Z ,${CALLERID(name)})})
 same => n,System(echo ${SAFE} >> /tmp/callers2.log)
 same => n,Hangup()
```

From `mallory`, call `200` with the display name set to `x; touch /tmp/pwned`. A SIP display name can contain `;`.

```console
$ python3 /usr/local/bin/sip-probe.py INVITE mallory 200 'x; touch /tmp/pwned'
SIP/2.0 100 Trying
SIP/2.0 200 OK
```

```console
$ ls -l /tmp/pwned
-rw-r--r-- 1 asterisk asterisk 0 Dec  7 13:49 /tmp/pwned
```

`/tmp/pwned` was created. The `;` after `echo x` separated the shell commands, and the `touch /tmp/pwned` that follows was executed with the privileges of the `asterisk` user. By the same mechanism, any command can be executed.

`201` uses `FILTER()` to narrow the allowed characters to letters, digits, and spaces before passing the value on. Try it with the same display name.

```console
$ python3 /usr/local/bin/sip-probe.py INVITE mallory 201 'x; touch /tmp/pwned2'
SIP/2.0 100 Trying
SIP/2.0 200 OK
```

```console
$ ls /tmp/pwned2
ls: cannot access '/tmp/pwned2': No such file or directory
$ cat /tmp/callers2.log
x touch tmppwned2
```

`/tmp/pwned2` was not created, and the string with `;` and `/` removed was recorded.

- **Do not pass values that come from outside to `System()`, `SHELL()`, `TrySystem()`, and the like.** If you really must, narrow the allowed characters with `FILTER()` before passing them.
- When you pass a value to the SQL of a database, wrap it in `SQL_ESC()` ([`func_odbc`: turn SQL into dialplan functions](../database/func-odbc.md)).
- When you put a value in a URL, pass it through `URIENCODE()` ([Calling an external service with `CURL()`](../ivr/curl.md)).
- The same goes for values passed to AGI and ARI scripts. The receiving side validates them before passing them to a shell or to SQL.

## Do not pass entered digits straight to `Dial()`

An IVR that has the caller enter an extension number and dials it directly is a common design. If the digits are passed to `internal`, as in `Local/${EXT}@internal`, the entered digits also match outside calling (the leading `0`).

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => _0XXXXXXX,1,Dial(PJSIP/${EXTEN:1}@itsp,8)
 same => n,Hangup()

exten => 980,1,Answer()
 same => n,Read(EXT,,8,,1,5)
 same => n,Dial(Local/${EXT}@internal,20)
 same => n,Hangup()
exten => 981,1,Answer()
 same => n,Read(EXT,,8,,1,5)
 same => n,Dial(Local/${EXT}@staff,20)
 same => n,Hangup()

[staff]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
```

`980` passes the entered digits to `internal`. `981` passes them to `[staff]`, which has only the extension numbers. From alice's phone, call `980` and enter `05550123`.

```console
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | tail -n 2 | cut -c1-110"
[980@internal:3] Dial("PJSIP/alice-00000003", "Local/05550123@internal,20") in new stack
[05550123@internal:1] Dial("Local/05550123@internal-00000000;2", "PJSIP/5550123@itsp,8") in new stack
$ bash -c "grep -c 'Executing' /var/log/asterisk/full"
4
```

The `05550123` that was entered matched the outside calling at `[05550123@internal]`, and a call went out to `itsp`. Next, try the same input with `981`.

```console
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | tail -n 2 | cut -c1-110"
[981@internal:3] Dial("PJSIP/alice-00000005", "Local/05550123@staff,20") in new stack
[981@internal:4] Hangup("PJSIP/alice-00000005", "") in new stack
$ bash -c "grep -c 'Executing' /var/log/asterisk/full"
0
```

`[staff]` has no line that matches `05550123`, so `Dial()` failed, and nothing reached `itsp`. **Dial entered values into a context that holds only the range they are allowed to reach.** Do not pass them to a context with broad patterns (`_X.`, or `internal`, which includes outside calling).

- Decide the range of outside calling that each phone can use, and at which times of day. For example, put the lines for international calls (a leading `010` and the like) only in the contexts of particular extensions.
- Look at the records of outgoing calls (CDR) every day and check for destinations that differ from the usual ones ([CDR and CEL: call records](../logging/cdr-cel.md)).
