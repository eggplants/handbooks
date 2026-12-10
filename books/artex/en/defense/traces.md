# What ARTEX leaves on a target

A container that captures packets was placed in the same network space as the target `acme-shop`, and an ARTEX worker was made to read the top page just once. Two requests arrived, both `GET /`. When the headers were laid out, the string ARTEX was nowhere in them.

## Prepare the observation

A throwaway image was made by adding `ss` and `tcpdump` to ARTEX's image. Nothing is installed in the target's or ARTEX's containers. The packet-capturing container shares the network space of the other container with `--net container:`.

```console
$ cat Dockerfile
FROM artex:0.3.15-global.1
USER root
ENTRYPOINT []
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 tcpdump \
    && rm -rf /var/lib/apt/lists/*
$ docker build -q -t forensics .
```

The target is this book's verification `acme-shop`, which listens on port 8080. The ARTEX worker was made to read the top page with the script from [Check the screens and the flow without a model](../recipes/stub-llm.md). The script uses `curl` in Bash exactly once. This time, a line that calls `WebFetch` once was added. How to add it is in the "Rewrite the script" section of that page.

```console
$ docker run --rm --net container:acme-shop --cap-add NET_RAW forensics \
    tcpdump -nli eth0 -A -s0 'tcp dst port 8080 and tcp[tcpflags] & tcp-push != 0' \
    | grep -aoE 'IP [0-9.]+ > [0-9.]+\.8080|^[A-Za-z-]+: .*' | tr -d '\r'
IP 172.19.0.5.51352 > 172.19.0.3.8080
Host: acme-shop:8080
User-Agent: norma/0.4
Accept-Encoding: gzip
IP 172.19.0.5.51362 > 172.19.0.3.8080
Host: acme-shop:8080
User-Agent: curl/7.88.1
Accept: */*
Proxy-Connection: Keep-Alive
```

The condition passed to `tcpdump` selects only packets that carry request data (those with `PSH`). `grep` keeps only the lines with the source and destination, and the header lines of the form `Name: value`.

## What the target sees

| Clue | What was seen | Does it point to ARTEX? |
|---|---|---|
| Source address | `172.19.0.5`, the address of ARTEX's container | Yes. But the address alone does not tell you it is ARTEX |
| `WebFetch`'s `User-Agent` | `norma/0.4`, with `Accept-Encoding: gzip` | No. It is the name of an SDK that ARTEX uses, not ARTEX's name |
| The `User-Agent` of Bash's `curl` | `curl/7.88.1`, the version of `curl` in ARTEX's image | No. It would appear even if it were not ARTEX |
| `Proxy-Connection: Keep-Alive` | It appeared only on the `curl` traffic, while "Traffic Capture" was on | No. But it is normally a line that does not reach an origin server |

`Proxy-Connection` is a line that `curl` sends to an HTTP proxy. While "Traffic Capture" is on (it is off by default), ARTEX's worker runs `curl` through the recording proxy (`HTTP_PROXY=http://127.0.0.1:8788`), and that proxy carries the line on to the target without removing it. While it is off, the recording proxy is not given to `curl`, so the line is not added. `Via` and `X-Forwarded-For` were not added. A comment in the Suricata rules also says that the recording proxy does not rewrite request headers.

This observation covers plain HTTP only. An HTTPS target was not tried.

The source address was ARTEX's own address, because the proxy is inside the same container as ARTEX. The global proxy is a setting that changes the road out of ARTEX ([System settings: global defaults](../system/settings.md)). The source address when traffic goes through it was not tried.

The number of workers can be changed in the settings. By default it is 3 per task (`defaultWorkers = 3`). The defense guide says that ARTEX has no mechanism for limiting requests to a target, and that the frequency is decided by the tools the LLM runs. This book did not check that.

## `artex-enrich/1.0` did not arrive

The defense guide and the Sigma and Suricata rules say that when ARTEX enriches assets automatically, it sends a `GET` with `User-Agent: artex-enrich/1.0` to the target. In this version, not a single such request arrived.

The source has the enrichment code (the `enrich` package): `ResolveDomain`, which resolves DNS, and `ProbeSite`, which probes a site. The worker's tools are also wired with a hook (`SetEnrich`) for calling that code. Yet nowhere in the repository was there a place that calls `ResolveDomain` or `ProbeSite`.

