# Connections Arcane makes on its own

You put Arcane on a company network that requires permission for outbound connections. Even when no one is using the screen, there are places the manager connects to on its own. If you do not know what it sends, where, and when, you cannot even write the request for permission.

## The list of destinations

As far as the source confirms, they are as follows. Connections to images and registries that a user specified through an operation are not included. The destinations and how to stop them were confirmed in the source. The only one that was run is the sending of anonymous usage statistics (next section).

- Anonymous usage statistics (the `analytics-heartbeat` job)
  - Destination: `https://checkin.getarcane.app/heartbeat`
  - What is sent: the version, the instance ID, and whether it is a manager or an agent
  - When: it decides every hour whether to send, and sends at most once every 24 hours
  - How to stop: `ARCANE_ANALYTICS_ENABLED=false`, or the setting `analyticsEnabled`
- The check for Arcane updates
  - Destination: `https://api.github.com/repos/getarcaneapp/arcane/releases/latest`, and the registry of Arcane's image (`ghcr.io`, `docker.io`, or `public.ecr.aws`; chosen with the setting `updateCheckRegistry`)
  - What is sent: only queries for public information
  - When: to show the version on screen and to notify about updates. The interval was not checked
  - How to stop: `ARCANE_UPDATE_CHECK_ENABLED=false`, or the setting `updateCheckEnabled`
