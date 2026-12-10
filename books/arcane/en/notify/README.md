# Receive notifications

Opening Arcane's screen every time an image update is found or a container is updated automatically does not last. If you set up notifications, Arcane tells you when such events happen.

![Events in Arcane go through the notification settings and reach the destinations you enabled](../images/notify-flow.svg)

## Choose a destination

Set up notification destinations under "Notifications" in "System" in the sidebar. You choose from 11 providers: Email, Discord, Telegram, Signal, Slack, Ntfy, Pushover, Gotify, Matrix, Google Chat, and Generic Webhook. You set it up once on the manager, and remote agents use the same settings (confirmed in the source).

![The Notifications screen. The provider tabs are listed, and Generic Webhook is selected](../images/screen-notifications.png)

For every provider, turn on the "Enabled" switch, enter the destination's details, and press "Save". The fields differ by provider. For example, Email asks for an SMTP server, and Slack and Discord ask for a token.

Secret fields such as tokens and passwords are encrypted when saved (confirmed in the source) and come back empty when read from the screen or the API. When `{"token": "xoxb-…", "channel": "ops"}` was saved to Slack and read back, `token` came back empty and `channel` came back as it was. The fields affected are fixed for each provider: Email's SMTP password, the tokens of Slack, Discord, Pushover, and Gotify, Telegram's bot token, and so on.

Generic Webhook has no such masked fields. The URL and the `Authorization` token written in a custom header appeared as they were in the API response. If a token is embedded in the destination URL, or you use an `Authorization` header, assume that anyone who can read the notification settings can also read that token.

Here, "Generic Webhook", whose received content is easy to check, is used to see what is actually sent. The webhook in this chapter is one that Arcane sends out. The webhook that calls Arcane from outside is covered in [Trigger Arcane from outside with webhooks](webhooks.md).

## See what is sent

As the receiving end, run a small HTTP server that only prints what it receives, on port 9000 of the host. It was run in a container named `hook` and recreated for each experiment.

```python
import http.server

class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get('content-length', 0))
        body = self.rfile.read(n).decode('utf-8', 'replace')
        print('POST', self.path, 'content-type=' + str(self.headers.get('content-type')), flush=True)
        print(body, flush=True)
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
    def log_message(self, *a): pass

http.server.HTTPServer(('0.0.0.0', 9000), H).serve_forever()
```

In the "Webhook URL" of Generic Webhook, enter this receiver's `http://10.89.77.2:9000/arcane` (`10.89.77.2` is docker01's address) and enable it. Leave the other fields at their defaults. In the CLI, `arcane-cli admin notifications settings set` saves the same setting. Pass the setting as JSON, and `--agent 0` points to the manager itself.

![The lower half of Generic Webhook. The switches for the events to notify, and the menu for sending a test](../images/screen-notifications-events.png)

The lower half lists the switches for the events to notify. "Image Update Detected" is the detection of an update, "Container Updated" is the update of a container, "System Prune Report" is the result of a scheduled prune, "Vulnerability Found (Fix Available)" is the result of a vulnerability scan, and "Auto-Heal Restart" is the restart by auto-heal. Right after you enable it, all of them are on.

Let's get an update detected. Push a new image to the registry under the same tag as the image on the host, then check for updates.

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://10.89.77.2:9000/arcane"}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 1
  Enabled            true
$ arcane-cli images updates check localhost:5000/acme/web:1 --agent 0 > /dev/null
$ docker logs hook
POST /arcane content-type=application/json
{"message":"Container Image Updates Available\n\n1 container image has an update available.\nEnvironment: docker01\n\nlocalhost:5000/acme/web:1\n• Type: digest\n• Current: sha256:fce2b7...\n• Latest: sha256:908920...\n\n","title":"Container Image Updates Available"}
```

A POST with `Content-Type: application/json` reached the receiver. The body is JSON with two keys, `title` and `message`. `message` holds text that contains line breaks. Now update that container.

```console
$ arcane-cli containers update web --agent 0 > /dev/null
$ docker logs hook
POST /arcane content-type=application/json
{"message":"Container Image Updates Available\n\n1 container image has an update available.\nEnvironment: docker01\n\nlocalhost:5000/acme/web:1\n• Type: digest\n• Current: sha256:fce2b7...\n• Latest: sha256:908920...\n\n","title":"Container Image Updates Available"}
POST /arcane content-type=application/json
{"message":"✅ Container Successfully Updated\n\nYour container has been updated with the latest image version.\n\nEnvironment: docker01\nContainer: web\nImage: localhost:5000/acme/web:1\nStatus: Updated Successfully\nPrevious Version: sha256:fce2b7...\nCurrent Version: localhost:5000/acme/web:1\n","title":"Container Updated"}
```

When the update finishes, a second one arrives. The detection of an update and the completion of an update are separate notifications.

### Narrow down the events to notify

If you write event names and boolean values in `events` of the setting, you can switch notifications on and off for each event. The names are `image_update`, `container_update`, `vulnerability_found`, `prune_report`, and `auto_heal`. An event you do not write stays enabled. This is why notifications arrived above even though the setting had no `events`. For an event you want to stop, write `false` explicitly.

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://10.89.77.2:9000/arcane","events":{"image_update":false}}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 2
  Enabled            true
$ docker logs hook | grep -c '^POST'
0
$ arcane-cli containers update web --agent 0 > /dev/null
$ docker logs hook | grep -c '^POST'
1
```

