# 通知を受け取る

イメージの更新が見つかったときや、コンテナが自動更新されたときに、毎回 Arcane の画面を開いて確かめるのは続かない。通知の設定をしておけば、そうした出来事が起きたとき、Arcane のほうから知らせてくれる。

![Arcane で起きた出来事が、通知の設定を通って、有効にした送り先に届く](../images/notify-flow.svg)

## 送り先を選ぶ

通知の送り先はサイドバーの「システム」の下にある「通知」で設定する。Email、ディスコード、テレグラム、シグナル、Slack、Ntfy、プッシュオーバー、ゴティファイ、マトリックス、Google Chat、一般的な Webhook の 11 種類から選ぶ。設定はマネージャーで一度すれば、リモートのエージェントでも同じ設定が使われる（ソースで確かめた）。

![通知の画面。プロバイダーのタブが並び、一般的な Webhook を選んでいる](../images/screen-notifications.png)

どのプロバイダーも「有効」のスイッチを入れて、送り先の情報を入力し、「Save」を押す。入力する項目はプロバイダーごとに違う。たとえば、Email は SMTP のサーバー、Slack やディスコードはトークンを求める。

トークンやパスワードのような秘密の項目は、保存のときに暗号化され（ソースで確かめた）、画面や API で読み出すと空になる。Slack に `{"token": "xoxb-…", "channel": "ops"}` を保存して読み出すと、`token` は空で返り、`channel` はそのまま返った。対象になる項目は Email の SMTP パスワード、Slack、ディスコード、プッシュオーバー、ゴティファイのトークン、テレグラムのボットのトークンなど、プロバイダーごとに決まっている。

一般的な Webhook には、この伏せる項目がない。URL と、カスタムヘッダーに書いた `Authorization` のトークンは、API の応答にそのまま出た。送り先の URL にトークンが埋まっていたり、`Authorization` ヘッダーを使ったりするときは、通知の設定を読める人がそのトークンも読めると考える。

ここでは、受け取った内容を確かめやすい「一般的な Webhook」を使って、実際に何が送られるかを見る。この章で扱う Webhook は Arcane から外へ送るもので、外から Arcane を呼ぶ Webhook は[「Webhook で外から Arcane を動かす」](webhooks.md)で扱う。

## 送られるものを見る

受け口として、受け取った内容を表示するだけの小さな HTTP サーバーを、ホストの 9000 番で動かす。`hook` という名前のコンテナで動かし、実験のたびに作り直した。

```python
import http.server

class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get('content-length', 0))
        body = self.rfile.read(n).decode('utf-8', 'replace')
        print('POST', self.path, 'content-type=' + str(self.headers.get('content-type')), flush=True)
        print(body, flush=True)
        self.send_response(200); self.end_headers(); self.wfile.write(b'ok')
    def log_message(self, *a): pass

http.server.HTTPServer(('0.0.0.0', 9000), H).serve_forever()
```

一般的な Webhook の「ウェブフックURL」に、この受け口の `http://10.89.77.2:9000/arcane`（`10.89.77.2` は docker01 のアドレスである）を入力して有効にする。ほかの項目は既定のままにする。CLI なら、`arcane-cli admin notifications settings set` で、同じ設定を保存できる。設定は JSON で渡し、`--agent 0` でマネージャー自身を指す。

![一般的な Webhook の下半分。通知する出来事のスイッチと、テストの送信のメニュー](../images/screen-notifications-events.png)

下半分に、通知する出来事のスイッチが並ぶ。「Image Update Detected」は更新の検出、「Container Updated」はコンテナの更新、「システム削除レポート」は定期的な剪定の結果、「脆弱性が見つかりました」は脆弱性スキャンの結果、「自動回復再起動」は自動修復の再起動に当たる。有効にした直後は、すべて入っている。

更新を検出させてみる。ホストにあるイメージと同じタグで、レジストリに新しいイメージを push してから、更新を確認する。

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://10.89.77.2:9000/arcane"}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 1
  Enabled            true
$ arcane-cli images updates check localhost:5000/acme/web:1 --agent 0 > /dev/null
$ docker logs hook
POST /arcane content-type=application/json
{"message":"Container Image Updates Available\n\n1 container image has an update available.\nEnvironment: docker01\n\nlocalhost:5000/acme/web:1\n• Type: digest\n• Current: sha256:fce2b7...\n• Latest: sha256:908920...\n\n","title":"Container Image Updates Available"}
```

受け口に、`Content-Type: application/json` の POST が届いた。本文は `title` と `message` の 2 つのキーを持つ JSON である。`message` には改行を含む文章が入っている。そのコンテナを更新する。

```console
$ arcane-cli containers update web --agent 0 > /dev/null
$ docker logs hook
POST /arcane content-type=application/json
{"message":"Container Image Updates Available\n\n1 container image has an update available.\nEnvironment: docker01\n\nlocalhost:5000/acme/web:1\n• Type: digest\n• Current: sha256:fce2b7...\n• Latest: sha256:908920...\n\n","title":"Container Image Updates Available"}
POST /arcane content-type=application/json
{"message":"✅ Container Successfully Updated\n\nYour container has been updated with the latest image version.\n\nEnvironment: docker01\nContainer: web\nImage: localhost:5000/acme/web:1\nStatus: Updated Successfully\nPrevious Version: sha256:fce2b7...\nCurrent Version: localhost:5000/acme/web:1\n","title":"Container Updated"}
```

更新が終わると、2 通目が届く。更新の検出と、更新の完了は、別々の通知である。

### 通知する出来事を絞る

設定の `events` に、出来事の名前と真偽値を書くと、出来事ごとに通知を切り替えられる。名前は `image_update`、`container_update`、`vulnerability_found`、`prune_report`、`auto_heal` である。書かなかった出来事は有効のままになる。上の設定に `events` がなくても通知が届いたのは、このためである。止めたい出来事には `false` を明示する。

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://10.89.77.2:9000/arcane","events":{"image_update":false}}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 2
  Enabled            true
$ docker logs hook | grep -c '^POST'
0
$ arcane-cli containers update web --agent 0 > /dev/null
$ docker logs hook | grep -c '^POST'
1
```

