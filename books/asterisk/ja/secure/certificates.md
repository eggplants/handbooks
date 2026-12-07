# `ast_tls_cert`: 証明書を作る

TLS で待ち受けるには、サーバー証明書と秘密鍵が要る。電話機は証明書を見て、つなぎ先が本物の Asterisk であることを確かめる。まず試すだけなら、自分で CA（認証局）を作って自己署名の証明書を発行すればよい。Asterisk のソースの `contrib/scripts/ast_tls_cert` がこれを一度に行う。

## CA とサーバー証明書を作る

```console
$ mkdir -p /etc/asterisk/keys
$ cd /usr/src/asterisk-24.0.0
$ contrib/scripts/ast_tls_cert -C pbx.example.com -O "Acme" -d /etc/asterisk/keys -e

No config file specified, creating '/etc/asterisk/keys/tmp.cfg'
You can use this config file to create additional certs without
re-entering the information for the fields in the certificate
Creating CA key /etc/asterisk/keys/ca.key
Creating CA certificate /etc/asterisk/keys/ca.crt
Creating certificate /etc/asterisk/keys/asterisk.key
Creating signing request /etc/asterisk/keys/asterisk.csr
Creating certificate /etc/asterisk/keys/asterisk.crt
Combining key and crt into /etc/asterisk/keys/asterisk.pem
Certificate request self-signature ok
subject=CN=pbx.example.com, O=Acme
$ ls -l /etc/asterisk/keys
total 32
-rw------- 1 root root 1472 Dec  7 12:49 asterisk.crt
-rw------- 1 root root  920 Dec  7 12:49 asterisk.csr
-rw------- 1 root root 1708 Dec  7 12:49 asterisk.key
-rw------- 1 root root 3180 Dec  7 12:49 asterisk.pem
-rw------- 1 root root  150 Dec  7 12:49 ca.cfg
-rw------- 1 root root 1805 Dec  7 12:49 ca.crt
-rw------- 1 root root 3272 Dec  7 12:49 ca.key
-rw------- 1 root root  115 Dec  7 12:49 tmp.cfg
```

| オプション | 内容 |
|---|---|
| `-C` | 証明書の Common Name。電話機がつなぐ先のホスト名（または IP アドレス）にする。電話機は、つなぐ先の名前と、証明書の名前が一致するかを調べる |
| `-O` | 組織名。情報として入る |
| `-d` | 出力先のディレクトリ |
| `-e` | CA の秘密鍵を暗号化しない。付けなければ、3DES で暗号化するためのパスフレーズを対話で尋ねられる |
| `-v` | 有効期間（日数）。既定は 365 日 |

できたファイルは次のとおりである。

| ファイル | 内容 |
|---|---|
| `ca.crt`、`ca.key` | CA の証明書と秘密鍵。`ca.crt` は電話機に配って信頼させる。`ca.key` は、ほかの人に渡さない |
| `asterisk.crt`、`asterisk.key` | Asterisk のサーバー証明書と秘密鍵。`pjsip.conf` の `cert_file`、`priv_key_file` に使う |
| `asterisk.pem` | `asterisk.crt` と `asterisk.key` を連結したファイル。`chan_pjsip` は使わない |
| `asterisk.csr`、`ca.cfg`、`tmp.cfg` | 作る途中の署名要求と設定ファイル |

証明書は 365 日で期限が切れる。期限の内容は次で確かめられる。

```console
$ openssl x509 -in /etc/asterisk/keys/asterisk.crt -noout -subject -issuer -dates
subject=CN=pbx.example.com, O=Acme
issuer=CN=Asterisk Private CA, O=Acme
notBefore=Dec  7 03:49:01 2026 GMT
notAfter=Dec  7 03:49:01 2027 GMT
```

## 検証が通らないとき

作った証明書を、CA の証明書で検証してみる。

```console
$ openssl verify -CAfile /etc/asterisk/keys/ca.crt /etc/asterisk/keys/asterisk.crt
CN=Asterisk Private CA, O=Acme
error 79 at 1 depth lookup: invalid CA certificate
error /etc/asterisk/keys/asterisk.crt: verification failed
```

**このビルドの OpenSSL 3.5 では、`ast_tls_cert` が作った証明書の検証が失敗する。** `invalid CA certificate` は、CA の証明書が CA であることを示す拡張（`basicConstraints=CA:TRUE`）を持たないことを意味する。`ast_tls_cert` は、その設定を設定ファイルの `[ext]` に書いているが、`openssl req` に渡していない。電話機の TLS の実装がこの拡張を厳密に調べると、Asterisk につながらない。本書の検証に使った電話機（baresip）は、サーバー証明書の検証を無効にして動かしたので、この失敗には当たらなかった。検証を有効にする電話機では、次の方法で CA を作る。

## CA を OpenSSL で作る

CA の証明書は `openssl` コマンドで作り、サーバー証明書の発行だけを `ast_tls_cert` に任せる。`-c` と `-k` に既存の CA の証明書と秘密鍵を渡す。

```console
$ rm -f /etc/asterisk/keys/*
$ cd /etc/asterisk/keys
$ openssl req -x509 -newkey rsa:4096 -nodes -keyout ca.key -out ca.crt -days 365 -subj "/CN=Acme Private CA/O=Acme" -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" 2>/dev/null
$ /usr/src/asterisk-24.0.0/contrib/scripts/ast_tls_cert -C pbx.example.com -O Acme -c ca.crt -k ca.key -d /etc/asterisk/keys

No config file specified, creating '/etc/asterisk/keys/tmp.cfg'
You can use this config file to create additional certs without
re-entering the information for the fields in the certificate
Creating certificate /etc/asterisk/keys/asterisk.key
Creating signing request /etc/asterisk/keys/asterisk.csr
Creating certificate /etc/asterisk/keys/asterisk.crt
Combining key and crt into /etc/asterisk/keys/asterisk.pem
Certificate request self-signature ok
subject=CN=pbx.example.com, O=Acme
$ openssl verify -verify_hostname pbx.example.com -CAfile ca.crt asterisk.crt
asterisk.crt: OK
```

今度は検証が通る。電話機にはこの `ca.crt` を配って信頼させる。

## 公開された CA の証明書を使う

自分の CA の証明書は、電話機ごとに `ca.crt` を取り込む手間がかかり、365 日ごとに作り直しになる。インターネットから接続を受ける PBX では、Let's Encrypt のような公開された CA に、ドメイン名の証明書を発行してもらうほうが運用しやすい。電話機は OS や機器に最初から入っている CA の証明書で、検証を通せる。発行された証明書と秘密鍵は、ここで作ったファイルと同じように `pjsip.conf` に指定する。
