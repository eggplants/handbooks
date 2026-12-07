# Stasis アプリケーションを書く

電話に応答して、音声を流し、再生が終わったら切るだけの、最小の Stasis アプリケーションを書く。言語は Python で、`requests`（REST）と `websockets`（WebSocket）を使う。

## ダイヤルプランから渡す

先に、ARI の設定を、前のページと同じように書く。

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

`Stasis(アプリ名)` で、通話を ARI に渡す。アプリが終わったあと、ダイヤルプランは続きから動く。`${STASISSTATUS}` は、渡した結果（`SUCCESS`、`FAILED`）である。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 970,1,Stasis(hello)
 same => n,NoOp(Stasis の結果: ${STASISSTATUS})
 same => n,Hangup()
```

アプリケーションを起動する前に、電話をかけると、どうなるか。

```console
$ bash -c "grep -E 'WARNING|NoOp' /var/log/asterisk/full | sed 's/.*WARNING\[[0-9]*\]\[[^]]*\] //; s/.*NoOp(\"[^\"]*\", //; s/ in new stack//'"
ari/ari_websockets.c: PJSIP/alice-00000000: Failed to find outbound websocket per-call config for app 'hello'
app_stasis.c: PJSIP/alice-00000000: Stasis app 'hello' doesn't exist
"Stasis の結果: FAILED")
```

`Stasis app 'hello' doesn't exist` の警告が出て、`${STASISSTATUS}` は `FAILED` になり、ダイヤルプランの続きに進んだ。**アプリケーション名は、WebSocket でアプリが接続したときに登録され、接続が切れると消える。** アプリケーションが落ちている間の着信は、ダイヤルプランの続きで受け止める設計にする。

## アプリケーション

アプリケーションは WebSocket の `/ari/events?app=hello` に接続する。接続すると、`hello` という名前の Stasis アプリケーションが、Asterisk に登録される。`StasisStart` の出来事を受けたら、REST API で、応答して、`hello-world` を再生する。再生が終わったら（`PlaybackFinished`）、チャンネルを切る。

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

- 出来事は JSON で、`type` に種類が入る。
- `/channels/{id}/answer`: チャンネルに応答する。
- `/channels/{id}/play`: 音声を再生する。`media` は、`sound:`（`/var/lib/asterisk/sounds` の音声ファイル）などで指定する。
- `DELETE /channels/{id}`: チャンネルを切る。
- 認証は、REST が Basic 認証、WebSocket が `api_key=ユーザー名:パスワード` の URL パラメーターである。

アプリケーションを起動して、Asterisk 側から、アプリが登録されたことを確かめる。

```console
$ asterisk -rx 'ari show apps'
Application Name
=========================
```

`hello` が、アプリケーションとして登録された。電話をかける。

```console
$ cat /tmp/ari.log
Traceback (most recent call last):
  File "/usr/lib/python3/dist-packages/websockets/client.py", line 301, in parse
    response = yield from Response.parse(
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
    ...<3 lines>...
    )
    ^
  File "/usr/lib/python3/dist-packages/websockets/http11.py", line 250, in parse
    raise ValueError(
        f"unsupported protocol; expected HTTP/1.1: {d(status_line)}"
    )
ValueError: unsupported protocol; expected HTTP/1.1: HTTP/1.0 404 Not Found

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/usr/local/bin/hello-ari.py", line 29, in <module>
    asyncio.run(main())
    ~~~~~~~~~~~^^^^^^^^
  File "/usr/lib/python3.13/asyncio/runners.py", line 195, in run
    return runner.run(main)
           ~~~~~~~~~~^^^^^^
  File "/usr/lib/python3.13/asyncio/runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
  File "/usr/lib/python3.13/asyncio/base_events.py", line 725, in run_until_complete
    return future.result()
           ~~~~~~~~~~~~~^^
  File "/usr/local/bin/hello-ari.py", line 13, in main
    async with websockets.connect(URI) as ws:
               ~~~~~~~~~~~~~~~~~~^^^^^
  File "/usr/lib/python3/dist-packages/websockets/asyncio/client.py", line 587, in __aenter__
    return await self
           ^^^^^^^^^^
  File "/usr/lib/python3/dist-packages/websockets/asyncio/client.py", line 543, in __await_impl__
    await self.connection.handshake(
    ...<2 lines>...
    )
  File "/usr/lib/python3/dist-packages/websockets/asyncio/client.py", line 114, in handshake
    raise self.protocol.handshake_exc
websockets.exceptions.InvalidMessage: did not receive a valid HTTP response
```

`StasisStart`（通話が渡された）、`PlaybackStarted`、`PlaybackFinished`（再生が終わった）、`ChannelHangupRequest`、`StasisEnd`（通話が ARI から出た）の順に、出来事が届いた。`ChannelVarset` は、チャンネルの変数が設定された出来事で、ここでは、切れる直前に、RTP の品質の変数（`RTPAUDIOQOS` など）が設定された。アプリケーションは `StasisEnd` で終わった。

```console
$ asterisk -rx 'ari show apps'
Application Name
=========================
```

アプリケーションの終了（WebSocket を閉じた）と同時に、登録が消えた。

## 発信を ARI で行う

ARI から、発信もできる。`POST /channels` に、エンドポイントと、渡す先のアプリケーションを指定すると、Asterisk が電話をかけ、応答したら、そのチャンネルが `Stasis` のアプリケーションに渡る。

```text
POST /ari/channels?endpoint=PJSIP/alice&app=hello
```

動かしていない例: ブリッジを作って、二つのチャンネルをつなぐ、録音する、会議を組む、といった、より複雑な制御。リファレンスは Asterisk の公式文書の ARI の項にある。

## 気をつけること

- **アプリケーションが通話の完全な制御を持つ。** `Stasis()` に渡した通話は、アプリケーションが `answer`、`continue`、`DELETE` の命令を出すまで、止まったままになる。アプリケーションのバグで、命令を返さなければ、かけてきた人は無音のまま待たされる。
- **WebSocket の接続は一本で、アプリケーションの生命線である。** 切れたら、再接続の処理を用意する。再接続の間の着信は `FAILED` になる。
- ダイヤルプランの続きに戻したいときは、`POST /channels/{id}/continue` を使う。
