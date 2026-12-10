# リバースプロキシの後ろに置く

Arcane を、社内の `https://arcane.example.com` で使えるようにしたい。Caddy や Nginx を前に置いて、証明書はそこで終わらせる。ブラウザーからは動く。ところが、Arcane の側から見ると、すべての接続が、プロキシからのものである。HTTPS で入ってきたのか、誰が入ってきたのかは、プロキシが付けるヘッダーを信じるかどうかで決まる。

![リバースプロキシの後ろの Arcane。ブラウザーは HTTPS でプロキシに入り、プロキシが X-Forwarded-For と X-Forwarded-Proto を付けて Arcane に渡す。Arcane は、接続元が ARCANE_TRUSTED_PROXIES の範囲に入るときだけ、そのヘッダーを信じる](../images/ops-proxy.svg)

## プロキシを置く

Caddy で、`https://localhost:8443` を、Arcane に渡す。証明書は、Caddy が自分で作る（`local_certs`）。

```text
{
	local_certs
	auto_https disable_redirects
}

https://localhost:8443 {
	reverse_proxy 10.89.77.2:3552
}
```

```console
$ curl -sk https://localhost:8443/api/health
{"$schema":"http://10.89.77.2:3552/api/api/schemas/HealthResponse.json","status":"UP"}
```

`10.89.77.2` は Arcane を動かしているホストのアドレスである。`-k` は Caddy の自己署名の証明書を信用するための指定である。画面も API もプロキシ越しに動く。画面の WebSocket がプロキシ越しにつながるかは、動かして確かめていない。

## 何も設定しないときの動き

プロキシ越しにログインして、返ってくるクッキーの名前を見る。

```console
$ curl -sk -i -X POST https://localhost:8443/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"Arcane-alice-2026"}' | grep -i '^set-cookie' | sed -E 's/^set-cookie: ([^=]+)=[^;]*/\1/'
token; Path=/; Max-Age=86459; HttpOnly; SameSite=Lax
token.1; Path=/; Max-Age=0; HttpOnly; SameSite=Lax
token.2; Path=/; Max-Age=0; HttpOnly; SameSite=Lax
token.3; Path=/; Max-Age=0; HttpOnly; SameSite=Lax
refresh; Path=/api/auth; Max-Age=604799; HttpOnly; SameSite=Strict
```

有効なクッキーは `token` と `refresh` の 2 つで、どちらにも `Secure` が付かない。`token.1` から `token.3` は `Max-Age=0` で、使わない分割用のクッキーを消すために返される（トークンが長いと、`token` を分けて入れる。ソースで確かめた）。Arcane は HTTPS で入ってきたと信じていない。接続は、プロキシが受けた HTTPS を解いたあとの、平文の HTTP として届くためである。

Arcane のログにも、警告が出る。

```console
$ docker logs arcane 2>&1 | grep -o 'X-Forwarded-For received from an untrusted peer[^"]*' | head -1
X-Forwarded-For received from an untrusted peer; clients behind this proxy share one rate-limit bucket. Set ARCANE_TRUSTED_PROXIES to the proxy's address range. peer=172.19.0.1:32878
```

ログは、プロキシの向こうの全員が 1 つのレート制限の枠を共有する、という意味である（日本語は意訳）。ログインのパスは接続元の IP アドレスごとに 1 分に 5 回までと決められている（[「API を直接呼ぶ」](../api/README.md)）。接続元がプロキシの 1 つに見えると、全員で 5 回である。プロキシの代わりに、`X-Forwarded-For` を自分で付けて、2 人のクライアントが枠を分けてもらえるかを確かめる。

```console
$ for i in 1 2 3 4 5 6 7; do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:3552/api/auth/login -H 'X-Forwarded-For: 203.0.113.1' -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'; done; echo
401 401 401 401 401 429 429
$ curl -s -o /dev/null -w '別のクライアント: %{http_code}\n' -X POST localhost:3552/api/auth/login -H 'X-Forwarded-For: 203.0.113.2' -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'
別のクライアント: 429
```

1 つ目のクライアントは 6 回目から 429 になる。`X-Forwarded-For` の値を変えた 2 つ目のクライアントも、同じ枠を使うので、429 になる。

## `ARCANE_TRUSTED_PROXIES` で信頼するプロキシを決める

`ARCANE_TRUSTED_PROXIES` に、プロキシのアドレスの範囲（CIDR）を、カンマで区切って渡す。Arcane はこの範囲から届いた接続の `X-Forwarded-For` と `X-Forwarded-Proto` を信じる。Docker のブリッジ（`172.16.0.0/12`）の中のプロキシを信頼する例を示す。

```yaml
    environment:
      - ARCANE_TRUSTED_PROXIES=172.16.0.0/12
```

```console
$ curl -sk -i -X POST https://localhost:8443/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"Arcane-alice-2026"}' | grep -i '^set-cookie' | sed -E 's/^set-cookie: ([^=]+)=[^;]*/\1/'
__Host-token; Path=/; Max-Age=86459; HttpOnly; Secure; SameSite=Lax
__Host-token.1; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax
__Host-token.2; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax
__Host-token.3; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax
__Secure-refresh; Path=/api/auth; Max-Age=604799; HttpOnly; Secure; SameSite=Strict
```

