# Notifications: tell the outside world about results

When a finding is registered, an HTTP request goes out to a destination that you decided on in advance, within a few seconds. A receiver, a Python program that uses only the standard library, was started and specified as ARTEX's notification destination, and the following two requests remained in the receiver's log. The first is the test send, and the second is the notification of a finding that a worker registered.

```console
$ docker logs hook
POST /notify content-type=application/json; charset=utf-8 ua=Go-http-client/1.1 x-lab-token=lab-secret-123
{"title":"[🔵 Low] 테스트 메시지 · 채널 설정 정상","batch":false,"count":1,"items":[{"finding_id":0,"name":"테스트 메시지 · 채널 설정 정상","vulnclass":"연결 테스트","severity":"low","summary":"ARTEX 알림 채널 테스트 메시지입니다. 이 메시지를 받으셨다면 채널 설정이 정상입니다.","assets":["artex.example.com"],"detail_url":"https://artex.example.com"}]}
POST /notify content-type=application/json; charset=utf-8 ua=Go-http-client/1.1 x-lab-token=lab-secret-123
{"title":"[🔵 Low] Server header discloses the implementation and its version","batch":false,"count":1,"items":[{"finding_id":35,"name":"Server header discloses the implementation and its version","vulnclass":"Information disclosure","severity":"low","summary":"The response to GET / carries 'Server: BaseHTTP/0.6 Python/3.12.16'. The header names the HTTP server library and the Python version.","assets":[],"detail_url":"https://artex.example.com/function/findings/detail?id=35"}]}
```

The test message is fixed in Korean. The sentences of a finding are what the model wrote.

## Until a notification arrives

When a worker registers a finding with `report_finding`, ARTEX creates one delivery record for each enabled channel whose filter conditions match. A delivery loop runs every three seconds, picks up the records whose turn to be sent has come, and sends them. The delay from the saving of the finding to the arrival of the message at the destination is mainly due to these three seconds. A real-time channel sends the moment it picks a record up. A digest channel waits until its interval has passed (described later).

Open "Notifications" in the sidebar, and five numbers line up at the top.

![The Notifications page. At the top right is the Master switch, and under it are five numbers: Channels, Sent today, Pending, Failed, and Longest backlog, followed by Global settings and two channel cards](../images/screen-notify.png)

| Number | Meaning |
|---|---|
| Channels | The number of enabled channels, and the total |
| Sent today | The number delivered today |
| Pending | The number waiting |
| Failed | The number left as failed |
| Longest backlog | The waiting time of the delivery that has waited longest. If it stays long, the notice "Delivery may be stalled" appears |

The "Master switch" at the top right is the switch that stops all channels. According to a comment in the source, it is on by default and exists so that sending can be stopped with one operation during maintenance. With the API, you change `notify_enabled` through `PUT /api/settings`. If you turn it off, `enabled` in `GET /api/notify/meta` becomes `false`.

## Add a channel

Press "Add channel", and the "Add notification channel" sheet opens. There are six kinds of destinations.

| Kind | What you enter | Default rate limit |
|---|---|---|
| DingTalk | Webhook URL, signing secret (only when the bot uses signing) | 20 per minute |
| Feishu | Webhook URL, signature-verification secret (only when signature verification is enabled on the bot) | 100 per minute |
| WeCom | Webhook URL | 20 per minute |
| Generic Webhook | The destination URL, the request method, headers, and the body template | Unlimited |
| Telegram | Bot Token, Chat ID, API URL (only when you use your own reverse proxy for the Bot API) | 20 per minute |
| Email | SMTP server, port, account, password, sender, recipients, implicit TLS | 60 per minute |

For the email port, 587 uses STARTTLS, and for 465 you turn on "Implicit TLS". You can write several recipients, separated by commas.

![The Add notification channel sheet, with DingTalk chosen. Channel type, Channel name, Webhook URL, Signing secret, Delivery timing, Rate limit, and Filter rules line up vertically](../images/screen-notify-add.png)

The fields common to every kind are as follows.

| Field | Meaning |
|---|---|
| Channel name | The name shown in the list |
| Delivery timing | "Real-time" (one message per finding) or "Digest" (one message per interval, combining the findings) |
| Rate limit (per minute) | The upper limit per minute. If empty, the default for the kind applies, and 0 means unlimited. What goes over the limit is delayed, not discarded |
| Enable this channel | If turned off, nothing is sent to this channel |
| Filter rules | Which findings to send (described later) |

