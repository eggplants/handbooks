# `tailscale nc` / `tailscale whois`: 接続と相手を調べる

## `tailscale nc`: `tailscaled` 経由で接続する

`tailscale nc <ホスト> <ポート>` は、標準入出力を、tailnet のノードのポートにつなぐ。`nc` と似ているが、通信が `tailscaled` を通るので、ノードが TUN を使わないユーザー空間モードで動いていても使える。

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

**標準入力が先に閉じると、`tailscale nc` は応答を受け取る前に終わる。** 上の例の `sleep 1` を外して `printf` だけを渡すと、応答が出ずに戻る。応答を待ちたいときは、入力を少し遅らせて閉じる。

`tailscale nc` の使いどころは OpenSSH の `ProxyCommand` である。`~/.ssh/config` に次のように書くと、`ssh` が tailnet の名前でつながる。

```text
# ~/.ssh/config に書く
Host *.example.com
    ProxyCommand tailscale nc %h %p
```

## `tailscale whois`: 相手を調べる

IP アドレスから、そのノードの持ち主と属性を調べるのが `tailscale whois` である。接続してきた相手が誰かを、ログの IP アドレスから確かめるのに使える。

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

## `tailscale whoami`: 自分を調べる

`tailscale whoami` は、このノード自身の名前と所有者を出す。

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
