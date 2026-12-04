# Operations: backups, the API, and upgrades

When headscale is down, new nodes cannot join and configuration changes do not reach the nodes. In operations, you prepare for three things: not losing data, being able to inspect its state, and upgrading versions safely.

## Checking that it is running

`headscale health` checks whether the server responds. You can do the same check over HTTP at `/health`.

```console
$ headscale health
$ curl -s http://127.0.0.1:8080/health
{"status":"pass"}
```

`/version` returns the server's version.

```console
$ curl -s http://127.0.0.1:8080/version
{"version":"v0.29.8","commit":"5aeae67c551d681f79e14be45eddac093c604de8","buildTime":"2026-11-26T15:59:10Z","go":{"version":"go1.27.4","os":"linux","arch":"amd64"},"dirty":false}
```

## Logs and metrics

`log.level` sets how detailed the logs are. When you want to investigate, set it to `debug` or `trace`. To see the queries to the database, also enable `database.debug`.

`metrics_listen_addr` (default `127.0.0.1:9090`) serves metrics and a debugging page. You can see the connected nodes, the active policy, the DERP map, and more. **Never expose it to the internet.** When you do not use it, disable it by setting `metrics_listen_addr` to `null`.

```console
$ curl -s http://127.0.0.1:9090/metrics | head -4
# HELP go_gc_duration_seconds A summary of the wall-time pause (stop-the-world) duration in garbage collection cycles.
# TYPE go_gc_duration_seconds summary
go_gc_duration_seconds{quantile="0"} 2.3615e-05
go_gc_duration_seconds{quantile="0.25"} 2.7844e-05
```

## API keys and the REST API

The administrative HTTP API and gRPC authenticate with an API key.

```console
$ headscale apikeys create --expiration 90d
hskey-api-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale apikeys list
ID | Prefix                     | Expiration          | Created            
1  | hskey-api-xxxxxxxxxxxxxxxxxxxxxxxx*** | 2027-03-04 13:35:23 | 2026-12-04 13:35:23
```

You can see the whole key only when you create it. If you lose it, expire it and create a new one (`headscale apikeys expire --prefix <prefix>`). The REST API is at `/api/v1`, and you pass the key in `Authorization: Bearer`.

```console
$ curl -s -H "Authorization: Bearer hskey-api-xxxxxxxxxxxxxxxxxxxxxxxx" http://127.0.0.1:8080/api/v1/user
{"users":[{"id":"1", "name":"alice", "createdAt":"2026-12-04T13:35:12.962971030Z", "displayName":"", "email":"", "providerId":"", "provider":"", "profilePicUrl":""}]}
```

`/swagger` shows the API definition. To control the server with the `headscale` command from another machine over gRPC (port 50443 by default), you need a TLS-encrypted connection and an API key.

## Backups

The state of headscale is in the configuration file and the data directory (keys, the policy, and the SQLite database). In a standard installation, copying the following two directories is enough.

```console
$ TIMESTAMP=$(date +%Y%m%d%H%M%S)
$ cp -aR /etc/headscale /etc/headscale.backup-$TIMESTAMP
$ cp -aR /var/lib/headscale /var/lib/headscale.backup-$TIMESTAMP
```

If you use PostgreSQL, back up the database with the PostgreSQL procedure.

## Upgrades

Each upgrade runs a database migration. **Always upgrade one version at a time, through the stable releases in order.** Never skip 0.28 when going from 0.27 to 0.29. Proceed with the update in the following order.

1. Read the release notes for the new version. They list breaking changes along with version-specific steps
2. Stop headscale
3. Take a backup
4. Replace it with the new version using the same installation method
5. Compare your configuration file with the `config-example.yaml` of the new version and update it
6. Start headscale

Client versions have a lower limit too. The startup log shows the message `Clients with a lower minimum version will be rejected` together with the minimum version that is accepted (`minimum_version`). Older clients are rejected.
