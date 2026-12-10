# Put Arcane behind a reverse proxy

You want to use Arcane at your company's `https://arcane.example.com`. You put Caddy or Nginx in front and terminate HTTPS there. It works from the browser. From Arcane's side, though, every connection comes from the proxy. Whether a request came in over HTTPS, and who it came from, depends on whether Arcane trusts the headers the proxy adds.

![Arcane behind a reverse proxy. The browser reaches the proxy over HTTPS, and the proxy adds X-Forwarded-For and X-Forwarded-Proto and passes the request to Arcane. Arcane trusts those headers only when the connection comes from within the range of ARCANE_TRUSTED_PROXIES](../images/ops-proxy.svg)

## Put the proxy in place

With Caddy, pass `https://localhost:8443` to Arcane. Caddy creates the certificate itself (`local_certs`).

```text
{
	local_certs
	auto_https disable_redirects
}

https://localhost:8443 {
	reverse_proxy 10.89.77.2:3552
}
```

```console
$ curl -sk https://localhost:8443/api/health
{"$schema":"http://10.89.77.2:3552/api/api/schemas/HealthResponse.json","status":"UP"}
```

`10.89.77.2` is the address of the host that runs Arcane. `-k` tells curl to trust Caddy's self-signed certificate. Both the screen and the API work through the proxy. Whether the screen's WebSocket connects through the proxy was not tested.

## What happens when you configure nothing

Log in through the proxy and look at the names of the cookies that come back.

```console
$ curl -sk -i -X POST https://localhost:8443/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"Arcane-alice-2026"}' | grep -i '^set-cookie' | sed -E 's/^set-cookie: ([^=]+)=[^;]*/\1/'
token; Path=/; Max-Age=86459; HttpOnly; SameSite=Lax
token.1; Path=/; Max-Age=0; HttpOnly; SameSite=Lax
token.2; Path=/; Max-Age=0; HttpOnly; SameSite=Lax
token.3; Path=/; Max-Age=0; HttpOnly; SameSite=Lax
refresh; Path=/api/auth; Max-Age=604799; HttpOnly; SameSite=Strict
```

The valid cookies are the two, `token` and `refresh`, and neither has `Secure`. `token.1` to `token.3` come back with `Max-Age=0` to delete the split cookies that are not used (when the token is long, it is split across `token` and these; confirmed in the source). Arcane does not believe the request came in over HTTPS. This is because the connection arrives as plain HTTP, after the proxy has terminated the HTTPS it received.

Arcane's log also shows a warning.

```console
$ docker logs arcane 2>&1 | grep -o 'X-Forwarded-For received from an untrusted peer[^"]*' | head -1
X-Forwarded-For received from an untrusted peer; clients behind this proxy share one rate-limit bucket. Set ARCANE_TRUSTED_PROXIES to the proxy's address range. peer=172.19.0.1:32878
```

The log means that everyone behind the proxy shares one rate-limit bucket. The login path is limited to five requests per minute for each source IP address ([Call the API directly](../api/README.md)). If the source looks like a single proxy, that is five requests for everyone together. Instead of the proxy, attach `X-Forwarded-For` yourself and check whether two clients each get their own bucket.

```console
$ for i in 1 2 3 4 5 6 7; do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:3552/api/auth/login -H 'X-Forwarded-For: 203.0.113.1' -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'; done; echo
401 401 401 401 401 429 429
$ curl -s -o /dev/null -w 'Another client: %{http_code}\n' -X POST localhost:3552/api/auth/login -H 'X-Forwarded-For: 203.0.113.2' -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'
Another client: 429
```

The first client gets 429 from the sixth request. The second client, whose `X-Forwarded-For` value is different, uses the same bucket, so it also gets 429.

## `ARCANE_TRUSTED_PROXIES`: decide which proxies to trust

Pass the address ranges (CIDR) of your proxies to `ARCANE_TRUSTED_PROXIES`, separated by commas. Arcane trusts `X-Forwarded-For` and `X-Forwarded-Proto` on connections that arrive from this range. The example trusts a proxy inside a Docker bridge (`172.16.0.0/12`).

```yaml
    environment:
      - ARCANE_TRUSTED_PROXIES=172.16.0.0/12
```

```console
$ curl -sk -i -X POST https://localhost:8443/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"Arcane-alice-2026"}' | grep -i '^set-cookie' | sed -E 's/^set-cookie: ([^=]+)=[^;]*/\1/'
__Host-token; Path=/; Max-Age=86459; HttpOnly; Secure; SameSite=Lax
__Host-token.1; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax
__Host-token.2; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax
__Host-token.3; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax
__Secure-refresh; Path=/api/auth; Max-Age=604799; HttpOnly; Secure; SameSite=Strict
```

