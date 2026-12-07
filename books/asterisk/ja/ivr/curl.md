# `CURL()` で外部のサービスを呼ぶ

口座番号を入力させ、残高を、社内の Web サービスに問い合わせて、読み上げたい。`CURL()` は、HTTP でページを取ってくる関数で、結果をダイヤルプランの値として使える。

## 社内の Web サービス

次の小さな Web サービス（Python の標準ライブラリだけで書いた）を、PBX と同じマシンの 8088 番ポートで動かす。口座番号を渡すと、名前と残高を JSON で返し、番号がなければ 404 を返す。

```python
# /usr/local/bin/ivr-web.py
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

ACCOUNTS = {"1234": {"name": "Acme", "balance": 1200},
            "5678": {"name": "Example", "balance": 350}}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        acct = ACCOUNTS.get(q.get("id", [""])[0])
        body = json.dumps(acct if acct else {"error": "not found"}).encode()
        self.send_response(200 if acct else 404)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

HTTPServer(("127.0.0.1", 8088), H).serve_forever()
```

```console
$ curl -s 'http://127.0.0.1:8088/account?id=1234'
{"name": "Acme", "balance": 1200}
$ curl -s -o /dev/null -w '%{http_code}\n' 'http://127.0.0.1:8088/account?id=0000'
404
```

## ダイヤルプランから呼ぶ

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 950,1,Answer()
 same => n,Read(ACCT,beep,4,,1,5)
 same => n,NoOp(口座番号 ${ACCT})
 same => n,Set(RESP=${CURL(http://127.0.0.1:8088/account?id=${URIENCODE(${ACCT})})})
 same => n,NoOp(応答 ${RESP})
 same => n,Set(BAL=${JSON_DECODE(RESP,balance)})
 same => n,NoOp(残高 ${BAL} 名前 ${JSON_DECODE(RESP,name)})
 same => n,SayNumber(${BAL})
 same => n,Hangup()
```

- `Read(変数,案内,桁数,オプション,試行の回数,待つ秒数)`: ボタンの入力を、4 桁まで受け付けて、`ACCT` に入れる。
- `${CURL(URL)}`: URL に HTTP の GET を送り、応答の本文を返す。
- `${URIENCODE(...)}`: 値を、URL に入れられる形（`%` 記号の符号化）にする。入力に `&` や `?` が混ざっても、URL が壊れない。
- `${JSON_DECODE(変数,項目)}`: 変数に入った JSON から、項目の値を取り出す。
- `SayNumber()`: 残高を、数として読み上げる。

alice が `950` に電話して、`1234` を入力する。

```console
$ bash -c "grep -E 'NoOp|Playing' /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", //; s/.*Playing //; s/ in new stack//'"
'beep.ulaw' (language 'en')
"口座番号 1234")
"応答 {"name": "Acme", "balance": 1200}")
"残高 1200 名前 Acme")
'digits/1.ulaw' (language 'en')
'digits/thousand.ulaw' (language 'en')
'digits/2.ulaw' (language 'en')
'digits/hundred.ulaw' (language 'en')
```

入力した `1234` で Web サービスを引き、JSON の `{"name": "Acme", "balance": 1200}` を受け取り、`balance` と `name` を取り出して、`1 thousand 2 hundred`（千二百）と読み上げた。

## 気をつけること

- **`CURL()` は、応答が返るまで、通話の処理を止める。** Web サービスが遅い、または応答しないと、かけてきた人は、無音のまま待たされる。`CURLOPT(conntimeout)`（接続の待ち時間）と `CURLOPT(httptimeout)`（応答の待ち時間）に、短い秒数（3 秒など）を `Set()` しておく。
- 404 でも、応答の本文は返る。上の Web サービスは、番号がなければ 404 と `{"error": "not found"}` を返すが、`CURL()` は、本文だけを返し、HTTP のステータスを返さない。エラーを区別するには、本文に、成功か失敗かを示す項目を入れておき、ダイヤルプランで調べる。
- 入力を、URL にそのまま入れない。`URIENCODE()` を通す。通さないと、かけてきた人が、URL を組み替えて、意図しないページを呼べる。
- HTTPS の API には `CURLOPT(ssl_verifypeer)` の既定（証明書の検証）を、無効にしない。

読み上げに、日本語の音声が必要なら、[「日時と数字の読み上げ」](../i18n/say.md)の制限に注意する。日本語の `SayNumber()` はこのままでは使えない。

## 録音した案内と組み合わせる

IVR の案内は[「自動応答を組み立てる」](../auto-attendant/build.md)のように、自分の声で録音して、`Background()` や `Playback()` で流す。数値や固有の名前を読み上げる部分だけを、`Say*` 系のアプリケーションに任せる。