Press "Send test message" in the sheet of a saved channel, and one test message is sent using the saved configuration (changes you make in the sheet are not tested until you save). With the API, it is `POST /api/notify/channels/{id}/test`. After saving, you cannot change a channel's kind on the screen. Changing the kind would be the same as replacing all the credentials, so create the channel anew (the API's `PATCH` accepts `kind`, according to the source).

In this book's verification, only Generic Webhook was run. DingTalk, Feishu, WeCom, Telegram, and Email have their destination services outside, so they were not run.

## Try a webhook

For the receiver, a Python program that only prints the request line and the body as they are is enough.

```python
import http.server, json, sys
class H(http.server.BaseHTTPRequestHandler):
    def do_ANY(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n).decode("utf-8", "replace") if n else ""
        print(f"{self.command} {self.path} content-type={self.headers.get('Content-Type')} ua={self.headers.get("User-Agent")} x-lab-token={self.headers.get("X-Lab-Token")}", flush=True)
        print(body, flush=True)
        self.send_response(200); self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")
    do_POST = do_PUT = do_PATCH = do_GET = do_ANY
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("0.0.0.0", 9100), H).serve_forever()
```

The double quotation marks inside an f-string can be written only in Python 3.12 or later. The ARTEX image built for this book has 3.12, so it can be reused as it is. Save the program as `hook.py` and run it on the same network as ARTEX.

```console
$ docker run -d --name hook --network artex-net --entrypoint python3 \
    -v "$PWD/hook.py:/hook.py:ro" artex:0.3.15-global.1 /hook.py
```

You can also create a channel with the API. Put the destination's `url`, `method`, and `headers` in `config`.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels \
    -d '{"name":"lab-hook","kind":"webhook","enabled":true,"mode":"realtime","config":{"url":"http://hook:9100/notify","method":"POST","headers":{"X-Lab-Token":"lab-secret-123"}}}'
{"id":4}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels/4/test -d '{}'
{"latency_ms":0,"ok":true}
```

When you read the channel back in the list, the values of `url` and `headers` are hidden. That is because a destination URL often has a token in it, and the headers often hold authentication information.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/notify/channels \
    | jq -c '.channels[0] | {id,name,config,rate_per_min}'
{"id":4,"name":"lab-hook","config":{"headers":"__masked__","method":"POST","url":"__masked__:…notify"},"rate_per_min":0}
```

### Pass `headers` as an object

The "Custom request headers" field on the screen is written one per line as `KEY=VALUE`. If you pass a string of the same form to the API's `headers`, the channel is saved, but the header is not attached. In the verification, a channel written with `"headers":"X-Lab-Token=lab-secret-123"` was created with `{"id":3}`, and the list showed `"headers":"__masked__:…et-123"`, but the receiver's `x-lab-token` was `None`. ARTEX reads only an object whose keys and values are both strings, and a string is discarded without an error. The screen converts the lines you wrote into an object before it sends them.

### The body template

For a service whose destination format is fixed, rewrite the body with "Request body template". The template is a Go template.

```text
{{.Title}} {{.Batch}} {{.Count}} {{.HomeURL}} {{.SentAt}}
```

