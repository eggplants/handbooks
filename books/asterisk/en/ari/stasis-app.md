# Writing a Stasis application

Write a minimal Stasis application that only answers a call, plays a sound, and hangs up when the playback ends. The language is Python, with `requests` (REST) and `websockets` (WebSocket).

## Handing over a call from the dialplan

First, write the ARI configuration in the same way as on the previous page.

```ini
; /etc/asterisk/http.conf
[general]
enabled=yes
bindaddr=127.0.0.1
bindport=8088
```

```ini
; /etc/asterisk/ari.conf
[general]
enabled=yes
pretty=yes

[alice-app]
type=user
read_only=no
password=ari-secret-1
password_format=plain
```

`Stasis(app-name)` hands the call to ARI. After the application finishes, the dialplan carries on from where it stopped. `${STASISSTATUS}` is the result of the handover (`SUCCESS` or `FAILED`).

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 970,1,Stasis(hello)
 same => n,NoOp(Stasis result: ${STASISSTATUS})
 same => n,Hangup()
```

What happens if a call comes in before the application is started?

```console
$ bash -c "grep -E 'WARNING|NoOp' /var/log/asterisk/full | sed 's/.*WARNING\[[0-9]*\]\[[^]]*\] //; s/.*NoOp(\"[^\"]*\", //; s/ in new stack//'"
ari/ari_websockets.c: PJSIP/alice-00000000: Failed to find outbound websocket per-call config for app 'hello'
app_stasis.c: PJSIP/alice-00000000: Stasis app 'hello' doesn't exist
"Stasis result: FAILED")
```

The warning `Stasis app 'hello' doesn't exist` appeared, `${STASISSTATUS}` became `FAILED`, and the dialplan went on to the following lines. **An application name is registered when the application connects over the WebSocket, and it disappears when the connection closes.** Design the dialplan so that the lines that follow catch the calls that arrive while the application is down.

## The application

The application connects to the WebSocket at `/ari/events?app=hello`. On connecting, a Stasis application named `hello` is registered with Asterisk. When it receives a `StasisStart` event, it answers through the REST API and plays `hello-world`. When the playback ends (`PlaybackFinished`), it hangs up the channel.

```python
# /usr/local/bin/hello-ari.py
import asyncio
import json

import requests
import websockets

BASE = "http://127.0.0.1:8088/ari"
AUTH = ("alice-app", "ari-secret-1")
URI = "ws://127.0.0.1:8088/ari/events?app=hello&api_key=alice-app:ari-secret-1"

async def main():
    async with websockets.connect(URI) as ws:
        print("connected", flush=True)
        async for message in ws:
            event = json.loads(message)
            print(event["type"], flush=True)
            if event["type"] == "StasisStart":
                channel = event["channel"]["id"]
                requests.post(f"{BASE}/channels/{channel}/answer", auth=AUTH)
                requests.post(f"{BASE}/channels/{channel}/play",
                              params={"media": "sound:hello-world"}, auth=AUTH)
            elif event["type"] == "PlaybackFinished":
                channel = event["playback"]["target_uri"].split(":", 1)[1]
                requests.delete(f"{BASE}/channels/{channel}", auth=AUTH)
            elif event["type"] == "StasisEnd":
                break

asyncio.run(main())
```

- Events are JSON, with the kind of event in `type`.
- `/channels/{id}/answer`: answers the channel.
- `/channels/{id}/play`: plays a sound. `media` is specified with `sound:` (a sound file in `/var/lib/asterisk/sounds`) and the like.
- `DELETE /channels/{id}`: hangs up the channel.
- Authentication is Basic authentication for REST and the URL parameter `api_key=username:password` for the WebSocket.

Start the application and check from the Asterisk side that it has been registered.

```console
$ asterisk -rx 'ari show apps'
Application Name
=========================
hello
```

`hello` was registered as an application. Place a call.

```console
$ cat /tmp/ari.log
connected
StasisStart
ChannelStateChange
PlaybackStarted
PlaybackFinished
ChannelVarset
ChannelVarset
ChannelVarset
ChannelVarset
ChannelVarset
ChannelHangupRequest
StasisEnd
```

The events arrived in this order: `StasisStart` (the call was handed over), `PlaybackStarted`, `PlaybackFinished` (the playback ended), `ChannelHangupRequest`, and `StasisEnd` (the call left ARI). `ChannelStateChange` is the event of the channel state changing to `Up` when the call was answered. `ChannelVarset` is the event of a channel variable being set, and here the variables for RTP quality (`RTPAUDIOQOS` and others) were set just before the hangup. The application ended at `StasisEnd`.

```console
$ asterisk -rx 'ari show apps'
Application Name
=========================
```

The registration disappeared as soon as the application ended (closed the WebSocket).

## Originating calls with ARI

ARI can also originate calls. When you give `POST /channels` an endpoint and the application to hand the call to, Asterisk places the call, and once it is answered, the channel is handed to the `Stasis` application.

```text
POST /ari/channels?endpoint=PJSIP/alice&app=hello
```

Examples not run: more complex control, such as creating a bridge and connecting two channels, recording, and putting a conference together. The reference is in the ARI section of the official Asterisk documentation.

## Things to watch out for

- **The application has complete control of the call.** A call handed to `Stasis()` stays stopped until the application issues `answer`, `continue`, or `DELETE`. If a bug keeps the application from issuing a command, the caller waits in silence.
- **There is one WebSocket connection, and it is the lifeline of the application.** Prepare reconnection handling for when it drops. Calls that arrive during the reconnection get `FAILED`.
- To return the call to the rest of the dialplan, use `POST /channels/{id}/continue`.
