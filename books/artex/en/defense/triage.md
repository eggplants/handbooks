# The host triage script

A read-only script was run on a verification environment where ARTEX was running. Seven indicators came out. When the script was run while a worker was waiting for `curl`, even that worker's process was found, from its environment variables. Next, run on an environment without ARTEX, it found 0 indicators.

`detections/triage/artex_host_triage.py` checks, on a suspect host, whether ARTEX has run. It is for a person standing at the host with no SIEM and no network sensor. It runs on the Python 3 standard library alone, installs nothing, and writes nothing. The repository also has [Sigma and Suricata rules](rules.md) for a SIEM, but this script looks only at the state on the host.

## How to run it

On a host, you run the script as it is. In the verification environment, it was run inside a throwaway container that shares ARTEX's container's network and process spaces. It needs `ss` and Python 3, so the `forensics` image made in [What ARTEX leaves on a target](traces.md) was used.

| Argument | What it does |
|---|---|
| `--data-dir PATH` | ARTEX's data directory. It looks for the places where the recording CA, the index, and the bodies are kept (can be repeated) |
| `--log PATH`, `--log-dir PATH` | Log files and directories in which to look for the marker. A directory is scanned recursively, and `.gz`, `.bz2`, and `.xz` are decompressed. `.zst` and `.lz4` cannot be read, so a note says that their contents were not scanned |
| `--pg-dsn DSN` | The database connection. `ARTEX_PG_DSN` also works. If `psql` is present, it counts the tables |
| `--ports-from FILE` | Reads a saved list of listening sockets instead of `ss` and the like |
| `--proc-from FILE` | Reads a saved dump of process environment variables instead of `/proc` (for analyzing an image) |
| `--json` | Prints the result as JSON |
| `--exit-code` | Makes the exit code 1 if there is even one indicator. By default, it is always 0 |
| `--self-test` | Runs the built-in tests and exits |

## Run it on a running ARTEX

The script was run while workers were running. The evidence and caveat lines have been removed from the output.

```console
$ docker run --rm --net container:artex --pid container:artex \
    -v "$PWD/data:/app/data:ro" -v "$PWD/triage:/t:ro" forensics \
    python3 /t/artex_host_triage.py --data-dir /app/data | grep -vE 'grounded in|caveat:'
ARTEX host triage — read-only; findings are triage leads, not attribution.
Use only on a host you own or are authorized in writing to inspect.

7 indicator(s) fired:

  [HIGH  ] ARTEX recording-proxy loopback port is listening
           a process is listening on *:8788 (ARTEX --proxy default 127.0.0.1:8788)

  [HIGH  ] ARTEX recording-proxy env injection in a running process
           pid 96 (bash): HTTP_PROXY=http://127.0.0.1:8788 with SSL_CERT_FILE=/app/data/traffic/_ca/mitmproxy-ca-cert.pem — the worker proxyEnv signature (routes through a proxy and trusts a mitmproxy CA)

  [HIGH  ] ARTEX recording-proxy env injection in a running process
           pid 97 (sleep): HTTP_PROXY=http://127.0.0.1:8788 with SSL_CERT_FILE=/app/data/traffic/_ca/mitmproxy-ca-cert.pem — the worker proxyEnv signature (routes through a proxy and trusts a mitmproxy CA)

  [MEDIUM] ARTEX default admin-UI port is listening
           a process is listening on *:8787 (ARTEX --addr default :8787)

  [MEDIUM] ARTEX recording-proxy MITM CA certificate present
           found /app/data/traffic/_ca/mitmproxy-ca-cert.pem

  [MEDIUM] ARTEX recording-proxy traffic index store present
           found /app/data/traffic/_index/index.sqlite

  [LOW   ] ARTEX recording-proxy body blob store present
           found /app/data/traffic/_blobs/

Notes:
  - log-marker check skipped (no --log / --log-dir).
  - PostgreSQL schema check skipped (no --pg-dsn / ARTEX_PG_DSN). To check by hand, run this read-only query against the suspected store:
        psql <DSN> -c "SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name IN ('exploration_nodes', 'exploration_edges', 'exploration_anchors', 'assets', 'companies', 'activity', 'agent_prompts');"
        (a count at or near 7 of these tables together is the dual-graph tell; db/schema.sql)
```

The seven fall into three kinds.

| Kind | Indicator | Strength |
|---|---|---|
| Ports | Listening on port 8788 (the recording proxy) and port 8787 (the screen and the API) | HIGH for 8788, MEDIUM for 8787. Both can be changed by startup options |
| Process environment variables | The proxy variables and the variables that make a client trust the CA are in the same process (while "Traffic Capture" is on) | HIGH |
| Files | The CA certificate in `traffic/_ca/`, `_index/index.sqlite`, and `_blobs/` | MEDIUM and LOW |