更新を検出させた直後は 0 通で、コンテナを更新したあとに 1 通届いた。更新の検出の通知だけが止まっている。

## ペイロードテンプレートで本文の形を変える

既定の本文は `title` と `message` だけの JSON である。送り先が別の形（`text` というキーなど）を求めるなら、「ペイロードテンプレート」で本文の形を決める。テンプレートの中では `{{.title}}`、`{{.message}}`、`{{.environment}}`（環境の名前。ここでは docker01）、`{{.environmentId}}`、`{{.event}}`（出来事の種類）、`{{.timestamp}}` が使える。

テンプレートは `payloadTemplate` に JSON の文字列として入れる。ここでは、次のテンプレートを使う。

```text
{"text": "{{.title}}", "env": "{{.environment}}", "event": "{{.event}}", "at": "{{.timestamp}}"}
```

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://10.89.77.2:9000/arcane","contentType":"application/json","payloadTemplate":"{\"text\": \"{{.title}}\", \"env\": \"{{.environment}}\", \"event\": \"{{.event}}\", \"at\": \"{{.timestamp}}\"}"}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 3
  Enabled            true
$ arcane-cli images updates check localhost:5000/acme/web:1 --agent 0 > /dev/null
$ docker logs hook
POST /arcane content-type=application/json
{"text": "Container Image Updates Available", "env": "docker01", "event": "image_update", "at": "2026-12-10T00:06:11Z"}
```

本文がテンプレートの形になった。テンプレートに書けるのは、上の 6 つの名前だけである。たとえば `{{.environment_id}}` のように、ほかの名前を書くと、エラーにはならず、`<no value>` という文字列が入る（動かして確かめていない）。

ヘッダーが必要な送り先には、「カスタムヘッダー」に `Authorization:Bearer トークン` の形で、カンマ区切りで指定する。メソッドと、コンテンツタイプも変えられる。この書き方は動かして確かめていない。

## 送れるかを試す

設定の下にある「テストプロバイダー」のメニューで、シンプル、画像の更新、画像の一括更新、脆弱性、Prune レポート、自動修復のどれかを選ぶと、見本の通知を送れる。見本の本文は実際の出来事の本文と同じ形で、`test/image:latest` のような仮の値が入る。送り先の設定を確かめるときに使う。

CLI の `arcane-cli admin notifications test` は見本を 1 種類だけ送る。

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://10.89.77.2:9000/arcane"}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 4
  Enabled            true
$ arcane-cli admin notifications test generic --agent 0

  ✓ Notification test for generic successful
$ docker logs hook
POST /arcane content-type=application/json
{"message":"🔔 Container Image Update Notification\n\nEnvironment: docker01\nImage: test/image:latest\nStatus: Update Available\nUpdate Type: digest\nCurrent: sha256:abc123def456789012345678901234567890\nLatest: sha256:xyz789ghi012345678901234567890123456\n","title":"Container Image Update"}
```

届いたのは、更新の検出の見本だった。画面のメニューの「シンプル」を選んでも、同じものが届く。

## 通知が届かないとき

見本の送信が失敗すると、送れなかった理由が出る。送り先のポートが違っていたり、受け口が止まっていたりすると、`dial tcp 10.89.77.2:9999: connect: connection refused` のように出る（動かして確かめていない。次の `localhost` の例で、`connection refused` までは確かめた）。

見本が届くのに、本物の通知が届かないときは、次の点を確かめる。

- 出来事のスイッチが入っているか
- その出来事が実際に起きているか。たとえば、更新の検出の通知は、更新の確認が新しい更新を見つけたときに届く。更新の確認は毎時 0 分のジョブと、手で実行した確認で動く（[「イメージの更新を検出して、反映する」](../updates/README.md)）

送り先を `http://localhost:9000/arcane` にすると、見本の送信は `connection refused` で失敗した。Arcane はコンテナの中で動いているので、`localhost` は、ホストではなく、Arcane のコンテナ自身を指すからである。送り先にはホストの IP アドレスか、名前で届くホスト名を書く。

```console
$ arcane-cli admin notifications settings set --provider generic --enabled --provider-config '{"webhookUrl":"http://localhost:9000/arcane"}' --agent 0 --yes

  ✓ Notification settings for generic saved successfully
  ID                 4
  Enabled            true
$ arcane-cli admin notifications test generic --agent 0 2>&1 | grep -o 'connect: connection refused'
connect: connection refused
```
