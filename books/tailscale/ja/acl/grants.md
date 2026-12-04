# grants: 通信を許可する

開発者のラップトップから、サーバーの Web ポートだけに届いてほしい。管理用のポートまで開く必要はない。`grants` は、「誰から」「誰へ」「どのポートで」の三つ組を一つずつ書いて、通信を許す。

## 一つの規則の形

`grants` の一つの要素は `src`（送る側）、`dst`（受ける側）、`ip`（許すポートとプロトコル）からなる。

```json
{
  "grants": [
    {
      "src": ["alice@"],
      "dst": ["alice@"],
      "ip":  ["8080"]
    }
  ]
}
```

`src` と `dst` には、次のものを書ける。

| 書き方 | 指すもの |
|---|---|
| `alice@` | headscale のユーザー `alice` が所有するノードすべて |
| `group:dev` | `groups` で定義した、ユーザーの集まり |
| `tag:server` | そのタグが付いたノード（[「タグ: サーバーに役割をつける」](tags.md)） |
| `autogroup:member` | タグの付いていない、ユーザーが所有するノードすべて |
| `autogroup:self` | `dst` だけに書ける。`src` と同じユーザーのノード |
| `autogroup:internet` | `dst` だけに書ける。exit node を通って出るインターネット |
| `100.64.0.2` や `192.168.1.0/24` | 特定の IP アドレスと範囲 |
| `*` | すべて |

headscale のユーザー名を `src` や `dst` に書くときは、名前の末尾に `@` を付ける。`ip` は、ポート番号（`8080`）、範囲（`8000-8100`）、`*`（すべて）をリストで渡す。

## ポートを絞る

`server` の 8080 番と 9090 番で、それぞれ Web サーバーが動いているとする。8080 番だけを許すポリシーを書く。

```json
{
  "grants": [
    {
      "src": ["alice@"],
      "dst": ["alice@"],
      "ip":  ["8080"]
    }
  ]
}
```

```console
$ curl -s -m 3 -o /dev/null -w "8080: %{http_code}\n" http://server:8080/
8080: 200
$ curl -s -m 3 -o /dev/null -w "9090: %{http_code}\n" http://server:9090/
9090: 000
```

8080 番には届き、9090 番はタイムアウトした。**ポリシーが拒んだ通信は、接続を断られるのではなく、応答が返らない。** 相手のサービスが落ちているのか、ポリシーが止めているのかは、外から見て区別できない。

## 一方向の規則

`grants` は、`src` から `dst` への向きで書く。上の規則は `src` も `dst` も `alice@` なので、どの向きにも通る。送る側と受ける側が別のノードなら、逆向きは通らない。`laptop`（`100.64.0.1`）から `server`（`100.64.0.2`）への規則だけを書いて確かめる。

```json
{
  "grants": [
    {
      "src": ["100.64.0.1"],
      "dst": ["100.64.0.2"],
      "ip":  ["8080"]
    }
  ]
}
```

```console
$ curl -s -m 3 -o /dev/null -w "laptop から server: %{http_code}\n" http://server:8080/
laptop から server: 200
$ curl -s -m 3 -o /dev/null -w "server から laptop: %{http_code}\n" http://laptop:8080/
server から laptop: 000
```

## ユーザーをまとめる

`groups` に名前を付けて、ユーザーを束ねられる。

```json
{
  "groups": {
    "group:dev": ["alice@", "bob@"]
  },
  "grants": [
    {
      "src": ["group:dev"],
      "dst": ["tag:server"],
      "ip":  ["22", "8080"]
    }
  ]
}
```

## `acls` との関係

Tailscale には `grants` より前に、`acls` という書き方があった。headscale は両方を読める。Tailscale のドキュメントは、`acls` を古い書き方として、`grants` を勧めている。本書は `grants` で書く。
