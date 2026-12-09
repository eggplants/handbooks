# Enabling ARI and trying it

ARI runs on the HTTP server built into Asterisk. Enable the HTTP server and create an ARI user.

## Enabling the HTTP server and ARI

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

The sample default of `bindaddr` in `http.conf` is `127.0.0.1`, which allows connections only from the same machine. Before using it from outside, set up TLS (`tlsenable`) and a restriction that allows only the addresses needed.

`pretty=yes` in `[general]` of `ari.conf` formats the JSON of responses so that it is easy to read (for the examples in this book. Leave it `no` in production). `[alice-app]` is an ARI user, and it needs `type=user`. `read_only=no` allows the operations that send commands (change state). With `yes`, only reading is allowed. `password_format` is `plain` (the default) or `crypt`, and with `crypt` you write the encrypted string in `password`.

```console
$ asterisk -rx 'ari mkpasswd ari-secret-1'
; Copy the following two lines into ari.conf
password_format = crypt
password = $6$UyaAD2nZPdDfqbdY$cyl3DNdah1NZKQBNpHP6KVv66laWYb/Hsqj34xCkJCdUVoP9akdcj5EwcfXWFT.k1P/zgn6J/BJkv4DrjidK6/
```

If you copy the output of `ari mkpasswd` into `ari.conf`, you do not have to keep the password in plain text.

```console
$ asterisk -rx 'http show status'
HTTP Server Status:
Prefix:
Server: Asterisk/24.0.0
Server Enabled and Bound to 127.0.0.1:8088

Enabled URI's:
/phoneprov/... => Asterisk HTTP Phone Provisioning Tool
/metrics/... => Prometheus Metrics URI
/media/... => Media over Websocket
/ari/... => Asterisk RESTful API
/ws => Asterisk HTTP WebSocket

Enabled Redirects:
  None.

Path Restrictions:
  None.
$ asterisk -rx 'ari show status'
ARI Status:
Enabled: Yes
Output format: pretty
Auth realm: Asterisk REST Interface
Allowed Origins:
$ asterisk -rx 'ari show users'
r/o?  ACL?  Username
----  ----  --------
No    No    alice-app
```

`/ari/...` is among the enabled URIs, and `alice-app` appears in `ari show users`.

## Calling the REST API

ARI authenticates with HTTP Basic authentication. Pass the user name and the password with `-u` of `curl`.

```console
$ bash -c "curl -s -u alice-app:ari-secret-1 http://127.0.0.1:8088/ari/asterisk/info | jq '{version: .system.version, build: .build.options}'"
{
  "version": "24.0.0",
  "build": "OPTIONAL_API"
}
$ curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8088/ari/asterisk/info
401
```

With authentication, information about Asterisk comes back as JSON (here `jq` takes out only part of it). Without it, the result is 401.

Register alice's phone and get the list of endpoints.

```console
$ curl -s -u alice-app:ari-secret-1 http://127.0.0.1:8088/ari/endpoints
[
  {
    "technology": "PJSIP",
    "resource": "alice",
    "state": "online",
    "channel_ids": []
  },
  {
    "technology": "PJSIP",
    "resource": "bob",
    "state": "offline",
    "channel_ids": []
  },
  {
    "technology": "PJSIP",
    "resource": "carol",
    "state": "offline",
    "channel_ids": []
  }
]
```

The `state` of alice is `online`, and bob and carol, who are not registered, are `offline`. `channel_ids` is the list of the channels that use the endpoint.

## The list of APIs

Asterisk itself returns the definition of the API in the Swagger format (JSON).

```console
$ bash -c "curl -s -u alice-app:ari-secret-1 http://127.0.0.1:8088/ari/api-docs/resources.json | grep '\"path\"'"
      "path": "/api-docs/asterisk.{format}",
      "path": "/api-docs/endpoints.{format}",
      "path": "/api-docs/channels.{format}",
      "path": "/api-docs/bridges.{format}",
      "path": "/api-docs/recordings.{format}",
      "path": "/api-docs/sounds.{format}",
      "path": "/api-docs/playbacks.{format}",
      "path": "/api-docs/deviceStates.{format}",
      "path": "/api-docs/mailboxes.{format}",
      "path": "/api-docs/events.{format}",
      "path": "/api-docs/applications.{format}",
```

The APIs are grouped by the thing they operate on: `channels`, `bridges`, `playbacks`, `recordings`, `endpoints`, and so on. The definition of each is also available at a URL like `/ari/api-docs/channels.json`.

## Things to watch out for

**If you give an ARI user `read_only=no`, anyone who knows its password can control the calls of the PBX freely.** They can have calls placed, eavesdrop on calls (`POST /channels/{id}/snoop`), hang up calls, and so on. Make the password hard to guess, and have the HTTP server listen on `127.0.0.1`, or expose it with TLS and a restriction on where connections come from. For applications that only need to read, use a user with `read_only=yes`.