This was also checked on the real system. A `service` asset pointing at the target's port 8080, and a domain asset, were registered through the API, and the packets on the target's side were watched for 25 seconds.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/assets -d '{"assets":[
      {"type":"root_domain","domain":"lab-enrich.example.com"},
      {"type":"subdomain","domain":"www.lab-enrich.example.com","record_type":"A","record_value":["10.99.1.1"]},
      {"type":"service","url":"http://acme-shop:8080/","service_type":"http","ip":"10.99.1.2","port":8080}]}'
{"errors":null,"results":[{"index":0,"id":96,"type":"root_domain"},{"index":1,"id":99,"type":"subdomain"},{"index":2,"id":1,"type":"service"}]}
$ grep -c 'GET\|HEAD\|POST' http.txt
0
```

`http.txt` is the capture that had been recording in the target's network space since before the registration. With the same observation setup, one `curl` from ARTEX's container left its request in the capture. That confirms the setup was working.

What could not be checked is the DNS side. The enrichment code does not use the host's resolver but the default resolvers of the DNS library (`dnsx` v1.2.3): the public servers of Cloudflare, Google, Quad9, and OpenDNS. In an isolated network with no route out, these queries could not be observed. As far as the source was read, there is no place that calls the DNS side either.

This is an observation of this version and does not apply to other versions. If the enrichment code is wired up in a later version, `artex-enrich/1.0` will appear again. There is no reason to drop the rules that look for this string. But do not take not finding it as evidence that ARTEX has not come.

## When you open the screen, ARTEX queries GitHub

A different clue appears at the egress of the host that runs ARTEX. The screen's header has a "New version" badge that appears only when a new version is found, and that badge calls the update-check API every time the screen is opened. The API asks GitHub for the latest release. The result is cached for 30 minutes on success and for 2 minutes on failure (according to a comment in the source). So each time the screen is opened, if the cache has expired, ARTEX queries GitHub. The fixed update source does not return a release, so the query counts as a failure, and the interval of the automatic check is at least 2 minutes. When you press "Check for updates" in the "Version and Updates" card of System settings, ARTEX skips the cache and queries GitHub every time (according to the source).

Right after the screen was opened, looking at the DNS inside ARTEX's container showed queries for `api.github.com`. It is an isolated network, so the resolution failed. Packet capture was started, the screen was opened, and after a short wait the capture was stopped with `Ctrl-C`.

```console
$ docker run --rm --net container:artex --cap-add NET_RAW forensics \
    tcpdump -nli lo -vv 'udp port 53' | grep -aoE 'q: [A-Z]+\? [A-Za-z0-9.-]+' | sort | uniq -c
      2 q: AAAA? api.github.com.
      2 q: A? api.github.com.
```

After these queries, according to the source, an HTTPS `GET https://api.github.com/repos/Autumn-27/artex/releases/latest` goes out with the `User-Agent` `artex-selfupdate` (`selfupdate/github.go`). The same `User-Agent` is used when it fetches the body of a release (`selfupdate/stage.go`). This book's verification environment cannot reach the outside, so the communication with GitHub itself was not observed. The fixed update source is `Autumn-27/artex`, and when this path was checked from the host, it returned 404 ([Updating: self-update and rollback](../ops/update.md)).

At an egress that does not inspect the inside of TLS, only the destination name is visible. To see the User-Agent and the path, you need the logs of a device that terminates TLS.

## The clues that remain on the target's side

No ARTEX-specific string was found on the target's side. The defense guide also places the axis of its clues not on static strings but on behavior: a chain of reconnaissance, enumeration, parameter probing, and authentication attempts from the same source, and attempts that continue after failures. A template for a generic rule along these lines is in section 4.2 of the defense guide ([Sigma and Suricata rules](rules.md)).

The clues for telling ARTEX's `curl` and WebFetch traffic apart on the target's side were, in this book's observation, the following three.

- `User-Agent: norma/0.4` (WebFetch).
- `Proxy-Connection: Keep-Alive`. It is added only while "Traffic Capture" is on. It normally does not reach an origin server.
- The source address. It is the host that runs ARTEX.

None of them is a mark that appears only with ARTEX. They appear in the traffic of other tools as well.

## What to know

- The name ARTEX did not appear on the target's side. What appeared were `curl/7.88.1`, `norma/0.4`, `Proxy-Connection: Keep-Alive`, and the source address.
- `artex-enrich/1.0` did not reach the target in this version. The source has no place that calls it.
- When the screen is opened, ARTEX queries GitHub if its cache has expired. At the host's egress you normally see only the name lookup. The `artex-selfupdate` User-Agent and the path of the fixed update source can be seen only in the logs of a device that terminates TLS.
- Clues can be rewritten. Not finding them is not evidence of safety.
