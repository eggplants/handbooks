# Traffic: record traffic as evidence

A finding says "the `Server` header reveals the name of the implementation". The evidence field holds the output of `curl` that the worker pasted. But reading the pasted string does not tell you when that output came back, from which target, or in response to what request. ARTEX can record, as they are, the HTTP exchanges that the agents sent. With the records, you can show a finding's evidence not as a pasted string but as the actual requests and responses.

## Turn recording on

Traffic recording is off by default. Turn on "Traffic Capture" in "System settings" in the sidebar ([System settings: global defaults](../system/settings.md)). When it is on, the HTTP traffic of the commands that workers run passes through the recording proxy and is saved, and the `traffic_search`, `traffic_get`, and `traffic_blob` tools and guidance about the proxy are given to the agents. When you switch it, the agents are re-created and the change takes effect immediately. While it is off, no agent traffic is recorded, and the agents are not given the proxy or the traffic tools.

The recording proxy is go-mitmproxy built into ARTEX, and it has been listening on port 8788 since startup. When you turn the switch on, the agents start using it. Even with the switch off, traffic that reaches this proxy is recorded ([Restricting access: bind address and CORS](../ops/network.md)).

```console
$ docker logs artex 2>&1 | grep -E 'traffic\]|capture proxy'
2026/12/09 20:30:48 [traffic] recording proxy on :8788 (set HTTP_PROXY=http://127.0.0.1:8788 + trust _ca CA)
2026/12/09 20:30:48 [mcp] browser MCP capture proxy configuration removed
2026/12/09 21:42:16 [mcp] browser MCP capture proxy attached: http://127.0.0.1:8788 (CA /app/data/traffic/_ca/mitmproxy-ca-cert.pem)
```

The first line is right after startup, and the third line is right after the switch was turned on.

When a worker runs a command, ARTEX adds `HTTP_PROXY`, `HTTPS_PROXY`, and `ALL_PROXY` (including the lowercase versions of the same names) and `NODE_USE_ENV_PROXY=1` to its environment. To read HTTPS, it also passes the proxy's CA certificate in `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, `REQUESTS_CA_BUNDLE`, `GIT_SSL_CAINFO`, and `NODE_EXTRA_CA_CERTS`. The route is decided by environment variables, so the traffic of commands that obey them, such as `curl` and Python's `requests`, is recorded. Commands that ignore environment variables and non-HTTP traffic (such as an `nmap` scan) are not recorded. What is recorded is HTTP traffic to the target, and traffic to the LLM is not included (up to here this follows the source; that `curl` is recorded was confirmed on the real system).

## View the records

Open "Traffic" in the sidebar, and the recorded traffic from all tasks appears mixed together.

![The Traffic page. At the top right are the Recording mark and the proxy address, and the table holds one GET to acme-shop](../images/screen-traffic.png)

The mark at the top right is "Recording" with the proxy address while recording, and "Stopped" when it is not recording. The table's columns are time, host, method, URL, status code, content-type, and response length.

The controls above the table are as follows.

| Control | What it does |
|---|---|
| Select target… | Lists the hosts that have records, with packet counts. You can delete the records of several checked hosts together |
| host… | Narrows the table by a host name that you write |
| Search all | Searches across URL, method, type, and status code |
| All methods | Filters by method |
| Advanced filters | Filters by a keyword in the response body (3 characters or more), path, status code, and response length (minimum and maximum bytes) |
| Delete this target | Deletes all the records of hosts that contain the string written in "host…" |
| Purge all | Deletes all records regardless of the filter, and compacts the storage |

Press a row, and the detail opens from the right.

![The detail of a row. It has two tabs, Request and Response, and the Request tab shows the GET line, Host, User-Agent, Accept, and Proxy-Connection with line numbers](../images/screen-traffic-detail.png)

The request and response appear as raw HTTP, with line numbers. The icons at the top right switch line wrapping and copy the text. The `User-Agent: curl/7.88.1` and `Proxy-Connection: Keep-Alive` of this request are traces left by the worker's `curl` sending it through the proxy set in the environment variables.

Both "Purge all" and "Delete this target" show a confirmation dialog. When you press "Purge all", a notification such as "Purged N traffic entries, freed … of storage" tells you the number deleted and the space freed.

## Tie it to a finding

