# `tailscale serve`: ポートを tailnet に公開する

手元の開発サーバーを、同僚や別の端末に見せたい。ルーターの設定も一時的な公開 URL も使わずに、tailnet のノードにだけ見せるのが `tailscale serve` である。

## ローカルのサービスを公開する

`server` の 3000 番で動く Web サーバーを、tailnet の 8000 番で公開する。`--bg` は、コマンドを終わらせたあとも公開を続ける指定で、`--http` は、公開するポートと HTTP を指定する。

```console
$ tailscale serve --bg --http=8000 3000
Available within your tailnet:

http://server.example.com:8000/
|-- proxy http://127.0.0.1:3000

Serve started and running in the background.
To disable the proxy, run: tailscale serve --http=8000 off
$ curl -s http://server:8000/
hello from server
```

別のノード `laptop` から、`server` の名前とポートで届いた。`tailscale serve status` で、いまの公開の一覧が見られる。

```console
$ tailscale serve status
http://server:8000 (tailnet only)
http://server.example.com:8000 (tailnet only)
|-- / proxy http://127.0.0.1:3000
```

## ディレクトリを公開する

引数にパスを渡すと、そのディレクトリのファイルを配る。

```console
$ tailscale serve --bg --http=8001 /home/alice/www
Available within your tailnet:

http://server.example.com:8001/
|-- path  /home/alice/www

Serve started and running in the background.
To disable the proxy, run: tailscale serve --http=8001 off
$ curl -s http://server:8001/
hello from server
```

## TCP のポートを転送する

HTTP 以外の通信は `--tcp` で、ポートごと転送する。

```console
$ tailscale serve --bg --tcp=2222 tcp://localhost:3000
Available within your tailnet:

|-- tcp://server.example.com:2222
|-- tcp://100.64.0.2:2222
|-- tcp://[fd7a:115c:a1e0::2]:2222
|--> tcp://localhost:3000

Serve started and running in the background.
To disable the proxy, run: tailscale serve --tcp=2222 off
```

## 公開をやめる

個別にやめるときは、同じ指定の末尾に `off` を付ける。全部やめるのは `tailscale serve reset` である。

```console
$ tailscale serve --http=8001 off
$ tailscale serve reset
$ tailscale serve status
No serve config
```

## HTTPS は `headscale` では使えない

`tailscale serve` の既定は HTTPS で、TLS 証明書をコントロールサーバーから取る。headscale は証明書を発行しないので、`--https` を使うと、機能を有効にできないというエラーになる。次の例では、クライアントが HTTPS で機能を問い合わせようとして、`hs` の 443 番に届かず失敗した。

```console
$ tailscale serve --bg --https=443 3000
error enabling https feature: error 500 Internal Server Error: Post "https://unused/machine/feature/query": all connection attempts failed (HTTP: TLS forced: no port 80 dialed, HTTPS: dial tcp 198.51.100.2:443: connect: connection refused): 
```

HTTPS が要るときは、`--http` で公開して、前段に別の TLS 終端を置く。インターネットに公開する `tailscale funnel` も、HTTPS を前提にしているので、headscale では使えない（[「`headscale` では動かない機能」](saas-only.md)）。
