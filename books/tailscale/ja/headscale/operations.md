# 運用: バックアップ、API、アップグレード

headscale が止まると、新しいノードは参加できず、設定の変更も届かなくなる。運用で備えるのは、データを失わないこと、状態を調べられること、バージョンを安全に上げることである。

## 動いているかを確かめる

`headscale health` は、サーバーが応答するかを調べる。HTTP の `/health` でも同じ確認ができる。

```console
$ headscale health
$ curl -s http://127.0.0.1:8080/health
{"status":"pass"}
```

`/version` は、サーバーのバージョンを返す。

```console
$ curl -s http://127.0.0.1:8080/version
{"version":"v0.29.8","commit":"5aeae67c551d681f79e14be45eddac093c604de8","buildTime":"2026-11-26T15:59:10Z","go":{"version":"go1.27.4","os":"linux","arch":"amd64"},"dirty":false}
```

## ログとメトリクス

ログの詳しさは `log.level` で決まる。調べたいときは、`debug` か `trace` にする。データベースへの問い合わせを見たいときは、さらに `database.debug` を有効にする。

`metrics_listen_addr`（既定は `127.0.0.1:9090`）には、メトリクスとデバッグの画面がある。接続中のノード、有効なポリシー、DERP マップなどが見られる。**インターネットに公開してはならない。** 使わないときは、`metrics_listen_addr` を `null` にして無効にする。

```console
$ curl -s http://127.0.0.1:9090/metrics | head -4
# HELP go_gc_duration_seconds A summary of the wall-time pause (stop-the-world) duration in garbage collection cycles.
# TYPE go_gc_duration_seconds summary
go_gc_duration_seconds{quantile="0"} 2.3615e-05
go_gc_duration_seconds{quantile="0.25"} 2.7844e-05
```

## API キーと REST API

管理用の HTTP API と gRPC は、API キーで認証する。

```console
$ headscale apikeys create --expiration 90d
hskey-api-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale apikeys list
ID | Prefix                     | Expiration          | Created            
1  | hskey-api-xxxxxxxxxxxxxxxxxxxxxxxx*** | 2027-03-04 13:35:23 | 2026-12-04 13:35:23
```

キーは、作ったときにだけ全体が見える。失くしたら、失効させて作り直す（`headscale apikeys expire --prefix <接頭辞>`）。REST API は `/api/v1` にあり、キーを `Authorization: Bearer` で渡す。

```console
$ curl -s -H "Authorization: Bearer hskey-api-xxxxxxxxxxxxxxxxxxxxxxxx" http://127.0.0.1:8080/api/v1/user
{"users":[{"id":"1", "name":"alice", "createdAt":"2026-12-04T13:35:12.962971030Z", "displayName":"", "email":"", "providerId":"", "provider":"", "profilePicUrl":""}]}
```

`/swagger` に、API の定義が出る。gRPC（既定は 50443 番）で、別のマシンから `headscale` コマンドを操作するには、TLS で暗号化した接続と、API キーが要る。

## バックアップ

headscale の状態は設定ファイルと、データのディレクトリ（鍵、ポリシー、SQLite のデータベース）にある。標準の導入なら、次の二つのディレクトリを、コピーすれば足りる。

```console
$ TIMESTAMP=$(date +%Y%m%d%H%M%S)
$ cp -aR /etc/headscale /etc/headscale.backup-$TIMESTAMP
$ cp -aR /var/lib/headscale /var/lib/headscale.backup-$TIMESTAMP
```

PostgreSQL を使っているなら、PostgreSQL の手順でデータベースを退避する。

## アップグレード

バージョンを上げるたびに、データベースの移行が走る。**必ず一つずつ、安定版を順に上げる。** 0.27 から 0.29 へ、0.28 を飛ばして上げてはならない。更新は次の順で進める。

1. 新しいバージョンのリリースノートを読む。破壊的な変更がバージョン固有の手順とともに載っている
2. headscale を止める
3. バックアップを取る
4. 同じ導入方法で、新しいバージョンに入れ替える
5. 設定ファイルを、新しいバージョンの `config-example.yaml` と比べて更新する
6. headscale を起動する

クライアントのバージョンにも、下限がある。起動時のログに、`Clients with a lower minimum version will be rejected` というメッセージと、受け付ける最小のバージョン（`minimum_version`）が出る。それより古いクライアントは拒まれる。