A record becomes evidence for a finding only when it is tied to it. There are two ways to tie it.

One is from the Traffic page. Select rows with the checkbox at the left end of the table and press "Link to finding" above the table, and a dialog for choosing a finding opens. The number you selected appears to its left, as "N traffic entries selected".

![The Link to vulnerability dialog. A search field and findings with numbers are listed, and at the bottom are Previous page, Next page, Cancel, and Confirm link](../images/screen-traffic-link.png)

Choose a finding and press "Confirm link", and a notification, "Linked 1 traffic items to vulnerability #12", appears.

The other is from a finding's detail page. Press "Link traffic" at the right of "Linked traffic", and a screen opens where you narrow the traffic by host, method, and keyword and can select several items. Your selections persist across pages.

Once the traffic is tied, it appears in "Linked traffic" on the detail page.

![The Linked traffic section. As the first Supporting evidence, a GET 200 exchange appears, with the buttons View raw, Edit description, up and down arrows, and Unlink](../images/screen-finding-linked-traffic.png)

For each exchange, you can attach a role (Role), a description, and an order. There are four roles.

| Role | When to use it |
|---|---|
| Baseline comparison | A baseline request and response without the problem. Something to compare against |
| Vulnerability proof | The request and response that show the problem |
| Supplementary verification | A request and response for an additional check |
| Supporting evidence | Support that fits none of the above. When you tie traffic from the Traffic page, it starts with this role |

With "Edit description", you write how that exchange supports the conclusion. With the up and down arrows, you line the exchanges up in the order that reproduces the problem. "View raw" opens the request and response as they were when tied, in raw form. "Unlink" removes the tie. The row in the findings list shows the number tied, as in "1 traffic evidence items".

When you tie traffic, the finding's evidence version goes up (in this example, `evidence_version` went from 0 to 1). If you tie traffic after a detailed report has been written, the report gets a mark saying it needs to be rewritten ([Reports: a report per finding](reports.md)).

You can also have the `reporter` tie traffic without relying on a person. If you turn on "Automatic Agent Traffic Binding" in "System settings", the agent that writes reports checks the existing traffic, ties what is related, and then writes. It is off by default, and token usage grows by the amount spent examining traffic.

## Tied evidence stays

Tied traffic is copied, as it was at that moment, to a storage place separate from the records. Even if you delete the records with "Purge all", the tied evidence does not disappear.

```console
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/traffic/all
{"deleted":1,"reclaimed":132280}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/exploration/findings/12/traffic \
    | jq -c '.bindings[0] | {role, url: .snapshot.url, method: .snapshot.method, status: .snapshot.status}'
{"role":"supporting","url":"http://acme-shop:8080/","method":"GET","status":200}
$ docker exec artex find /app/data/evidence -type f
/app/data/evidence/blobs/9f/9f9d58bdae5bf898994d4ed73560bb5829dd710357e87f425cab00ec33ea0eb3.bin
/app/data/evidence/blobs/e3/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.bin
```

The copies are placed in `data/evidence/blobs/`, in files named by the SHA-256 of their content. The second one is the SHA-256 of an empty body. This request had no body. If you choose the split format when exporting findings, the raw data of the tied traffic goes under `evidence/`.

## What to know

The records are saved in full, with nothing masked. Credentials contained in headers and bodies remain as they are (according to the source). The records are placed in `data/traffic/` and `data/evidence/`. The headers of traffic tied to a finding are also stored in PostgreSQL, in `traffic_evidence_snapshots` (`req_head` and `resp_head`). Treat all of these as data that contains secrets. The procedures for backup and handover are in [Data and backups](../ops/backup.md).

`data/traffic/_ca/` holds the recording CA's certificate and its private key (`mitmproxy-ca.pem`). Inside the container of the test environment, this key file had the permissions `-rw-r--r--`, readable by anyone. The source has no code that adds this CA to the OS trust store. It is passed through environment variables to the commands that workers start.

The recording proxy is set not to verify the target's certificate (`SslInsecure: true` in the source). This lets it record even when the target has a self-signed certificate, but it cannot notice if something along the route has been swapped.

Bodies larger than 256 KiB are saved in separate files outside the index, and at most 4 MiB per item goes into the index for body search (according to constants in the source). If you keep records for a long time, `data/traffic/` grows large. When you no longer need them, delete them with "Purge all".
