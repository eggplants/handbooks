# `kubectl exec` / `kubectl port-forward`: 動いている Pod に入る

ログと状態を見ても原因が分からないとき、コンテナの中で、設定ファイルを読み、コマンドを実行したくなる。あるいはクラスターの中だけで届く Pod に、手元のブラウザーや `curl` から接続したい。

## `kubectl exec`: コンテナの中でコマンドを実行する

`kubectl exec Pod名 -- コマンド` で、コンテナの中でコマンドを実行して、出力を受け取る。`--` から後ろがコンテナの中で動く。

```console
$ kubectl create deployment web --image=nginx:1.29
deployment.apps/web created
$ kubectl exec deployment/web -- nginx -v
nginx version: nginx/1.29.8
$ kubectl exec deployment/web -- cat /etc/nginx/conf.d/default.conf | head -n 8
server {
    listen       80;
    listen  [::]:80;
    server_name  localhost;

    #access_log  /var/log/nginx/host.access.log  main;

    location / {
```

`deployment/web` のように、Deployment を指定すると、その Pod のどれか 1 つが選ばれる。複数のコンテナがある Pod は、`-c` でコンテナを選ぶ。

シェルに入るには、`-i`（標準入力をつなぐ）と `-t`（端末を割り当てる）を付けて、シェルを起動する。

```console
$ kubectl exec -it deployment/web -- sh
```

シェルのプロンプトが出て、コンテナの中で、続けてコマンドを入力できる。`exit` で、シェルから出る。コンテナ自身のファイルシステムへの変更は、コンテナが再起動すると元に戻る（ボリュームのファイルは残る）。調べるためだけに使い、設定の変更はマニフェストで行う。

## `kubectl cp`: ファイルを出し入れする

`kubectl cp` は、Pod とローカルのあいだで、ファイルをコピーする。Pod 側のパスは `Pod名:パス` の形で書く。コンテナの中に、`tar` が要る。

```console
$ kubectl cp web-689b9bdbdd-cgqlx:/etc/nginx/nginx.conf ./nginx.conf
tar: Removing leading `/' from member names
$ head -n 4 nginx.conf

user  nginx;
worker_processes  auto;
```

`kubectl cp` は、`kubectl exec` と違い、`deployment/web` のような Deployment の指定を受け付けない。Pod の名前を調べて指定する。

## `kubectl port-forward`: ローカルのポートを Pod に転送する

`kubectl port-forward` は、手元のポートに届いた通信を、Pod のポートに転送する。Service や Ingress を作らずに、Pod に届けられるので、開発や調査に便利である。`ローカルのポート:Pod のポート` の形で書く。

```console
$ kubectl port-forward deployment/web 8888:80
Forwarding from 127.0.0.1:8888 -> 80
Forwarding from [::1]:8888 -> 80
$ curl -sI http://localhost:8888
HTTP/1.1 200 OK
Server: nginx/1.29.8
Date: Mon, 07 Dec 2026 01:30:03 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Tue, 07 Apr 2026 11:37:12 GMT
Connection: keep-alive
ETag: "69d4ec68-380"
Accept-Ranges: bytes
```

`kubectl port-forward` は、起動したままのコマンドで、止めるまで転送を続ける。別の端末から、手元のポートに接続すると、Pod の nginx に届く。Ctrl+C で止める。`pod/Pod名` と `service/Service名` も指定できるが、`service/` を指定しても、転送先は Service の届け先の Pod の 1 つに決まり、負荷分散はされない。

転送の受け口は既定では手元のマシン（`127.0.0.1` と `::1`）だけである。ほかのマシンからも受けるには、`--address 0.0.0.0` を付ける。

## `kubectl proxy`: kubeconfig の権限で API を呼ぶ

`kubectl proxy` は、手元のポートで、API サーバーへのプロキシを起動する。`kubectl` の認証情報がプロキシで付くので、`curl` では、認証の指定なしに API を呼べる。

```console
$ kubectl proxy --port=8001
Starting to serve on 127.0.0.1:8001
$ curl -s http://localhost:8001/version | head -n 4
{
  "major": "1",
  "minor": "37",
  "emulationMajor": "1",
```

プロキシは手元のマシンの誰でも使えるので、共有のマシンで使うときは注意する。
