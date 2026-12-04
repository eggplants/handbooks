# `--tun=userspace-networking`: run without root

Some environments cannot create a virtual network interface (a TUN device): a shared rental server, a container with restricted privileges, or a Kubernetes Pod. For them, `tailscaled` has a userspace mode that handles packets with its own TCP/IP implementation instead of TUN.

## Starting it

Start it with `--tun=userspace-networking`. Here it runs in a container called `box`, which has neither the `NET_ADMIN` capability nor `/dev/net/tun`. A SOCKS5 server listens on `localhost:1055`, and the socket and state go in `/tmp/ts`.

```console
$ tailscaled --tun=userspace-networking --socks5-server=localhost:1055 --statedir=/tmp/ts --socket=/tmp/ts/ts.sock &
$ tailscale --socket=/tmp/ts/ts.sock up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx --hostname box
$ tailscale --socket=/tmp/ts/ts.sock status
100.64.0.3  box     alice  linux  -  
100.64.0.1  laptop  alice  linux  -  
100.64.0.2  server  alice  linux  -  
```

Because the socket is not in the default location, `tailscale` needs `--socket` too.

## Use SOCKS5 or `tailscale nc` for traffic

Without TUN, other programs on the OS cannot send traffic directly to tailnet addresses. For a program such as `curl`, specify `tailscaled` as a SOCKS5 proxy.

```console
$ curl -s -m 5 --proxy socks5h://localhost:1055 -o /dev/null -w "%{http_code}\n" http://server:3000/
200
```

To leave name resolution to `tailscaled` as well, use `socks5h://` for the proxy. With `socks5://`, the program resolves names itself and cannot look up MagicDNS names. If you need an HTTP proxy, you can use `--outbound-http-proxy-listen`.

For other programs to reach the tailnet, use the SOCKS5 or HTTP proxy, or connect individually with `tailscale nc`.
