# `--tun=userspace-networking`: root なしで動かす

共有のレンタルサーバー、権限を絞ったコンテナ、Kubernetes の Pod のように、仮想ネットワークインターフェース（TUN デバイス）を作れない環境がある。`tailscaled` には、TUN の代わりに、自前の TCP/IP の実装でパケットを扱う、ユーザー空間モードがある。

## 起動の仕方

`--tun=userspace-networking` を付けて起動する。ここでは、`NET_ADMIN` の権限も `/dev/net/tun` も持たない `box` のコンテナで動かす。SOCKS5 のサーバーを `localhost:1055` で待たせ、ソケットと状態を `/tmp/ts` に置く。

```console
$ tailscaled --tun=userspace-networking --socks5-server=localhost:1055 --statedir=/tmp/ts --socket=/tmp/ts/ts.sock &
$ tailscale --socket=/tmp/ts/ts.sock up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx --hostname box
$ tailscale --socket=/tmp/ts/ts.sock status
100.64.0.3  box     alice  linux  -  
100.64.0.1  laptop  alice  linux  -  
100.64.0.2  server  alice  linux  -  
```

ソケットが既定の場所にないので、`tailscale` の側にも `--socket` が要る。

## 通信は SOCKS5 か `tailscale nc` で行う

TUN がないので、OS のほかのプログラムからは、tailnet のアドレスへの通信が直接は届かない。`curl` のようなプログラムには SOCKS5 のプロキシとして `tailscaled` を指定する。

```console
$ curl -s -m 5 --proxy socks5h://localhost:1055 -o /dev/null -w "%{http_code}\n" http://server:3000/
200
```

名前の解決も `tailscaled` に任せるため、プロキシの指定は `socks5h://` にする。`socks5://` では、名前の解決をプログラムが行い、MagicDNS の名前が引けない。HTTP のプロキシが要るときは、`--outbound-http-proxy-listen` が使える。

ほかのプログラムが tailnet に出るには、SOCKS5 か HTTP のプロキシを使うか、`tailscale nc` で個別につなぐ。
