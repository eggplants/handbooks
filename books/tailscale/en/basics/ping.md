# `tailscale ping`: check the connection path

When a connection fails, the first thing you want to know is whether the cause is the path or the service on the other end. `tailscale ping` is separate from the OS `ping`: it checks at the Tailscale layer whether you can reach the peer.

```console
$ tailscale ping server
pong from server (100.64.0.2) via 198.51.100.20:60176 in 0s
```

What follows `via` in the reply line is the connection path. If it shows an IP address and port, you are connected to the peer directly. The two nodes in this example are on the same Docker network, so they connected directly from the start.

Two nodes with NAT between them are a different story. Right after communication starts, the first few exchanges go through DERP while NAT traversal looks for a direct path, and once it finds one, the traffic switches over. When the path is DERP, the name of the relaying server appears, as in `via DERP(tok)`. By default, `tailscale ping` keeps going until a direct path is established or it has sent 10 pings.

## Changing the count and the type

`-c` is the number of pings to send, and `0` means keep going until you stop it. With `--until-direct=false`, it continues after the direct path is settled. Add `--icmp` to check at the ICMP level, as the OS `ping` does, or `--tsmp` to check using Tailscale's own messages only.

```console
$ tailscale ping -c 2 --until-direct=false server
pong from server (100.64.0.2) via 198.51.100.20:60176 in 0s
pong from server (100.64.0.2) via 198.51.100.20:60176 in 0s
$ tailscale ping -c 1 --tsmp server
pong from server (100.64.0.2, 46590) via TSMP in 10ms
```

**If `tailscale ping` succeeds but the OS `ping` does not, suspect the firewall on the other end.** `tailscale ping` does not feed packets into the network stack of the OS at either end, so the OS firewall cannot block it.

## Checking connection quality

`tailscale netcheck` reports on the network a device is on. It uses STUN to find your outward-facing IP address and measures the latency to each DERP server. The results vary a great deal from network to network.

```console
$ tailscale netcheck

Report:
	* Time: 2026-12-04 13:29:25.058290136Z
	* UDP: true
	* IPv4: yes, 203.0.113.7:21675
	* IPv6: no, but OS has support
	* MappingVariesByDestIP: false
	* PortMapping: 
	* CaptivePortal: false
	* Nearest DERP: Tokyo
	* DERP latency:
		- tok: 8.5ms   (Tokyo)
		- hkg: 61.1ms  (Hong Kong)
		- sin: 89ms    (Singapore)
		- syd: 116.1ms (Sydney)
		- lax: 123.8ms (Los Angeles)
		- sfo: 125.3ms (San Francisco)
		- sea: 144.3ms (Seattle)
		- den: 144.4ms (Denver)
		- dfw: 151.7ms (Dallas)
		- bom: 152.8ms (Mumbai)
		- ord: 154.3ms (Chicago)
		- tor: 169.4ms (Toronto)
		- nyc: 172.3ms (New York City)
		- mia: 181.6ms (Miami)
		- iad: 195.7ms (Ashburn)
		- lhr: 243.9ms (London)
		- par: 246.9ms (Paris)
		- ams: 249.5ms (Amsterdam)
		- fra: 253.5ms (Frankfurt)
		- mad: 268ms   (Madrid)
		- waw: 268.7ms (Warsaw)
		- nue: 274.6ms (Nuremberg)
		- hel: 285.3ms (Helsinki)
		- dbi: 336.3ms (Dubai)
		- jnb: 374.5ms (Johannesburg)
		- nai: 379.5ms (Nairobi)
		- sao: 379.6ms (São Paulo)
```
