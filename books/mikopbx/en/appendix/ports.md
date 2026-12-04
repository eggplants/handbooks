# Ports used

When you configure the firewall and the router, you need to know which ports MikoPBX listens on and for what. All the numbers are defaults, and you can change them in [General settings: set PBX-wide defaults](../system/general-settings.md) or with environment variables.

## Ports that accept connections from outside

| Port | Protocol | Purpose | Open it to |
|---|---|---|---|
| 5060 | UDP, TCP | SIP. Connections with phones and providers | The network where the phones are, and the provider |
| 5061 | TCP | SIP over TLS | Phones that use TLS |
| 10000 to 10800 | UDP | RTP. The audio of calls | The same parties as SIP |
| 80 | TCP | The web interface and the REST API (HTTP) | Administrators |
| 443 | TCP | The web interface and the REST API (HTTPS) | Administrators, and systems that call the API |
| 22 | TCP | SSH | Administrators. Under Docker, `docker exec` is enough, so you can leave it closed |
| 5038 | TCP | AMI | Systems that integrate through AMI |
| 8088 | TCP | AJAM and ARI (HTTP) | Systems that integrate through ARI |
| 8089 | TCP | AJAM and ARI (HTTPS), and WebRTC phones | Same as above |
| 4569 | UDP | IAX2 | The PBXs of parties connected over IAX2 |

In most cases, the only things you need to open to the Internet are SIP and RTP. And if there are no phones outside the company and MikoPBX registers with the provider, you can often avoid opening even those. Avoid opening the web interface, SSH, and AMI to the Internet without limiting the sources.

## Ports used only inside the container

The following ports listen on `127.0.0.1` and cannot be reached from outside. With the host-network configuration, check that their numbers do not collide with other programs on the host.

| Port | Purpose |
|---|---|
| 6379 | Redis |
| 4229 | Beanstalkd |
| 4223, 8223 | NATS |
| 53 | The DNS cache inside the container |

## Check which ports are listening

You can check the ports that are actually listening with `ss` inside the container.

```console
$ docker exec mikopbx sh -c "ss -ltnu | awk 'NR>1{print \$1, \$5}' | sort -u"
tcp 0.0.0.0:22
tcp 0.0.0.0:443
tcp 0.0.0.0:5038
tcp 0.0.0.0:5060
tcp 0.0.0.0:5061
tcp 0.0.0.0:80
tcp 0.0.0.0:8088
tcp 0.0.0.0:8089
tcp 127.0.0.1:4223
tcp 127.0.0.1:4229
tcp 127.0.0.1:53
tcp 127.0.0.1:6379
tcp 127.0.0.1:8223
tcp [::1]:53
tcp [::]:22
udp 0.0.0.0:43620
udp 0.0.0.0:4569
udp 0.0.0.0:5060
udp 127.0.0.1:53
udp [::1]:53
udp [::]:41537
```

RTP ports are open only during calls. The UDP ports in the 40000s in the list are temporary ports that change from time to time.
