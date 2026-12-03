# `curl` と `jq` で従業員をまとめて登録する

新しく入る三人の内線を、まとめて作りたい。管理画面には CSV の読み込みがあるが、人事のシステムや手元の一覧から繰り返し登録するなら、REST API をスクリプトから呼ぶほうが組み込みやすい。`curl` で API を呼び、`jq` で送る JSON を組み立て、応答から必要な部分を取り出す。

## 一覧を用意する

内線番号、名前、メールアドレスをコンマで区切ったファイルを用意する。

```text
207,Dave,dave@example.com
208,Erin,erin@example.com
209,Frank,frank@example.com
```

## 一行ずつ登録する

ファイルを一行ずつ読み、`/employees` に `POST` する。API キーは従業員の読み取りと書き込みを許したものを環境変数 `API_KEY` に入れておく（[「API キー: REST API を呼び出す」](../system/api-keys.md)）。

```console
$ while IFS=, read -r number name email; do
    jq -n --arg n "$number" --arg u "$name" --arg e "$email" --arg s "$(openssl rand -base64 18)" \
      '{number: $n, user_username: $u, user_email: $e, sip_secret: $s}' \
    | curl -s -X POST -H "Authorization: Bearer $API_KEY" -H 'Content-Type: application/json' -d @- \
        http://127.0.0.1:8080/pbxcore/api/v3/employees \
    | jq -c '{result, id: .data.id, number: .data.number, messages}'
    sleep 3
  done < employees.csv
{"result":true,"id":"116","number":"207","messages":[]}
{"result":true,"id":"117","number":"208","messages":[]}
{"result":true,"id":"118","number":"209","messages":[]}
```

各部分の役割は次のとおりである。

| 部分 | 役割 |
|---|---|
| `IFS=, read -r number name email` | 一行をコンマで分け、三つの変数に入れる |
| `jq -n --arg …` | 変数から JSON を組み立てる。名前に引用符や日本語が入っていても、正しくエスケープされる |
| `openssl rand -base64 18` | SIP のパスワードを無作為に作る |
| `curl … -d @-` | 組み立てた JSON を標準入力から受け取って送る |
| `jq -c '{result, …}'` | 応答から、成否と番号だけを一行で表示する |
| `sleep 3` | 続けて書き込んだときの失敗を避けるために、間をあける |

必須のフィールドは `number`、`user_username`、`sip_secret` の三つである。

## 失敗の見分け方

登録できなかったときは、`result` が `false` になり、`messages` に理由が入る。すでに使われている番号を指定すると、次の応答が返る。

```json
{"result":false,"messages":{"error":["内線番号はすでに使用されています"]}}
```

SIP のパスワードが弱いときも拒否される。

```json
{"result":false,"messages":{"error":["デフォルトパスワードが使用されています","セキュリティのため、パスワードは最低でも普通の強度が必要です"]}}
```

スクリプトを最後まで動かしたあとで、`result` が `false` の行がなかったかを確かめる。

## 結果を確かめる

登録された従業員を、タブ区切りの一覧にする。

```console
$ curl -s -H "Authorization: Bearer $API_KEY" http://127.0.0.1:8080/pbxcore/api/v3/employees \
    | jq -r '.data.data[] | [.number, .user_username, .user_email] | @tsv'
204	Alice	alice@example.com
205	Bob	bob@example.com
202	Brown Brandon	
206	Carol	carol@example.com
203	Collins Melanie	
207	Dave	dave@example.com
208	Erin	erin@example.com
209	Frank	frank@example.com
201	Smith James	
```

## 電話機に入れるパスワードを取り出す

スクリプトの中で作ったパスワードは、どこにも控えていない。電話機を設定するときは、API から取り出す。

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/sip/207:getSecret' | jq -r '.data.secret'
```

出力はパスワードそのものなので、画面や履歴に残る場所で実行するときは注意する。電話機の自動設定の仕組みに渡すなら、変数に受けてそのまま次のコマンドに渡す。
