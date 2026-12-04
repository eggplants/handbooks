# `tailscale nc` / `tailscale whois`: connect to a peer and identify it

## `tailscale nc`: connect through `tailscaled`

`tailscale nc <host> <port>` connects standard input and output to a port on a node in the tailnet. It resembles `nc`, but because the traffic goes through `tailscaled`, it works even when the node runs in userspace mode, which does not use TUN.

```console
$ (printf 'GET / HTTP/1.0\r\n\r\n'; sleep 1) | tailscale nc server 3000
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.13.5
Date: Fri, 04 Dec 2026 13:32:23 GMT
Content-type: text/html
Content-Length: 18
Last-Modified: Fri, 04 Dec 2026 13:32:21 GMT

hello from server
```

**If standard input closes first, `tailscale nc` exits before it receives the response.** If you remove `sleep 1` from the example above and pass only `printf`, it returns without printing a response. To wait for the response, delay closing the input a little.

A good use for `tailscale nc` is OpenSSH's `ProxyCommand`. If you write the following in `~/.ssh/config`, `ssh` connects by tailnet name.

```text
# Put this in ~/.ssh/config
Host *.example.com
    ProxyCommand tailscale nc %h %p
```

## `tailscale whois`: identify a peer

`tailscale whois` looks up the owner and attributes of a node from its IP address. You can use it to find out who connected to you, starting from an IP address in a log.

```console
$ tailscale whois 100.64.0.2
Machine:
  Name:          server.example.com
  ID:            2
  Addresses:     [100.64.0.2/32 fd7a:115c:a1e0::2/128]
User:
  Name:     alice
  ID:       1
```

## `tailscale whoami`: identify yourself

`tailscale whoami` prints the name and owner of this node itself.

```console
$ tailscale whoami
Machine:
  Name:          laptop.example.com
  ID:            1
  Addresses:     [100.64.0.1/32 fd7a:115c:a1e0::1/128]
User:
  Name:     alice
  ID:       1
Tailnet:
  Name:                hs
  MagicDNS Suffix:     example.com
```