- Monitoring image updates (the `image-polling` job)
  - Destination: the registries of the images that containers use (`docker.io`, `ghcr.io`, your company's registry, and so on)
  - What is sent: queries for the digest of a tag. For a registry whose credentials you registered, those credentials are used
  - When: enabled by default, at minute 0 of every hour (`0 * * * *`)
  - How to stop: disable "Image Update Watcher" under "Automations" in Settings ([Detect image updates and apply them](../updates/README.md))
- Vulnerability scanning
  - Destination: `ghcr.io/getarcaneapp/tools` (the scanner image), and `ghcr.io/getarcaneapp/trivy-db`, `trivy-java-db`, and `trivy-checks` (the databases). `ghcr.io` or `docker.io` is chosen with the settings `toolsImageRegistry` and `trivyDbRegistry`
  - What is sent: image pulls
  - When: when you run a scan. The periodic scan (the setting `vulnerabilityScanEnabled`) is disabled by default
  - How to stop: do not use scanning
- Vulnerability threat intelligence (the `vulnerability-risk` job)
  - Destination: `https://www.cisa.gov/`, `https://raw.githubusercontent.com/cisagov/kev-data/` (the list of vulnerabilities that were actually exploited), and `https://api.first.org/data/v1/epss` (the probability of exploitation)
  - What is sent: the CVE IDs of the stored scan results, attached to the EPSS query
  - When: the job starts at minute 17 of every hour (`17 * * * *`) and does not fetch again within 20 hours. It runs even if you have not scanned
  - How to stop: the setting `vulnerabilityThreatIntelEnabled` (enabled by default). Disabling the feature setting `featureVulnerabilityManagementEnabled` also stops it
- Mobile notifications
  - Destination: `https://apns.getarcane.app`
  - What is sent: not checked
  - When: only when the setting `apnsEnabled` is enabled
  - How to stop: disabled by default
- Relay of the screen's telemetry data (OpenTelemetry)
  - Destination: the place specified with `OTEL_*`
  - What is sent: the telemetry data the screen produces
  - When: only when you pass `OTEL_EXPORTER_OTLP_ENDPOINT` or similar
  - How to stop: do not pass them

## Anonymous usage statistics

`analytics-heartbeat` is enabled by default. It appears in `arcane-cli jobs list`.

```console
$ arcane-cli jobs list --agent 0 | grep -i analytics
│ analytics-heartbeat      │ Analytics Heartbeat      │ telemetry   │ automatic (checked hourly; sent once per 24h) │ -                    │ true    │
```

As the list's "automatic (checked hourly; sent once per 24h)" says, the job decides every hour whether to send. It sends at most once every 24 hours. How this relates to the decision right after startup was not checked. What is sent is only the following three items (confirmed in the source).

```json
{"version": "3.2.1", "instance_id": "<random ID>", "server_type": "manager"}
```

It does not contain the user's name, host names, or container information. An agent also sends the same content, with `agent` in `server_type`. To stop it on the agent side, pass the same environment variable to the agent's container too (not tested).

The job also runs once right after the manager starts. To see in the log what would be sent before sending it, start a throwaway manager with the destination's name pointed at the loopback inside the container.

```console
$ docker run -d --name arcane-priv --add-host checkin.getarcane.app:127.0.0.1 -e ARCANE_ENCRYPTION_KEY=$(cut -d= -f2- ~/arcane/.env) ghcr.io/getarcaneapp/manager:v3.2.1
0d012407995821803be36e49538edf15f74533dfb1474bfd0e2f81bd37855f54
$ docker logs arcane-priv 2>&1 | sed -E 's/\x1b\[[0-9;]*m//g' | grep -E 'analytics heartbeat' | cut -c1-260
Dec 10 01:07:23.939 INF sending analytics heartbeat version=3.2.1 instanceId=a564596e-a487-4530-9139-7d06f358ee98 serverType=manager heartbeatUrl=https://checkin.getarcane.app/heartbeat env=production
Dec 10 01:07:25.173 ERR analytics heartbeat failed; retrying after the retry delay error="failed to send request: Post \"https://checkin.getarcane.app/heartbeat\": dial tcp 127.0.0.1:443: connect: connection refused" retryDelay=1h0m0s
Dec 10 01:07:29.726 INF skipping analytics heartbeat; next one is not due yet nextAttemptAt=2026-12-10T02:07:25.173Z
```

The `sending analytics heartbeat` line shows the version and the instance ID to be sent, the server type, and the destination URL. The destination points to the loopback, so the connection fails on the second line. After a failure, the next attempt is one hour later. The `skipping` on the third line is the decision made four seconds after the failure, and it means nothing is sent until `nextAttemptAt`.

The setting `analyticsEnabled` is a setting for the whole manager, so change it not with `arcane-cli settings set` but with the API's `PATCH /api/settings`. Whether `settings update` can change it was not checked.

```console
$ curl -s -X PATCH localhost:3552/api/settings -H "X-API-Key: $(cat ~/arcane-key)" -H 'Content-Type: application/json' -d '{"analyticsEnabled":"false"}' -o /dev/null -w '%{http_code}\n'
200
$ curl -s -H "X-API-Key: $(cat ~/arcane-key)" localhost:3552/api/settings | jq -c '.settings[] | select(.key=="analyticsEnabled") | {key, value, default, source}'
{"key":"analyticsEnabled","value":"false","default":"true","source":"db"}
```

## The check for Arcane updates

The version shown on screen and the update notification are decided by queries to GitHub's release information and to the registry of Arcane's image (confirmed in the source). If you disable `updateCheckEnabled`, Arcane stops these queries, and update notifications no longer appear. Even if you stop the update check, you can still do the update itself by hand ([Upgrade Arcane](upgrade.md)).

## When you stop the connections

Of the connections that do not depend on a user's operation, to stop Arcane's own two (anonymous usage statistics and the update check), pass `ARCANE_ANALYTICS_ENABLED=false` and `ARCANE_UPDATE_CHECK_ENABLED=false`. In an environment closed off from the outside, also disable the monitoring of image updates ("Image Update Watcher" in Settings) and the setting `vulnerabilityThreatIntelEnabled`. What happens if you leave it enabled in an environment that cannot reach the sources of KEV and EPSS was not checked (the settings screen also says to disable it on an isolated network). When you use vulnerability scanning, add the place where the scanner image and the databases are pulled from (`ghcr.io`) to the allowed list. Whether `HTTP_PROXY` takes effect for these connections in an environment that goes out through a proxy was not checked ([Environment variable reference](../appendix/env.md)).