These are variables of the whole message. Inside `{{range .Items}}`, `.Name`, `.VulnClass`, `.Severity`, `.Summary`, `.Assets`, `.DetailURL`, and `.StatusLabel` are available. To insert a string, write `{{json .Title}}`, not `{{.Title}}`. The plain form breaks the JSON when the title contains a quotation mark. If the template is empty, the built-in body seen at the beginning is used.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels \
    -d '{"name":"lab-hook-tpl","kind":"webhook","enabled":true,"mode":"realtime","config":{"url":"http://hook:9100/tpl","method":"PUT","body_template":"{\"text\":{{json .Title}},\"count\":{{.Count}}}"}}'
{"id":7}
```

The notification of a finding remained in the receiver's log as the following request. The method became the `PUT` that was specified.

```text
PUT /tpl content-type=application/json; charset=utf-8 ua=Go-http-client/1.1 x-lab-token=None
{"text":"[🔵 Low] Server header discloses the implementation and its version","count":1}
```

## Filter what is sent

With "Filter rules", you narrow down, per channel, the findings to send. If you write nothing, every finding is sent.

| Field | Meaning |
|---|---|
| Minimum severity | "No limit", "Low and above", "Medium and above", "High and above", or "Critical only". In the API's `min_severity`, put `low`, `medium`, `high`, or `critical` |
| Send only these vulnerability types | One keyword per line. Only findings whose vulnerability type partially matches a keyword, ignoring case, are sent. If empty, all are sent |
| Exclude these vulnerability types | The same form; findings that match are excluded. Exclusion takes priority over inclusion |
| Limit by task ID, Limit by asset ID | If empty, there is no limit. If filled in, only findings whose task or assets overlap with them in at least one are sent |
| Also send when a vulnerability's handling status changes | Also sends a message when a finding's handling status changes. It has meaning only for real-time channels |

With the API, put `min_severity`, `task_ids`, `asset_ids`, `vulnclass_include`, `vulnclass_exclude`, and `on_status_change` in `filter`.

To use "serious ones immediately, the rest in a batch", create two channels. One is real-time, with the minimum severity set to `high`. The other is digest, with no severity limit.

Two Low findings were sent through, side by side with other channels, to a channel whose minimum severity was `high`. The delivery records had no row for that channel. A mistyped value is refused at save time.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels \
    -d '{"name":"typo","kind":"webhook","config":{"url":"http://acme-shop:8080/x","method":"POST"},"filter":{"min_severity":"hgih"}}'
{"error":"올바르지 않은 최소 심각도입니다: \"hgih\". low / medium / high / critical 중에서 선택하거나, 비워 두면 제한하지 않습니다"}
```

According to a comment in the source, if the filter's JSON is broken when it is loaded, it is treated as no filter. The design chooses sending too much over missing a notification.

## Send as a digest

A channel set to "Digest" does not send per finding. At a fixed interval, it sends what has accumulated as one message. The interval is "Digest interval (minutes)" in "Global settings", and it is common to all digest channels. The default is 30 minutes, and you can specify anything from 1 minute to 1440 minutes (one day). A value outside the range is refused at save time.

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"notify_digest_interval_min":0}'
{"error":"The summary interval must be between 1 and 1440 minutes"}
```

With the interval set to 1 minute, a digest channel and real-time channels were lined up, and a scene with two findings was created. Below are the delivery records from then. Look at when the deliveries for the same finding were sent, by channel.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/notify/deliveries?page_size=20' \
    | jq -r '.deliveries[] | [.id,.finding_id,.channel_name,.state,.attempts,.created_at[11:19],(.sent_at // "-")[11:19]] | @tsv'
9	32	lab-hook-tpl	sent	1	22:53:42	22:53:42
8	32	lab-hook-digest	sent	1	22:53:42	22:54:42
7	32	lab-hook	sent	1	22:53:42	22:53:42
6	31	lab-hook-tpl	sent	1	22:53:42	22:53:42
5	31	lab-hook-digest	sent	1	22:53:42	22:54:42
4	31	lab-hook	sent	1	22:53:42	22:53:42
```

The columns are, in order, the delivery number, the finding number, the channel, the state, the number of attempts, the creation time, and the sending time. The times are in UTC. The two real-time channels finished sending in the same second in which the records were created. The two rows of `lab-hook-digest` were sent one minute later. The receiver got the two findings combined into one message. The title was `취약점 요약 · 총 2건` (Korean for "vulnerability summary · 2 in total"), `batch` was `true`, `count` was 2, and two findings lined up in `items`.

A digest goes out when the age of the oldest waiting delivery of that channel reaches the interval. According to the source, the method does not align to the clock's divisions, so a newly created channel does not immediately send a "digest" of a single finding, and accumulated findings are not made to wait for yet another cycle.

## The delivery log and resending

The "Delivery log" tab lists, for each delivery, the time, the finding, the channel, the state, the number of attempts, and the error. You can filter by channel and by state.

![The Delivery log tab. Two deliveries line up, both Low findings, with the channel lab-hook, the state Delivered, and 1 attempt](../images/screen-notify-log.png)

There are five states in the API.

| State | Meaning |
|---|---|
| `pending` | Waiting to be sent |
| `sending` | Picked up by the delivery loop and being sent |
| `sent` | Finished sending |
| `failed` | Used up its retries, or failed in a way that retrying cannot fix (for example an HTTP 4xx response other than 408 and 429), in which case it stops after the first attempt. It can be resent by hand |
| `skipped` | Not sent because the channel was disabled |

