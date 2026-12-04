# Network interfaces: set addresses and NAT

The phone can register, and it rings. But when someone answers, neither side can hear the other. This symptom, the most common one with SIP phones, is usually caused by NAT.

## Why the audio stops arriving

When a call starts, MikoPBX tells the other side over SIP, "send the audio to this port at this address". If MikoPBX is behind a router and believes its own address is an internal one such as `192.168.1.10`, it gives that address to the party on the far side of the Internet as well. That party cannot send audio there.

![When MikoPBX is behind a router, it has to tell outside parties the router's outside address, not the inside one](../images/nat.svg)

The SIP connection itself works, because the replies from the other side come back along the same path. That is why a call can be placed and only the audio fails to arrive. The remedy is to tell MikoPBX the router's outside address and have it give that address to outside parties.

## Tell it the outside address

Open "Network interfaces" in the menu and turn on "This PBX is located behind a NAT router" under "Network topology".

![The network settings screen. The router's outside address is set under "Network topology" at the bottom](../images/screen-network-nat.png)

| Item | Contents |
|---|---|
| External IP address of your router | The IP address on the outside of the router. With "Find external IP", you can look up the address as seen from outside and enter it |
| Update external IP address on every reboot | On a line whose outside address changes, MikoPBX looks it up again at every startup |
| External hostname of your router | A host name that points to the outside address. If given, it takes priority over the IP address |
| SIP port number redirected to internal 5060 PBX | The port on the outside of the router that receives SIP. Leave it at 5060 if it is the same as inside |

When you save, the outside address is written into the generated `pjsip.conf`. With `203.0.113.10` set as the external IP address, it looks like this.

```console
$ docker exec mikopbx grep -m6 'local_net\|external_' /etc/asterisk/pjsip.conf
local_net=127.0.0.1/32
local_net=::1/128
local_net=172.17.0.0/16
external_media_address=203.0.113.10
external_signaling_address=203.0.113.10
external_signaling_port=5060
```

`local_net` is the network treated as inside, and parties within it are given the internal address as it is. All other parties are given the address on the lines that begin with `external_`. Calls with phones inside the company are not affected by this setting.

## Forward ports on the router

Telling MikoPBX the outside address does not by itself make traffic from outside reach MikoPBX. On the router, forward the following ports to the address of MikoPBX.

| Purpose | Ports |
|---|---|
| SIP | UDP and TCP port 5060. If you use TLS, TCP port 5061 |
| RTP (audio) | UDP ports 10000 to 10800 |

In an environment such as a cloud virtual machine, where the outside address is mapped directly to the inside address, you do not need to set up forwarding. Even then, you still need to tell MikoPBX the outside address.

If MikoPBX registers with the outside-line provider ("Outgoing registration") and you do not connect phones outside the company, calls often work without port forwarding. This is because traffic from MikoPBX opens a path in the router, and the other side replies through it.

## What you can change under Docker

When you run under Docker, Docker decides the IP address, subnet, and gateway. The screen shows "Network settings are managed by Docker runtime. Only DNS servers can be configured." and the address fields do not appear. What you set on this screen is the DNS servers and the "Network topology" described above.

You can make the same settings with environment variables. `ENABLE_USE_NAT=1` corresponds to "This PBX is located behind a NAT router", `EXTERNAL_SIP_IP_ADDR` to the external IP address, and `EXTERNAL_SIP_HOST_NAME` to the external hostname.
