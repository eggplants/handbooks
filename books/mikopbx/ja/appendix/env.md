# 環境変数の一覧

コンテナを作るときに環境変数を渡すと、管理画面を開かなくても設定を決めておける。MikoPBX は設定のキーに対応する名前の環境変数を見つけると、その値を設定のデータベースに書き込む。

環境変数は起動のたびに読まれ、データベースの値を上書きする。動作に反映されるのは書き込まれた次の起動からである（[「ポートを変えて起動する」](../recipes/ports.md)）。

## コンテナの動かし方に関わるもの

| 環境変数 | 設定しないとき | 内容 |
|---|---|---|
| `ID_WWW_USER` | イメージの中の ID のまま | コンテナの中のユーザー `www` のユーザー ID。ホストのディレクトリを割り当てるときに、その持ち主の ID を渡す |
| `ID_WWW_GROUP` | イメージの中の ID のまま | 同じく、グループ ID |

## 全体の設定

| 環境変数 | 設定しないとき | 内容 |
|---|---|---|
| `PBX_NAME` | `MikoPBX system` | PBX の名前。ログインの画面に出る |
| `PBX_DESCRIPTION` | 空 | PBX の説明 |
| `PBX_TIMEZONE` | `Europe/Moscow` | タイムゾーン（[「日時: タイムゾーンと時刻合わせ」](../system/time-settings.md)） |
| `PBX_LANGUAGE` | `en-en` | システムの音声の言語 |
| `WEB_ADMIN_LANGUAGE` | `en` | 管理画面の表示の言語。日本語は `ja` |
| `WEB_ADMIN_LOGIN` | `admin` | 管理画面のログイン名 |
| `WEB_ADMIN_PASSWORD` | `admin` | 管理画面のパスワード |
| `PBX_INTERNAL_EXTENSION_LENGTH` | `3` | 内線番号の桁数の上限 |
| `PBX_RECORD_CALLS` | `1` | 外線との通話を録音する |
| `PBX_RECORD_CALLS_INNER` | `1` | 内線どうしの通話を録音する |
| `PBX_RECORD_SAVE_PERIOD` | `360` | 録音を残す日数 |
| `SEND_METRICS` | `1` | 異常終了の情報を開発元に送る |
| `NTP_SERVER` | `0.pool.ntp.org` | 時刻を合わせる相手 |

**`WEB_ADMIN_PASSWORD` を `compose.yaml` に書くと、パスワードがファイルに平文で残る。** 環境変数は起動のたびに書き戻されるので、画面でパスワードを変えても、次の起動でファイルの値に戻る。使うなら、ファイルを読める人を限り、値は `.env` のような別のファイルから渡す。

## ポート

| 環境変数 | 設定しないとき | 内容 |
|---|---|---|
| `WEB_PORT` | `80` | 管理画面と API（HTTP） |
| `WEB_HTTPS_PORT` | `443` | 管理画面と API（HTTPS） |
| `SSH_PORT` | `22` | SSH |
| `SIP_PORT` | `5060` | SIP |
| `TLS_PORT` | `5061` | SIP の TLS |
| `RTP_PORT_FROM` | `10000` | RTP の範囲の始まり |
| `RTP_PORT_TO` | `10800` | RTP の範囲の終わり |
| `IAX_PORT` | `4569` | IAX2 |
| `AMI_PORT` | `5038` | AMI |
| `AJAM_PORT` | `8088` | AJAM と ARI（HTTP） |
| `AJAM_PORT_TLS` | `8089` | AJAM と ARI（HTTPS） |
| `BEANSTALK_PORT` | `4229` | 内部の処理の受け渡しに使う Beanstalkd |
| `REDIS_PORT` | `6379` | 内部で使う Redis |
| `GNATS_PORT` | `4223` | 内部で使う NATS |

下の三つはコンテナの中だけで使うポートである。ホストのネットワークにつなぐ構成で、ホストのほかのプログラムと番号がぶつかるときに変える。

## ネットワーク

| 環境変数 | 設定しないとき | 内容 |
|---|---|---|
| `ENABLE_USE_NAT` | 無効 | `1` にすると、NAT ルーターの内側にいるものとして動く |
| `EXTERNAL_SIP_IP_ADDR` | 空 | ルーターの外側の IP アドレス |
| `EXTERNAL_SIP_HOST_NAME` | 空 | ルーターの外側のホスト名 |
| `EXTERNAL_SIP_PORT` | `5060` | ルーターの外側で SIP を受けるポート |

意味は[「ネットワークインターフェース: アドレスと NAT を設定する」](../network/interfaces.md)で説明した。

## SSH

| 環境変数 | 設定しないとき | 内容 |
|---|---|---|
| `SSH_LOGIN` | `root` | SSH のログイン名 |
| `SSH_AUTHORIZED_KEYS` | 空 | ログインを許す公開鍵 |
| `SSH_DISABLE_SSH_PASSWORD` | `1` | パスワードでのログインを禁じる |

## そのほかの設定

ここに挙げたのは一部である。環境変数の名前は MikoPBX のソースの [`PbxSettingsConstantsTrait.php`](https://github.com/mikopbx/Core/blob/2026.9.5/src/Common/Models/PBXSettings/PbxSettingsConstantsTrait.php) にある定数の名前と同じで、そこに定義された設定はどれも環境変数で渡せる。メールの送信の設定（`MAIL_SMTP_HOST` など）や、通話中の操作の番号（`PBX_FEATURE_BLIND_TRANSFER` など）も含まれる。
