# Arcane が自分から出す通信

外へ出る通信を許可制にしている社内のネットワークに、Arcane を置く。画面を操作していなくても、マネージャーが自分から接続する先がある。何を、どこへ、いつ送るのかを知らないままでは、許可の申請も書けない。

## 送り先の一覧

ソースで確かめた範囲では、次のとおりである。利用者が操作で指定したイメージやレジストリへの通信は含めていない。送り先と止め方はソースで確かめた。動かして確かめたのは、匿名の利用状況の送信（次の節）だけである。

- 匿名の利用状況（`analytics-heartbeat` ジョブ）
  - 送り先: `https://checkin.getarcane.app/heartbeat`
  - 送る中身: バージョン、インスタンス ID、マネージャーかエージェントか
  - いつ: 1 時間ごとに送るかどうかを判定し、24 時間に 1 回までしか送らない
  - 止め方: `ARCANE_ANALYTICS_ENABLED=false`、または設定 `analyticsEnabled`
- Arcane の更新の確認
  - 送り先: `https://api.github.com/repos/getarcaneapp/arcane/releases/latest`、Arcane のイメージのレジストリ（`ghcr.io`、`docker.io`、`public.ecr.aws`。設定 `updateCheckRegistry` で選ぶ）
  - 送る中身: 公開の情報への問い合わせだけ
  - いつ: 画面のバージョンの表示と、更新の通知のため。間隔は確かめていない
  - 止め方: `ARCANE_UPDATE_CHECK_ENABLED=false`、または設定 `updateCheckEnabled`
- イメージの更新の監視（`image-polling` ジョブ）
  - 送り先: コンテナが使っているイメージのレジストリ（`docker.io`、`ghcr.io`、社内のレジストリなど）
  - 送る中身: タグの digest の問い合わせ。資格情報を登録したレジストリには、その資格情報を使う
  - いつ: 既定で有効で、毎時 0 分（`0 * * * *`）
  - 止め方: Settings の「自動化」で「画像更新監視ツール」を無効にする（[「イメージの更新を検出して、反映する」](../updates/README.md)）
- 脆弱性のスキャン
  - 送り先: `ghcr.io/getarcaneapp/tools`（スキャナーのイメージ）、`ghcr.io/getarcaneapp/trivy-db`、`trivy-java-db`、`trivy-checks`（データベース）。`ghcr.io` か `docker.io` を、設定 `toolsImageRegistry` と `trivyDbRegistry` で選ぶ
  - 送る中身: イメージの取得
  - いつ: スキャンを実行したとき。定期的なスキャン（設定 `vulnerabilityScanEnabled`）は既定で無効である
  - 止め方: スキャンを使わない
- 脆弱性の脅威インテリジェンス（`vulnerability-risk` ジョブ）
  - 送り先: `https://www.cisa.gov/`、`https://raw.githubusercontent.com/cisagov/kev-data/`（実際に悪用された脆弱性の一覧）、`https://api.first.org/data/v1/epss`（悪用される確率）
  - 送る中身: 保存されているスキャン結果の CVE の ID。EPSS の問い合わせに付ける
  - いつ: ジョブが毎時 17 分（`17 * * * *`）に起動し、20 時間より短い間隔では取得し直さない。スキャンをしていなくても動く
  - 止め方: 設定 `vulnerabilityThreatIntelEnabled`（既定は有効）。機能の設定 `featureVulnerabilityManagementEnabled` を無効にしても止まる
- モバイル通知
  - 送り先: `https://apns.getarcane.app`
  - 送る中身: 確かめていない
  - いつ: 設定 `apnsEnabled` が有効なときだけ
  - 止め方: 既定で無効
- 画面の計測データの中継（OpenTelemetry）
  - 送り先: `OTEL_*` で指定した先
  - 送る中身: 画面が出す計測データ
  - いつ: `OTEL_EXPORTER_OTLP_ENDPOINT` などを渡したときだけ
  - 止め方: 渡さない

## 匿名の利用状況

`analytics-heartbeat` は既定で有効になっている。`arcane-cli jobs list` に出る。

```console
$ arcane-cli jobs list --agent 0 | grep -i analytics
│ analytics-heartbeat      │ Analytics Heartbeat      │ telemetry   │ automatic (checked hourly; sent once per 24h) │ -                    │ true    │
```

