# CLI コマンドの早見表

CLI は `asterisk -r` で入る対話の画面か、`asterisk -rx 'コマンド'` で、一つずつ実行する。本書で使ったコマンドを、用途ごとに並べる。コマンドの使い方は `core show help コマンド` で確かめられる。

## 状態を見る

| コマンド | 内容 |
|---|---|
| `core show version` | バージョン |
| `core show uptime` | 起動してからの時間 |
| `core show channels` | 通話中のチャンネル |
| `core show channel チャンネル名` | チャンネルの詳しい情報（変数を含む） |
| `core show calls` | 通話の数 |
| `core show settings` | 全体の設定 |
| `core show codecs` | 使えるコーデック |
| `bridge show all` | ブリッジの一覧 |
| `core show hints` | ヒントの一覧（[「ヒントと内線の状態」](../device-states/hints.md)） |

## ヘルプと調べもの

| コマンド | 内容 |
|---|---|
| `core show help 語句` | コマンドのヘルプ |
| `core show applications` / `core show application アプリ名` | ダイヤルプランのアプリケーションの一覧と詳細 |
| `core show functions` / `core show function 関数名` | ダイヤルプランの関数の一覧と詳細 |
| `module show like 語句` | モジュールの検索 |

## 設定の反映とモジュール

| コマンド | 内容 |
|---|---|
| `core reload` | すべての設定を読み直す |
| `module reload モジュール名` | そのモジュールの設定を読み直す |
| `module load` / `module unload` | モジュールの読み込みと取り外し |
| `dialplan reload` | `extensions.conf` を読み直す |
| `dialplan show [内線@コンテキスト]` | ダイヤルプランを表示する |
| `logger reload` / `logger rotate` | ログの設定の読み直し、ローテーション |

## PJSIP: 電話機と外線

| コマンド | 内容 |
|---|---|
| `pjsip show endpoints` / `pjsip show endpoint 名前` | エンドポイントの一覧と詳細 |
| `pjsip show contacts` | 登録された居場所 |
| `pjsip show aors` / `pjsip show auths` | AOR と認証の一覧 |
| `pjsip show registrations` | 外線への登録の状態 |
| `pjsip show transports` | `transport` の一覧 |
| `pjsip show channelstats` | 通話中の RTP の統計 |
| `pjsip set logger on` | SIP のメッセージを、ログに出す |

## 通話の操作

| コマンド | 内容 |
|---|---|
| `channel originate` | 発信する |
| `channel request hangup チャンネル名` | チャンネルを切る |
| `confbridge list` | 会議室の一覧 |
| `queue show` | キューの状態 |
| `queue add member` / `queue remove member` | キューのメンバーの追加と削除 |
| `parking show` | パーキングの状態 |

## データ

| コマンド | 内容 |
|---|---|
| `database show` / `database get` / `database put` / `database del` | AstDB の操作（[「AstDB: 内蔵のデータベース」](../dialplan-advanced/astdb.md)） |
| `voicemail show users` | ボイスメールのメールボックスの一覧 |
| `devstate list` | 独自のデバイスの状態 |
| `odbc show` | ODBC の接続 |

## 外部連携と記録

| コマンド | 内容 |
|---|---|
| `manager show users` | AMI のユーザー |
| `http show status` | 内蔵の HTTP サーバー |
| `ari show apps` | 登録された ARI のアプリケーション |
| `agi set debug on` | AGI のやり取りを、ログに出す |
| `cdr show status` / `cel show status` | CDR と CEL の状態 |
| `rtp set debug on` | RTP のデバッグ出力 |

**`core stop now` は、通話中のチャンネルを、すべて切って止める。** 通話が終わるのを待って止めるには、`core stop gracefully` を使う。同様に、`core restart gracefully` が、新しい通話を受けつけずに、終わるのを待って再起動する。