クッキーの名前が `__Host-token` と `__Secure-refresh` に変わり、`Secure` が付く。ブラウザーは `Secure` の付いたこれらのクッキーを、HTTPS のときだけ送る。Arcane が `X-Forwarded-Proto: https` を信じたためである。範囲に入っていないプロキシからの `X-Forwarded-Proto` は、無視される（ソースで確かめた）。

接続元の IP アドレスも `X-Forwarded-For` から読まれるようになる。プロキシの代わりに、ヘッダーを自分で付けて、レート制限の枠が分かれるかを確かめる。

```console
$ for i in 1 2 3 4 5 6 7; do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:3552/api/auth/login -H 'X-Forwarded-For: 203.0.113.1' -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'; done; echo
401 401 401 401 401 429 429
$ curl -s -o /dev/null -w '別のクライアント: %{http_code}\n' -X POST localhost:3552/api/auth/login -H 'X-Forwarded-For: 203.0.113.2' -H 'Content-Type: application/json' -d '{"username":"arcane","password":"wrong"}'
別のクライアント: 401
```

1 つ目のクライアントは 6 回目から 429 になる。一方、2 つ目のクライアントは別の枠を使えて、401（パスワードの間違い）が返る。この範囲に入る接続はプロキシを通らなくても信じられる。上の実験のとおり、`3552` に直接送った偽のヘッダーも通った。範囲はプロキシのアドレスだけに絞り、`3552` は外に公開しない。

プロキシが Arcane と同じホストにいるときは、`ARCANE_LISTEN=127.0.0.1` のように、ループバックの IP アドレスを渡す。`ARCANE_TRUSTED_PROXIES` が空なら、ループバックのプロキシ（`127.0.0.0/8` と `::1`）を自動で信頼する（ソースで確かめた）。`localhost` のようなホスト名では信頼しない。コンテナで動かすときにつながるかは、動かして確かめていない。

## HTTPS だけで使わせる

設定 `hstsEnabled`（システムの下の「認証」にある「HTTP Strict Transport Security」）を有効にすると、HTTPS で届いた応答に、`Strict-Transport-Security: max-age=31536000` が付く。ブラウザーはそのホスト名に、1 年のあいだ、HTTPS でしか接続しなくなる。有効にするのは、HTTPS で使えることを確かめたあとにする。

```console
$ echo '{"hstsEnabled": "true"}' > hsts.json
$ arcane-cli settings update --scope authentication --agent 0 -f hsts.json --yes

  ✓ Settings updated successfully
$ curl -skI https://localhost:8443/api/health | grep -i strict-transport
strict-transport-security: max-age=31536000
$ curl -sI localhost:3552/api/health | grep -ci strict-transport
0
```

HTTPS で入ってきた応答にだけヘッダーが付き、プロキシを通さない HTTP の応答には付かない。認証の設定なので、`--scope authentication` を付ける。

## プロキシに合わせて直す設定

- `ARCANE_APP_URL` はプロキシの外から見える URL（`https://arcane.example.com`）にする。エージェントの登録トークンに入り、OIDC のリダイレクト URI の組み立てでは最後の予備として使われる。上の `$schema` に内部のアドレスが出るのは、`ARCANE_APP_URL` を直していないためである
- プロキシには `Host` のヘッダーを書き換えさせない。Arcane は、`Origin` が `Host` とも `ARCANE_APP_URL` の origin とも一致しない、ブラウザーからの書き込みを、`Cross-origin request blocked` の 403 で断る（ソースで確かめた）。API キーや Bearer トークンを付けた呼び出しは、この確認の対象外である

## Arcane 自身で HTTPS を受ける

プロキシを置かずに、Arcane が自分で HTTPS を受けることもできる。`arcane-cli generate tls` で自己署名の証明書を作り、`ARCANE_TLS_ENABLED=true`、`ARCANE_TLS_CERT_FILE`、`ARCANE_TLS_KEY_FILE` を渡す。

```console
$ arcane-cli generate tls --out-dir ~/arcane-tls --host arcane.example.com
Generated Arcane TLS assets (ECDSA P-384)
Server cert: /home/alice/arcane-tls/server.crt
Server key: /home/alice/arcane-tls/server.key

Manager env
ARCANE_TLS_ENABLED=true
ARCANE_TLS_CERT_FILE=/home/alice/arcane-tls/server.crt
ARCANE_TLS_KEY_FILE=/home/alice/arcane-tls/server.key
$ openssl x509 -in ~/arcane-tls/server.crt -noout -subject -ext subjectAltName 2>&1 | head -4
subject=O=Arcane, CN=localhost
X509v3 Subject Alternative Name:
    DNS:arcane.example.com
```

`--host` を繰り返すと、複数のサーバー名を証明書に入れられる（ここでは 1 つしか試していない）。Arcane が実際に HTTPS を受ける設定は、動かして確かめていない。
