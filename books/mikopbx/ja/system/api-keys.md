# API キー: REST API を呼び出す

新入社員が十人入る日の朝、従業員のフォームを十回開いて保存するのは気が進まない。MikoPBX は管理画面でできる操作のほとんどを REST API として公開している。管理画面そのものがこの API を呼び出して動いているので、画面でできることは API でもできる。

## API キーを作る

API を呼び出すには API キーが必要になる。メニューの「APIキー」で「APIキーを追加」を押すと、フォームが開く。

![API キーのフォーム。キーは自動で生成され、下の表でリソースごとの権限を決める](../images/screen-api-key-form.png)

| 項目 | 内容 |
|---|---|
| 説明 | 何のためのキーか。一覧に表示される |
| API キー | 自動で生成されたキー。右のボタンで作り直しとコピーができる |
| ネットワークフィルター | このキーを使える接続元を、ファイアウォールで定義したサブネットに限る |
| フルアクセス権限 | オンなら、すべてのリソースを読み書きできる |

**キーの値を見られるのは保存する前のこの画面だけである。** 保存したあとは、先頭と末尾の数文字しか表示されない。保存する前にコピーして、安全な場所に控えておく。控え忘れたら、作り直す。

「フルアクセス権限」をオフにすると、下の表でリソースごとに「アクセス不可」「読み取り」「読み取りと書き込み」を選べる。通話履歴を集計するだけのプログラムには通話履歴の読み取りだけを、というように、用途に必要な分だけを与える。

## API を呼び出す

API の URL は管理画面のアドレスに `/pbxcore/api/v3/` を付けたものである。キーは `Authorization` ヘッダーで渡す。以下の例ではキーを環境変数 `API_KEY` に入れてある。

```console
$ curl -s -H "Authorization: Bearer $API_KEY" http://127.0.0.1:8080/pbxcore/api/v3/employees \
    | jq -c '.data.data[] | {number, user_username}'
{"number":"204","user_username":"Alice"}
{"number":"205","user_username":"Bob"}
{"number":"202","user_username":"Brown Brandon"}
{"number":"206","user_username":"Carol"}
{"number":"203","user_username":"Collins Melanie"}
{"number":"201","user_username":"Smith James"}
```

キーを付けずに呼び出すと、401 が返る。

```console
$ curl -s http://127.0.0.1:8080/pbxcore/api/v3/employees | jq -c '{result, messages}'
{"result":false,"messages":{"error":["The user isn't authenticated."]}}
```

応答はどのリソースでも同じ形をしている。`result` が成否、`data` が結果、`messages` がエラーや補足の文言である。

## URL の形

リソースの URL は三つの形に分かれる。

| 形 | 例 | 意味 |
|---|---|---|
| リソースの集まり | `GET /employees`、`POST /employees` | 一覧の取得と、新規の作成 |
| 一件 | `GET /employees/114`、`PATCH /employees/114`、`DELETE /employees/114` | 取得、一部の変更、削除 |
| `:` で始まる操作 | `GET /sip:getStatuses`、`POST /system:reboot` | 作成、取得、変更、削除に当てはまらない操作 |

`PUT` は一件をまるごと置き換え、`PATCH` は渡したフィールドだけを変える。設定を一つ変えたいだけなら `PATCH` を使う。

## どんな API があるかを調べる

「APIキー」の画面の「APIドキュメント」を押すと、MikoPBX に組み込まれた API の説明書が開く。すべてのリソースとパラメータが載っていて、その場で試すこともできる。同じ内容を、OpenAPI の形式で取得できる。

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    http://127.0.0.1:8080/pbxcore/api/v3/openapi:getSpecification \
    | jq -r '.info.title, .info.version, (.paths | length)'
MikoPBX REST API
3.0.0
275
```

三行目は URL の数で、275 ある。よく使うものを挙げる。

| URL | 内容 |
|---|---|
| `/employees` | 従業員 |
| `/call-queues`、`/ivr-menu`、`/conference-rooms` | キュー、IVR メニュー、カンファレンス |
| `/sip-providers`、`/incoming-routes`、`/outbound-routes` | プロバイダーとルート |
| `/cdr` | 通話履歴 |
| `/sip:getStatuses` | 内線の登録の状態 |
| `/pbx-status:getActiveCalls` | 進行中の通話 |
| `/general-settings` | 一般設定 |

## 書き込みが失敗したとき

設定を続けて書き換えると、次の応答が返ることがある。

```json
{"result":false,"messages":{"error":["SQLSTATE[HY000]: General error: 5 database is locked"]}}
```

設定のデータベースが直前の変更の反映で使われている状態である。数秒待ってから同じリクエストを送り直せば通る。スクリプトで続けて書き込むときは、`result` を確かめて、失敗したら待って送り直す作りにしておく。

## 管理画面のパスワードで呼び出す

API キーを作る前の段階など、管理画面のログイン名とパスワードで API を使いたいときは、`/auth:login` でトークンを得る。

```console
$ curl -s -X POST http://127.0.0.1:8080/pbxcore/api/v3/auth:login \
    --data-urlencode login=admin --data-urlencode "password=$PBX_PASSWORD" \
    | jq -c '.data | {tokenType, expiresIn, login}'
{"tokenType":"Bearer","expiresIn":900,"login":"admin"}
```

応答の `accessToken` を、API キーと同じように `Authorization: Bearer` で渡す。トークンは 15 分で切れる。続けて使うプログラムには期限のない API キーが向いている。