A delivery that fails for a temporary reason is retried automatically. The backoff table is 1 s, 5 s, 30 s, but the attempt counter is incremented when the delivery is claimed, so the waits actually used are 5 s and then 30 s (according to the source). There are at most three attempts, counting the first. When the receiver's container was stopped and then one finding was produced, `attempts` became 3 and the delivery stopped at `failed`.

```console
$ docker stop hook
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/notify/deliveries?state=failed' \
    | jq -c '{total, d:(.deliveries[0] | {id,finding_id,channel_name,state,attempts,last_error})}'
{"total":1,"d":{"id":10,"finding_id":"33","channel_name":"lab-hook","state":"failed","attempts":3,"last_error":"Still failed after 3 retries: 요청에 실패했습니다: Post hook:9100: dial tcp: lookup hook on 127.0.0.11:53: server misbehaving"}}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/notify/meta | jq -c .stats
{"channels":1,"channels_on":1,"pending":0,"failed":1,"sent_today":2,"backlog_age_ms":0}
```

The first half of `last_error` is in English, and the second half is Korean for "the request failed". The destination shows only `hook:9100`, without the URL's path. Bring the receiver back, press "Resend" on the screen or call `POST /api/notify/deliveries/{id}/retry`, and the delivery is sent again.

```console
$ docker start hook
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/deliveries/10/retry -d '{}'
{"ok":true}
```

When the delivery was read again a few seconds later, the state was `sent` and the number of attempts had gone back to 1.

## The link to the details

The `detail_url` in a notification's body is built from "Link base URL" in "Global settings". If the base is empty, `detail_url` is empty too, and the "View details" button is not attached. If you enter a base, `detail_url` becomes a URL that points to the finding's detail screen. `https://artex.example.com/function/findings/detail?id=35` in the second request at the beginning is an example, and a trailing slash on the base is removed at save time.

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/settings -d '{"notify_public_base_url":"ftp://x"}'
{"error":"The link base address must start with http:// or https://"}
```

The setting's key is `notify_public_base_url`, and what you put in it is the address of ARTEX as seen from outside.

## Restrictions on destinations

A notification's destination is a request that goes out from ARTEX's server. So that the feature cannot be used for requests aimed at internal services, nothing is sent to loopback and link-local addresses. Addresses of private networks (RFC 1918) are allowed. According to a comment in the source, this is deliberate, because sending to a service set up inside the organization is a common use. This restriction does not prevent every request to an internal service.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/notify/channels \
    -d '{"name":"meta","kind":"webhook","config":{"url":"http://169.254.169.254/x","method":"POST"}}'
{"error":"대상 URL이 올바르지 않습니다: 로컬 또는 링크 로컬 주소 169.254.169.254 로는 전송하지 않습니다 (로컬 서비스로 보내야 하면 ARTEX_NOTIFY_ALLOW_LOCAL=1 로 설정하세요)"}
```

The error means "the destination URL is not valid: nothing is sent to the local or link-local address 169.254.169.254 (if you must send to a local service, set `ARTEX_NOTIFY_ALLOW_LOCAL=1`)". `127.0.0.1` was refused with the same sentence. The error sentence says that setting this environment variable allows the send, but this book did not try setting it. A container name inside a Docker network (`hook`) resolves to a private address, so it passed as it was.

Other input mistakes are also refused at save time. An empty name, a kind outside the six, a delivery mode outside `realtime` and `digest`, and an empty destination URL all returned Korean errors. The errors for "Link base URL" and "Digest interval" were in English.

## What to know

- The frame of the messages (the test message, the digest title, and the errors when a channel is saved) is in Korean. The failure reasons mix English and Korean. The names and summaries of findings are the model's sentences, put in as they are.
- The summaries of findings and the names of assets go to the destination service. Before you add a channel, check that the content may leave your environment.
- What is hidden in a list response is a set of fields fixed per kind: the Webhook's `url` and `headers`, the `webhook` and `secret` of DingTalk and Feishu, the `webhook` of WeCom, the `bot_token` of Telegram, and the `password` of email. A hidden field on the screen carries a hint saying that entering a new value overwrites it and leaving it empty deletes the field.
- Sending to DingTalk, Feishu, WeCom, Telegram, and email was not run.
