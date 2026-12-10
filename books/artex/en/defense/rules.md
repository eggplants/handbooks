# Sigma and Suricata rules

`sigma check` answered 0 errors and 0 issues for the repository's Sigma rules. That confirms the format is correct. Whether the rules match ARTEX's actual traffic and records, however, is a separate question. This page treats the two separately.

```console
$ UV_EXCLUDE_NEWER=2026-12-03T00:00:00Z uv pip install "sigma-cli==3.1.0" pysigma-backend-splunk
$ sigma check detections/sigma/
=== Summary ===
Found 0 errors, 0 condition errors and 0 issues.
No rule errors found.
No condition errors found.
No validation issues found.
```

The output of `sigma check` is shown from its last five lines. Inside a throwaway container, pySigma 1.5.1 and `pysigma-backend-splunk` 2.1.0 were installed. `sigma-cli` was pinned to 3.1.0, which the repository's README takes as its baseline. PyPI also had 4.1.2 at that time, but it was not tried.

## What is in `detections/`

The repository's `detections/` holds what defenders use, grouped by kind.

| Place | Contents |
|---|---|
| `sigma/` | Five single rules: the User-Agent `artex-enrich/1.0`, the egress traffic of `artex-selfupdate`, the guard's marker, the recording CA's file, and hunting for destructive commands |
| `sigma/correlation/` | Four correlation rules. They refer to single rules by ID |
| `suricata/artex.rules` | Three network rules (sid 1000001 to 1000003) |
| `indicators/` | A list of indicators. The CSV has 7 rows, and there is a MISP event with the same content |
| `attack/` | An ATT&CK Navigator layer that collects the techniques the rules are tagged with |
| `triage/` | The host triage script ([The host triage script](triage.md)) |
| `tests/` | Regression tests that run on Docker alone. This book did not run them |

The `status` of every rule is `experimental`. The README also states that static strings can be changed, so not finding them is not evidence of safety.

## What was confirmed on a real system, rule by rule

The strings that the rules look at were searched for in the verification environment where ARTEX had run. What could be confirmed and what could not separated clearly.

| Rule | What it looks at | This book's observation |
|---|---|---|
| `artex_enrich_user_agent`, the correlation rules `enrich_scan_velocity` and `enrich_fanout`, Suricata sid 1000001 and 1000002 | The User-Agent `artex-enrich/1.0` | It was not sent in this version. The source has no code that calls it ([What ARTEX leaves on a target](traces.md)) |
| Suricata sid 1000003 | A User-Agent beginning with `norma/` | `norma/0.4` appeared in `WebFetch` traffic |
| `artex_guard_audit_framing`, the correlation rules `guard_block_burst` and `guard_marker_then_destructive` | The marker `【ARTEX 平台管控·非目标防御】` | It remained in 11 files of the conversation records (`data/transcripts/`) |
| `artex_recording_proxy_ca` | `mitmproxy-ca-cert.pem` under `_ca/` | `data/traffic/_ca/mitmproxy-ca-cert.pem` was actually there |
| `artex_selfupdate_egress` | The User-Agent `artex-selfupdate` | It is in the source. It was not observed as traffic |
| `destructive_command_hunting` | Commands such as `rm -rf` and `DROP DATABASE` | For general hunting; not specific to ARTEX |

In other words, rules that rely on `artex-enrich/1.0` are likely not to match this version of ARTEX. In other versions, the code that sends this string may be wired up. For that case there is no reason to drop the rules. But do not take their not matching as evidence that ARTEX has not come.

## Convert them

A Sigma rule cannot be searched as it is. You convert it into the search language of the product you use. A single rule can be converted from one file.

```console
$ sigma convert -t splunk --without-pipeline detections/sigma/artex_enrich_user_agent.yml
Parsing Sigma rules
"cs-user-agent"="artex-enrich/1.0"
```

A correlation rule refers to the single rules it is based on by ID. If you pass only the correlation file, it cannot resolve the references and fails. If you pass the whole directory, it can be converted.

