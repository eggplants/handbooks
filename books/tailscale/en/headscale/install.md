# Installing `headscale`

There are four ways to install it: the official DEB package, a release binary, a container, and a build from source. The official documentation recommends the DEB package on Debian and Ubuntu, because the package sets up a dedicated user, a default configuration, and a systemd service.

## What you need to run it

The prerequisites given in the headscale documentation are as follows.

- A server with a public IP address. Having both IPv4 and IPv6 is best
- Reachability by clients on port 443 (HTTPS). It also works over HTTP or on ports other than 443, but there are situations where clients assume port 443, so that is not recommended for production
- A reasonably recent Linux or BSD
- A dedicated user to run headscale

The ports depend on the features.

| Port | Purpose | Exposed |
|---|---|---|
| tcp/443 | Connections from clients. Also needed when you use the built-in DERP | Yes |
| tcp/80 | The Let's Encrypt HTTP-01 challenge | Only when you use the built-in ACME |
| udp/3478 | STUN. Needed when you use the built-in DERP | Yes |
| tcp/50443 | Remote control over gRPC | Only when you use it |
| tcp/9090 | Metrics and debugging | No |

## DEB package

Download the `.deb` from the releases page and install it with `apt`.

```console
$ HEADSCALE_VERSION="0.29.8"
$ HEADSCALE_ARCH="amd64"
$ wget --output-document=headscale.deb \
    "https://github.com/juanfont/headscale/releases/download/v${HEADSCALE_VERSION}/headscale_${HEADSCALE_VERSION}_linux_${HEADSCALE_ARCH}.deb"
$ sudo apt install ./headscale.deb
```

Edit `/etc/headscale/config.yaml` for the configuration and restart the service.

```console
$ sudo systemctl restart headscale
$ sudo systemctl status headscale
```

## Container

An image named `docker.io/headscale/headscale:<version>` exists. Mount the configuration directory and the data directory and run `serve`.

```console
$ mkdir -p ./headscale/{config,lib}
$ cd ./headscale
$ docker run \
    --name headscale \
    --detach \
    --read-only \
    --tmpfs /var/run/headscale \
    --volume "$(pwd)/config:/etc/headscale:ro" \
    --volume "$(pwd)/lib:/var/lib/headscale" \
    --publish 127.0.0.1:8080:8080 \
    --publish 127.0.0.1:9090:9090 \
    --health-cmd "CMD headscale health" \
    docker.io/headscale/headscale:0.29.8 \
    serve
```

This image contains neither a shell nor debugging tools. For investigation, use the version with `-debug` (`headscale/headscale:0.29.8-debug`). The documentation notes that the container method was written by the community and has not been verified by the official developers.

## Building from source

If you have Go, you can build a single binary from a tag in the repository. The examples in this book use `v0.29.8` built this way.

```console
$ git clone --branch v0.29.8 https://github.com/juanfont/headscale
$ cd headscale
$ go build -o headscale ./cmd/headscale
```

## Checking the installation

`headscale version` prints the version. `headscale configtest` checks the configuration file.

```console
$ headscale version
headscale version v0.29.8
commit: 5aeae67c551d681f79e14be45eddac093c604de8
build time: 2026-11-26T15:59:10Z
built with: go1.27.4 linux/amd64
$ headscale configtest
2026-12-04T13:35:06Z INF Opening database database=sqlite3 path=/var/lib/headscale/db.sqlite
$ headscale health
```

After installing, create a user and register nodes ([Registering nodes: web authentication and auth keys](register.md)).
