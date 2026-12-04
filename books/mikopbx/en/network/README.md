# Network and Firewall

A PBX that is put on the Internet is targeted almost immediately. An attacker who obtains the password of an extension impersonates that extension, places international calls, and makes the owner pay the charges. For that reason, a server that has its SIP port open receives a constant stream of connections that try passwords by brute force.

MikoPBX defends in three layers.

| Layer | Screen | Role |
|---|---|---|
| Source restriction | Network firewall | Decides, for each source subnet, which services are available |
| Brute-force blocking | Intrusion protection | Blocks addresses that keep failing authentication, for a set time |
| Authentication | Extensions, General settings | The passwords of extensions and of the web interface |

The firewall and intrusion protection base their decisions on the source IP address. Here lies a pitfall when you run MikoPBX under Docker.

![On a bridge network, every connection to the web interface appears to come from the Docker gateway; on the host network, the real source is visible](../images/docker-network.svg)

If you attach the container to a Docker bridge network and publish ports with `-p`, connections to the web interface pass through Docker's relay. From MikoPBX's point of view, the source is the Docker gateway (for example `172.17.0.1`) no matter where the connection comes from. Because it cannot tell the sources apart, the firewall and intrusion protection do not work for the web interface.

MikoPBX detects this state and shows the warning "Docker bridge: external firewall enforcement required" on the "Network firewall" screen. There are two remedies.

- Attach the container to the host network (`network_mode: host`). MikoPBX then sees the real source. The `compose.yaml` in [Installing MikoPBX](../intro/install.md) uses this configuration.
- Keep using the bridge network, extract the blocking decisions from MikoPBX, and apply them to the host's firewall. "Create bouncer API token" in the warning is the entry point for this.

For a host that runs only the PBX, the former is simpler and more reliable. The examples in Part 2 of this book were run on a bridge network, so the screens show this warning.