```console
$ sigma convert -t splunk --without-pipeline detections/sigma/correlation/artex_enrich_fanout.yml
Parsing Sigma rules
Error: Error while converting: Rule '34adfa15-1696-4322-afc0-f69988e9cc1e' not found in rule collection
$ sigma convert -t splunk --without-pipeline detections/sigma/ | grep -B3 -A2 'dc("cs-host")'
"cs-user-agent"="artex-enrich/1.0"

| bin _time span=10m
| stats dc("cs-host") as value_count by _time "c-ip"

| search value_count >= 20
```

Correlation rules have thresholds and time spans. The values read from the output of converting the directory are listed below. The repository's README presents them as conservative initial values and recommends adjusting them to your environment's normal.

| Correlation rule | Grouped by | Span | Threshold |
|---|---|---|---|
| `enrich_scan_velocity` | The source `c-ip` | 5 minutes | 30 or more requests with `artex-enrich/1.0` |
| `enrich_fanout` | The source `c-ip` | 10 minutes | 20 or more distinct `cs-host` values |
| `guard_block_burst` | `host` | 10 minutes | 5 or more guard markers |
| `guard_marker_then_destructive` | `host` | 30 minutes | Both a guard marker and a destructive command |

`--without-pipeline` prints the rules' generic field names (`cs-user-agent`, `cs-host`, `CommandLine`) as they are. To fit the shape of your own logs, drop this option and choose the product's pipeline with `-p`.

### Differences by backend

According to the README, what can be converted differs by product.

| Backend | What can be converted |
|---|---|
| Splunk (`-t splunk`), Elasticsearch EQL (`-t eql`), Grafana Loki (`-t loki`) | All single and correlation rules |
| Elasticsearch Lucene (`-t lucene`), OpenSearch (`-t opensearch_lucene`), Microsoft's `kusto` | Only the five single rules. Write correlation on the product's side |

This book tried only Splunk. The other backends are as described in the README.

## Suricata rules

The network rules are in `suricata/artex.rules`. Three `alert http` rules look for the `artex-enrich/` User-Agent (two rules: its presence, and a high frequency, 30 within 300 seconds from the same source) and the `norma/` User-Agent (its presence). The comments at the top of the rules limit their scope.

- What can be seen is only plain HTTP, or traffic that a TLS-terminating proxy or WAF has decrypted and inspects. A User-Agent inside end-to-end encrypted traffic cannot be seen.
- The worker's other tools, such as `curl` and `nmap`, each use their own default User-Agent, so they have no ARTEX-specific mark. The rules are limited to these two User-Agent values.
- `artex-selfupdate` goes over HTTPS to GitHub, so it cannot be seen on the network. It is not in the rules.

This book did not run Suricata. That `norma/0.4` actually appears in `WebFetch` traffic was confirmed by packet observation.

## The list of indicators

`indicators/artex_indicators.csv` puts the distinctive marks that ARTEX emits into one table. Rows without a rule are checked on the host.

| Indicator | Value | Where to look | Rule |
|---|---|---|---|
| `artex-enrich/1.0` | An HTTP User-Agent | The target's side | Sigma and Suricata |
| `artex-selfupdate` | An HTTP User-Agent | Egress traffic | Sigma |
| The guard marker | `【ARTEX 平台管控·非目标防御】` | Audit and conversation records | Sigma |
| Port 8787 | The default listening port | Host | None (check with `ss` or similar) |
| `127.0.0.1:8788` | The default address of the recording proxy | Host | None (check with `ss` or similar) |
| `mitmproxy-ca-cert.pem` | The recording CA certificate file | Host | Sigma |
| `exploration_nodes` | A database table | Database | None (check with SQL) |

The MISP event has the same rows. The marks that have rules carry `to_ids`, and the host's ports and the table do not.

## What to know

- Validation of the Sigma format gave 0 errors and 0 issues. Whether the rules match is checked separately.
- Rules that rely on `artex-enrich/1.0` should not match this version's traffic, because that User-Agent did not reach the target. The rules were not run against real traffic.
- `norma/0.4`, the guard marker, and the recording CA's file were confirmed on the real system.
- Convert correlation rules together with the whole directory. Adjust the thresholds to your environment's normal.
- Every clue can be rewritten. Not finding one is not evidence of safety.