The strongest is the process environment variables. When "Traffic Capture" in System settings is on (it is off by default), ARTEX passes the proxy variables (`HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`) and the variables that make clients trust the CA (`SSL_CERT_FILE`, `CURL_CA_BUNDLE`, and others) to the commands that a worker's `Bash` starts (according to the source). The variable names are written in the source, and only the values change with the settings (according to the script's README). Even if the executable's name or the ports are changed, this combination remains. It can be seen, though, only while a worker's tool is running. In the output above too, `bash` and `sleep` were processes in the wait before `curl`. While "Traffic Capture" is off, neither the recording-proxy variables nor the CA variables are passed (if a global proxy is set, only that proxy's variables are). An ARTEX configured not to use the recording proxy (such as `-proxy ''`) does not show this combination either. The script's own caveat says so, too.

## Look for the marker in the conversation records

If you pass a log directory to `--log-dir`, the script looks inside the files for the guard marker `【ARTEX 平台管控·非目标防御】`, `artex-enrich/1.0`, and `artex-selfupdate`. The marker that ARTEX leaves when it stops a tool call remains in the conversation records. When the verification environment's data `transcripts/` was passed, this was the result.

```console
$ docker run --rm -v "$PWD/data:/app/data:ro" -v "$PWD/triage:/t:ro" forensics \
    python3 /t/artex_host_triage.py --data-dir /app/data --log-dir /app/data/transcripts \
    | grep -E 'indicator\(s\)|^  \[' | sort | uniq -c
      1 14 indicator(s) fired:
     11   [HIGH  ] ARTEX platform-guard audit-log framing marker in log
      1   [LOW   ] ARTEX recording-proxy body blob store present
      1   [MEDIUM] ARTEX recording-proxy MITM CA certificate present
      1   [MEDIUM] ARTEX recording-proxy traffic index store present
```

The marker was found in 11 files. The port and process indicators did not appear in the same run because it was run without sharing the space of ARTEX's container. As the script's caveat says, the marker also appears in logs that merely quote the defense guide or ARTEX's source. Open the files that were found and check them by hand.

## An environment without ARTEX

Run on an environment without ARTEX, the script finds 0 indicators, and the script itself says that this is not evidence of safety.

```console
$ docker run --rm -v "$PWD/empty:/data:ro" -v "$PWD/triage:/t:ro" forensics \
    python3 /t/artex_host_triage.py --data-dir /data
ARTEX host triage — read-only; findings are triage leads, not attribution.
Use only on a host you own or are authorized in writing to inspect.

No ARTEX indicators fired in the checks that ran.
This is NOT a clean bill of health: an operator can rename the binary,
move the data directory, or change the ports. Absence is not safety.
```

The rest of the output says that the log check and the database check were skipped, the same as in the example above. With `--exit-code`, the script exits with 0 if there are no indicators and 1 if there are. It was 0 for the environment without ARTEX and 1 for the verification environment's data directory.

## Check the database

If you pass a connection to `--pg-dsn`, and `psql` is present, the script counts whether ARTEX's exploration-graph tables are all there. If `psql` is absent, the script prints the SQL to run by hand. When that SQL was run against the verification environment's database, 7 came back.

```console
$ docker exec pg psql -U artex -d artex -Atc "SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name IN ('exploration_nodes', 'exploration_edges', 'exploration_anchors', 'assets', 'companies', 'activity', 'agent_prompts');"
7
```

All seven tables being there is the mark of an ARTEX database. A database in which only one or two names overlap is not necessarily ARTEX's.

## Check by hand

On a host where you cannot place the script, check the ports with `ss` or `netstat`.

```console
$ ss -ltn | grep -E ':8787|:8788'
LISTEN 0      4096               *:8788             *:*          
LISTEN 0      4096               *:8787             *:*
```

This example was run inside ARTEX's container. It does not match an ARTEX whose listening settings were changed. Even when the result is empty, review the host's whole set of open ports and whether an administration screen is running.

## Receive it as JSON

With `--json`, an object comes back with `findings` (an array of indicators) and `notes` (an array of notes). Each element of `findings` has `check` (the name of the check), `severity`, `title`, `detail`, `source` (the source file it is based on), and `caveat` (a caution). For example, for the CA certificate indicator, `check` was `recording-proxy-ca`, `severity` was `medium`, and `source` was `traffic/traffic.go`. Use it when you pass the results to another system.

## What to know

- It is a read-only check that runs on the host. It installs nothing and writes nothing.
- The strongest clue is the worker processes' environment variables. But they can be seen only while "Traffic Capture" is on and a worker is running.
- The environment variables of other users' processes can be read only when the script runs as root. The number of processes that could not be read appears in a note.
- Even with 0 indicators, you cannot say the host is safe. The executable's name, the data directory, and the ports can be changed.
- The indicators found are clues and are not grounds for deciding that it is ARTEX. The same variables appear with MITM testing tools.
- A dump used with `--proc-from` contains the environment variables of every process. It can contain secrets, so handle it with care.