一覧の「automatic (checked hourly; sent once per 24h)」のとおり、ジョブは 1 時間ごとに、送るかどうかを判定する。24 時間に 1 回までしか送らない。起動直後の判定との関係は確かめていない。送る中身は次の 3 つだけである（ソースで確かめた）。

```json
{"version": "3.2.1", "instance_id": "<ランダムな ID>", "server_type": "manager"}
```

利用者の名前、ホスト名、コンテナの情報は含まれない。エージェントも `server_type` に `agent` を入れて、同じ内容を送る。エージェントの側で止めるには、エージェントのコンテナにも同じ環境変数を渡す（動かして確かめていない）。

ジョブはマネージャーの起動の直後にも 1 回走る。送る前に、何が送られるかをログで見るために、送り先の名前をコンテナの中のループバックに向けて、使い捨てのマネージャーを起動する。

```console
$ docker run -d --name arcane-priv --add-host checkin.getarcane.app:127.0.0.1 -e ARCANE_ENCRYPTION_KEY=$(cut -d= -f2- ~/arcane/.env) ghcr.io/getarcaneapp/manager:v3.2.1
0d012407995821803be36e49538edf15f74533dfb1474bfd0e2f81bd37855f54
$ docker logs arcane-priv 2>&1 | sed -E 's/\x1b\[[0-9;]*m//g' | grep -E 'analytics heartbeat' | cut -c1-260
Dec 10 01:07:23.939 INF sending analytics heartbeat version=3.2.1 instanceId=a564596e-a487-4530-9139-7d06f358ee98 serverType=manager heartbeatUrl=https://checkin.getarcane.app/heartbeat env=production
Dec 10 01:07:25.173 ERR analytics heartbeat failed; retrying after the retry delay error="failed to send request: Post \"https://checkin.getarcane.app/heartbeat\": dial tcp 127.0.0.1:443: connect: connection refused" retryDelay=1h0m0s
Dec 10 01:07:29.726 INF skipping analytics heartbeat; next one is not due yet nextAttemptAt=2026-12-10T02:07:25.173Z
```

`sending analytics heartbeat` の行に、送るバージョンとインスタンス ID、サーバーの種類、送り先の URL が書かれる。送り先はループバックに向けてあるので、2 行目で接続が失敗している。失敗すると、次の試行は 1 時間後になる。3 行目の `skipping` は失敗の 4 秒後の判定で、`nextAttemptAt` まで送らないことを表す。

設定 `analyticsEnabled` はマネージャー全体の設定なので、`arcane-cli settings set` ではなく、API の `PATCH /api/settings` で変える。`settings update` で変えられるかは確かめていない。

```console
$ curl -s -X PATCH localhost:3552/api/settings -H "X-API-Key: $(cat ~/arcane-key)" -H 'Content-Type: application/json' -d '{"analyticsEnabled":"false"}' -o /dev/null -w '%{http_code}\n'
200
$ curl -s -H "X-API-Key: $(cat ~/arcane-key)" localhost:3552/api/settings | jq -c '.settings[] | select(.key=="analyticsEnabled") | {key, value, default, source}'
{"key":"analyticsEnabled","value":"false","default":"true","source":"db"}
```

## Arcane の更新の確認

画面のバージョンの表示と、更新の通知は、GitHub のリリースの情報と、Arcane のイメージのレジストリへの問い合わせで決まる（ソースで確かめた）。`updateCheckEnabled` を無効にすると、この問い合わせをやめ、更新の通知も出なくなる。更新の確認を止めても、更新そのものは手元の操作でできる（[「Arcane を更新する」](upgrade.md)）。

## 通信を止めるとき

利用者の操作によらない通信のうち、Arcane 自身の 2 つ（匿名の利用状況と更新の確認）を止めるなら、`ARCANE_ANALYTICS_ENABLED=false` と `ARCANE_UPDATE_CHECK_ENABLED=false` を渡す。外から閉じた環境ではイメージの更新の監視（Settings の「画像更新監視ツール」）と、設定 `vulnerabilityThreatIntelEnabled` も無効にする。KEV と EPSS の取得先に届かない環境で、有効のままにするとどうなるかは、確かめていない（設定の画面にも、閉域網では無効にするよう書かれている）。脆弱性のスキャンを使うときは、スキャナーのイメージとデータベースを取得する先（`ghcr.io`）を、許可に入れておく。プロキシを通して外へ出す環境で、`HTTP_PROXY` がこれらの通信に効くかは、確かめていない（[「環境変数の一覧」](../appendix/env.md)）。