Right after the update was detected, there were 0 notifications, and after the container was updated, 1 arrived. Only the notification for the detection of an update is stopped.

## Change the shape of the body with a payload template

The default body is JSON with only `title` and `message`. If the destination requires another shape (for example, a key named `text`), decide the shape of the body with a "Payload Template". In the template, you can use `{{.title}}`, `{{.message}}`, `{{.environment}}` (the environment's name, docker01 here), `{{.environmentId}}`, `{{.event}}` (the kind of event), and `{{.timestamp}}`.

Put the template in `payloadTemplate` as a JSON string. Here, the following template is used.

```text
{"text": "{{.title}}", "env": "{{.environment}}", "event": "{{.event}}", "at": "{{.timestamp}}"}
```

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://10.89.77.2:9000/arcane","contentType":"application/json","payloadTemplate":"{\"text\": \"{{.title}}\", \"env\": \"{{.environment}}\", \"event\": \"{{.event}}\", \"at\": \"{{.timestamp}}\"}"}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 3
  Enabled            true
$ arcane-cli images updates check localhost:5000/acme/web:1 --agent 0 > /dev/null
$ docker logs hook
POST /arcane content-type=application/json
{"text": "Container Image Updates Available", "env": "docker01", "event": "image_update", "at": "2026-12-10T00:06:11Z"}
```

The body took the shape of the template. The only names you can write in the template are the six above. If you write another name, such as `{{.environment_id}}`, it does not cause an error, and the string `<no value>` goes in (not tested).

For a destination that needs headers, give them in "Custom Headers" in the form `Authorization:Bearer <token>`, separated by commas. You can also change the method and the content type. This notation was not tested.

## Test whether it can be sent

In the "Test Provider" menu below the settings, choose one of Simple, Image Update, Batch Image Updates, Vulnerability, Prune Report, and Auto-Heal to send a sample notification. The body of a sample has the same shape as the body of a real event, with placeholder values such as `test/image:latest`. Use it to check the destination's settings.

The CLI's `arcane-cli admin notifications test` sends only one kind of sample.

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://10.89.77.2:9000/arcane"}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 4
  Enabled            true
$ arcane-cli admin notifications test generic --agent 0

  ✓ Notification test for generic successful
$ docker logs hook
POST /arcane content-type=application/json
{"message":"🔔 Container Image Update Notification\n\nEnvironment: docker01\nImage: test/image:latest\nStatus: Update Available\nUpdate Type: digest\nCurrent: sha256:abc123def456789012345678901234567890\nLatest: sha256:xyz789ghi012345678901234567890123456\n","title":"Container Image Update"}
```

What arrived was the sample for the detection of an update. Choosing "Simple" in the screen's menu delivers the same one.

## When notifications do not arrive

If sending the sample fails, the reason it could not be sent is shown. If the destination's port is wrong or the receiver is stopped, you get something like `dial tcp 10.89.77.2:9999: connect: connection refused` (not tested; the next `localhost` example confirmed up to `connection refused`).

If the sample arrives but real notifications do not, check the following.

- Whether the event's switch is on
- Whether that event is actually happening. For example, the notification for the detection of an update arrives when an update check finds a new update. Update checks run in the job at minute 0 of every hour and in checks you run by hand ([Detect image updates and apply them](../updates/README.md))

When the destination was set to `http://localhost:9000/arcane`, sending the sample failed with `connection refused`. Arcane runs inside a container, so `localhost` points to Arcane's own container, not to the host. For the destination, write the host's IP address or a host name that resolves.

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://localhost:9000/arcane"}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 4
  Enabled            true
$ arcane-cli admin notifications test generic --agent 0 2>&1 | grep -o 'connect: connection refused'
connect: connection refused
```
