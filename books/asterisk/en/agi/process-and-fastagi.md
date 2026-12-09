# Process AGI and FastAGI

Start with process AGI.

## Process AGI

Scripts go in `/var/lib/asterisk/agi-bin`. When a call starts, Asterisk first sends information about the call (something like environment variables) to standard input as `field: value` lines and ends it with an empty line. After that, it reads the commands that the script writes to standard output and returns the results (`200 result=...`).

```python
#!/usr/bin/env python3
import sys

env = {}
while True:
    line = sys.stdin.readline().strip()
    if not line:
        break
    key, _, value = line.partition(": ")
    env[key] = value

def command(text):
    sys.stdout.write(text + "\n")
    sys.stdout.flush()
    return sys.stdin.readline().strip()

command("ANSWER")
command("VERBOSE \"agi: caller=%s exten=%s\" 1" % (env["agi_callerid"], env["agi_extension"]))
command("STREAM FILE hello-world \"\"")
command("SET VARIABLE AGI_RESULT done")
command("HANGUP")
```

The `asterisk` user must be able to execute the script.

```console
$ chmod 755 /var/lib/asterisk/agi-bin/hello.agi
$ chown asterisk:asterisk /var/lib/asterisk/agi-bin/hello.agi
```

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 960,1,AGI(hello.agi)
 same => n,NoOp(AGI_RESULT=${AGI_RESULT} AGISTATUS=${AGISTATUS})
 same => n,Hangup()
```

Call it with `AGI(script)`. A value that the script set with `SET VARIABLE` can be read in the dialplan as `${AGI_RESULT}`. `${AGISTATUS}` is how the script ended (`SUCCESS`, `FAILURE`, or `HANGUP`).

Running `agi set debug on` in the CLI makes the exchange between Asterisk and the script appear in the log.

```console
$ bash -c "grep -E 'AGI (Tx|Rx)' /var/log/asterisk/full | sed 's/.*AGI //' | grep -v agi_threadid | sed -n '1,3p;17,29p' | cut -c1-110"
Tx >> agi_request: hello.agi
Tx >> agi_channel: PJSIP/alice-00000000
Tx >> agi_language: en
Tx >> agi_priority: 1
Tx >> agi_enhanced: 0.0
Tx >> agi_accountcode:
Tx >>
Rx << ANSWER
Tx >> 200 result=0
Rx << VERBOSE "agi: caller=alice exten=960" 1
Tx >> 200 result=1
Rx << STREAM FILE hello-world ""
Tx >> 200 result=0 endpos=11234
Rx << SET VARIABLE AGI_RESULT done
Tx >> 200 result=1
Rx << HANGUP
```

`Tx >>` is what Asterisk sends to the script, and `Rx <<` is what the script sends to Asterisk. First comes the information about the call, with names that start with `agi_` (`agi_channel`, `agi_callerid`, `agi_extension`, and so on). After the empty line, each time the script sends a command (`ANSWER`, `VERBOSE`, `STREAM FILE`, `SET VARIABLE`, `HANGUP`), `200 result=...` comes back.

**A script must not write anything but commands to standard output.** Write diagnostic output to standard error (`sys.stderr`). If stray lines go to standard output, Asterisk reads them as commands, and the call gets confused.

## FastAGI: listen on TCP

Starting a script for every call puts a heavy load on the machine when there are many calls. FastAGI makes the script a TCP server that is started in advance. The content of the exchange is the same as in process AGI.

```python
# /usr/local/bin/fastagi.py
import socketserver

class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        env = {}
        for raw in self.rfile:
            line = raw.decode().strip()
            if not line:
                break
            key, _, value = line.partition(": ")
            env[key] = value

        def command(text):
            self.wfile.write((text + "\n").encode())
            return self.rfile.readline().decode().strip()

        command("ANSWER")
        command("VERBOSE \"fastagi: request=%s caller=%s\" 1"
                % (env["agi_network_script"], env["agi_callerid"]))
        command("STREAM FILE hello-world \"\"")
        command("SET VARIABLE AGI_RESULT fast-done")
        command("HANGUP")

class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True

Server(("127.0.0.1", 4573), Handler).serve_forever()
```

Asterisk connects to the server with `AGI(agi://host:port/name)`. By convention the port is 4573.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 961,1,AGI(agi://127.0.0.1:4573/hello)
 same => n,NoOp(AGI_RESULT=${AGI_RESULT} AGISTATUS=${AGISTATUS})
 same => n,Hangup()
```

```console
$ ss -ltn 'sport = :4573'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
LISTEN 0      5          127.0.0.1:4573      0.0.0.0:*
$ bash -c "grep -E 'res_agi|NoOp' /var/log/asterisk/full | sed 's/.*Executing //; s/.*res_agi.c: //' | cut -c1-120"
agi://127.0.0.1:4573/hello: fastagi: request=hello caller=alice
<PJSIP/alice-00000001> Playing 'hello-world.ulaw' (escape_digits=) (sample_offset 0) (language 'en')
<PJSIP/alice-00000001>AGI Script agi://127.0.0.1:4573/hello completed, returning 4
```

The `/hello` part reaches the server as `agi_network_script`. The server can switch its processing by this name (one server can hold several kinds of processing, such as `/balance` and `/lookup`).

## Things to watch out for

- If the processing inside AGI is slow, the call stops and waits. Put timeouts on database queries.
- The caller can decide the values that reach the script. Do not pass `agi_callerid`, `agi_calleridname`, or the digits entered with `GET DATA` straight to shell commands or SQL ([Dialplan pitfalls](../security/dialplan.md)).
- **FastAGI has no authentication.** Listen on `127.0.0.1`, or allow connections only from the PBX. If you open it to the network, anyone can connect to the server and invoke the processing of calls.
- `agi show commands` in the CLI lists the AGI commands (`STREAM FILE`, `GET DATA`, `SAY NUMBER`, and so on).

If you want to control the whole of a call without using the dialplan, ARI is the better fit ([ARI](../ari/README.md)).