The cookie names change to `__Host-token` and `__Secure-refresh`, and `Secure` is added. A browser sends these `Secure` cookies only over HTTPS. These changes happen because Arcane trusted `X-Forwarded-Proto: https`. An `X-Forwarded-Proto` from a proxy outside the range is ignored (confirmed in the source).

The source IP address is also read from `X-Forwarded-For` from now on. Instead of the proxy, attach the header yourself and check whether the rate-limit buckets are separated.

```console
$ for i in 1 2 3 4 5 6 7; do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:3552/api/auth/login -H 'X-Forwarded-For: 203.0.113.1' -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'; done; echo
401 401 401 401 401 429 429
$ curl -s -o /dev/null -w 'Another client: %{http_code}\n' -X POST localhost:3552/api/auth/login -H 'X-Forwarded-For: 203.0.113.2' -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'
Another client: 401
```

The first client gets 429 from the sixth request. The second client, on the other hand, can use a different bucket, and 401 (wrong password) comes back. Connections from this range are trusted even if they do not go through the proxy. As the experiment above showed, a forged header sent directly to `3552` also got through. Narrow the range to the proxy's address only, and do not expose `3552` to the outside.

When the proxy is on the same host as Arcane, pass a loopback IP address, as in `ARCANE_LISTEN=127.0.0.1`. If `ARCANE_TRUSTED_PROXIES` is empty, a loopback proxy (`127.0.0.0/8` and `::1`) is trusted automatically (confirmed in the source). A host name such as `localhost` is not trusted. Whether the connection works when you run it in a container was not tested.

## Allow only HTTPS

If you enable the setting `hstsEnabled` ("HTTP Strict Transport Security" under "Authentication" in System), responses that arrive over HTTPS get `Strict-Transport-Security: max-age=31536000`. For one year, the browser connects to that host name only over HTTPS. Enable it after you have confirmed that HTTPS works.

```console
$ echo '{"hstsEnabled": "true"}' > hsts.json
$ arcane-cli settings update --scope authentication --agent 0 -f hsts.json --yes

  ✓ Settings updated successfully
$ curl -skI https://localhost:8443/api/health | grep -i strict-transport
strict-transport-security: max-age=31536000
$ curl -sI localhost:3552/api/health | grep -ci strict-transport
0
```

The header is added only to responses that came in over HTTPS, and not to HTTP responses that do not go through the proxy. It is an authentication setting, so add `--scope authentication`.

## Settings to adjust for the proxy

- Set `ARCANE_APP_URL` to the URL as seen from outside the proxy (`https://arcane.example.com`). It goes into the agent's enrollment token, and it is used as the last fallback when building the OIDC redirect URI. The internal address appears in `$schema` above because `ARCANE_APP_URL` was not corrected
- Do not let the proxy rewrite the `Host` header. Arcane refuses a write from a browser whose `Origin` matches neither `Host` nor the origin of `ARCANE_APP_URL` with a 403, `Cross-origin request blocked` (confirmed in the source). Calls that carry an API key or a Bearer token are not subject to this check

## Receive HTTPS in Arcane itself

You can also have Arcane receive HTTPS itself, without a proxy. Create a self-signed certificate with `arcane-cli generate tls`, and pass `ARCANE_TLS_ENABLED=true`, `ARCANE_TLS_CERT_FILE`, and `ARCANE_TLS_KEY_FILE`.

```console
$ arcane-cli generate tls --out-dir ~/arcane-tls --host arcane.example.com
Generated Arcane TLS assets (ECDSA P-384)
Server cert: /home/alice/arcane-tls/server.crt
Server key: /home/alice/arcane-tls/server.key

Manager env
ARCANE_TLS_ENABLED=true
ARCANE_TLS_CERT_FILE=/home/alice/arcane-tls/server.crt
ARCANE_TLS_KEY_FILE=/home/alice/arcane-tls/server.key
$ openssl x509 -in ~/arcane-tls/server.crt -noout -subject -ext subjectAltName 2>&1 | head -4
subject=O=Arcane, CN=localhost
X509v3 Subject Alternative Name:
    DNS:arcane.example.com
```

If you repeat `--host`, you can put several server names in the certificate (only one was tried here). The configuration in which Arcane actually receives HTTPS was not tested.
