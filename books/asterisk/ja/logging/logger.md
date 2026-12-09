# `logger.conf`: ログの出力先と種類

起動してから、どんなログがどこに出ているのか。まず、ソースからビルドして `make samples` した直後の状態を確かめる。

```console
$ asterisk -rx 'logger show channels'
Logger queue limit: 1000

Channel                             Type     Formatter  Status    Configuration
-------                             ----     ---------  ------    -------------
/var/log/asterisk/full              File     default    Enabled    - NOTICE WARNING ERROR VERBOSE
/var/log/asterisk/messages.log      File     default    Enabled    - NOTICE WARNING ERROR
                                    Console  default    Enabled    - NOTICE WARNING ERROR VERBOSE
```

`full` と `messages.log` のファイルと、コンソールの三つの出力先がある。`Configuration` の列がその出力先に流れるログの種類（レベル）である。設定は `/etc/asterisk/logger.conf` の `[logfiles]` に、`出力先 => レベル` の形で書く。

## 出力先とレベルを決める

`logger.conf` に、次の内容を書く。

```ini
; /etc/asterisk/logger.conf
[general]
dateformat=%F %T.%3q
rotatestrategy=sequential

[logfiles]
console => notice,warning,error
messages.log => notice,warning,error
full.log => notice,warning,error,verbose(3),dtmf
security.log => security
errors.json => [json]warning,error
plain.log => [plain]notice,warning,error
```

`[general]` には全体の設定を書く。

| 項目 | 内容 |
|---|---|
| `dateformat` | 時刻の書き方。`strftime(3)` の書式で、`%3q` は、ミリ秒である |
| `rotatestrategy` | `logger rotate` の動き（後述） |

`[logfiles]` の行は `出力先 => [フォーマッター]レベル,レベル,...` である。出力先の名前が種類を決める。

| 出力先 | 種類 |
|---|---|
| `console` | Asterisk のコンソール |
| `syslog.local0` のような名前 | syslog の facility |
| それ以外 | ファイル。相対のパスは、ログのディレクトリ（`/var/log/asterisk`）からの位置で、`/` で始めれば絶対のパスである |

レベルは次のとおりである。

| レベル | 内容 |
|---|---|
| `notice`、`warning`、`error` | 通知、警告、エラー |
| `verbose(N)` | 通話の処理の経過。`N` は、詳しさ（大きいほど詳しい）で、書かなければ、コンソールの現在の値に従う |
| `debug`、`trace` | 開発者向けの詳細。`debug` の詳しさは、`core set debug N` で、システム全体に設定する |
| `dtmf`、`fax` | ボタンの入力、ファクスの記録 |
| `security` | 認証の失敗などの、セキュリティの出来事 |
| `*` | すべてのレベル |

```console
$ asterisk -rx 'logger reload'
$ asterisk -rx 'logger show channels'
Logger queue limit: 1000

Channel                             Type     Formatter  Status    Configuration
-------                             ----     ---------  ------    -------------
/var/log/asterisk/plain.log         File     plain      Enabled    - NOTICE WARNING ERROR
/var/log/asterisk/errors.json       File     json       Enabled    - WARNING ERROR
/var/log/asterisk/security.log      File     default    Enabled    - SECURITY
/var/log/asterisk/full.log          File     default    Enabled    - NOTICE WARNING ERROR VERBOSE DTMF
/var/log/asterisk/messages.log      File     default    Enabled    - NOTICE WARNING ERROR
                                    Console  default    Enabled    - NOTICE WARNING ERROR VERBOSE
```

`logger reload` は、`logger.conf` を読み直して、出力先を作り直す。

## フォーマッター: ログの形を選ぶ

レベルの前に `[default]`、`[plain]`、`[json]` を付けると、ログの書き方を変えられる。同じ警告が三つの出力先に、どう出るかを見る。存在しない音声ファイルを再生するダイヤルプランで、警告を起こす。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 990,1,Answer()
 same => n,Playback(no-such-sound-file)
 same => n,Hangup()
```

```console
$ bash -c "grep WARNING /var/log/asterisk/messages.log | tail -n 1"
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001] app_playback.c: Playback failed on Local/990@internal-00000000;2 for no-such-sound-file
$ bash -c "grep WARNING /var/log/asterisk/plain.log | tail -n 1"
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001]: app_playback.c:523 playback_exec: Playback failed on Local/990@internal-00000000;2 for no-such-sound-file
$ bash -c "grep WARNING /var/log/asterisk/errors.json | tail -n 1"
{"hostname":"","timestamp":"2026-12-07 13:45:12.630","identifiers":{"lwp":62960,"callid":"[C-00000001]"},"logmsg":{"location":{"filename":"app_playback.c","function":"playback_exec","line":523},"level":"WARNING","message":"Playback failed on Local/990@internal-00000000;2 for no-such-sound-file\n"}}
```

`[default]` は、読みやすい 1 行である。`[plain]` は、ソースの位置（`app_playback.c:523 playback_exec`）も付け、色の制御文字は出さない。`[json]` は、1 行が 1 件の JSON で、ログ収集の仕組み（ELK、Loki など）に取り込みやすい。

## 通話の ID で一つの通話を追う

ログの行頭に、`[C-00000001]` のような、通話の ID が付く。同じ通話（その通話が作るチャンネルのすべて）の行は、同じ ID を持つので、ほかの通話のログと混ざった中から、一つの通話の経過だけを取り出せる。この ID は、`logger.conf` の `use_callids` が `yes`（既定）のときに付く。

```console
$ bash -c "grep -o '\[C-[0-9a-f]*\]' /var/log/asterisk/full.log | sort -u"
[C-00000001]
$ bash -c "grep 'C-00000001' /var/log/asterisk/full.log | cut -c1-150"
[2026-12-07 13:45:12.129] VERBOSE[62960][C-00000001] pbx.c: Executing [990@internal:1] Answer("Local/990@internal-00000000;2", "") in new stack
[2026-12-07 13:45:12.630] VERBOSE[62960][C-00000001] pbx.c: Executing [990@internal:2] Playback("Local/990@internal-00000000;2", "no-such-sound-file")
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001] file.c: File no-such-sound-file does not exist in any format
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001] file.c: Unable to open no-such-sound-file (format (slin))
[2026-12-07 13:45:12.630] WARNING[62960][C-00000001] app_playback.c: Playback failed on Local/990@internal-00000000;2 for no-such-sound-file
[2026-12-07 13:45:12.630] VERBOSE[62960][C-00000001] pbx.c: Executing [990@internal:3] Hangup("Local/990@internal-00000000;2", "") in new stack
[2026-12-07 13:45:12.630] VERBOSE[62960][C-00000001] pbx.c: Spawn extension (internal, 990, 3) exited non-zero on 'Local/990@internal-00000000;2'
```

## security ログ

`security` レベルには電話機の登録の失敗のような、セキュリティの出来事が出る。alice の電話機に、誤ったパスワードで登録させる。

```console
$ bash -c "grep -o 'SecurityEvent=\"[A-Za-z]*\"\|AccountID=\"[^\"]*\"' /var/log/asterisk/security.log | paste - - | head -n 3"
SecurityEvent="ChallengeSent"	AccountID="alice"
SecurityEvent="ChallengeResponseFailed"	AccountID="alice"
SecurityEvent="ChallengeResponseFailed"	AccountID="alice"
$ bash -c "grep -m1 'Failed to authenticate' /var/log/asterisk/messages.log | cut -c1-210"
[2026-12-07 13:45:16.297] NOTICE[62856] res_pjsip/pjsip_distributor.c: Request 'REGISTER' from '<sip:alice@192.168.50.10>' failed for '192.168.50.31:5060' (callid: 0decaeb462601d1c) - Failed to authenticate
```

`ChallengeResponseFailed`（パスワードが違った）が `security.log` に残り、`messages.log` にも、`Failed to authenticate` の通知が出る。この行には、送信元のアドレスとポートが入っているので、総当たりの攻撃を見つける手がかりになる（[「攻撃を受ける入口を絞る」](../security/hardening.md)）。

## ローテーション

ログのファイルは放っておくと大きくなる。`logger rotate` で、いま書いているファイルを退避して、新しいファイルに書き始める。

```console
$ asterisk -rx 'logger rotate'
$ bash -c "ls /var/log/asterisk | grep -E '^(full|messages)\.log'"
full.log
full.log.0
messages.log
messages.log.0
```

`rotatestrategy` で、退避したファイルの名前が決まる。

| 値 | 動き |
|---|---|
| `sequential`（既定） | 退避したファイルに、`.0`、`.1` と、新しい順に大きい番号を付ける |
| `rotate` | 古いファイルほど、大きい番号になる（Unix の管理者になじみの動き） |
| `timestamp` | 番号のかわりに、時刻を付ける |
| `none` | ローテーションをしない。外部の `logrotate` などに任せる |

退避したあとに、コマンドを実行する `exec_after_rotate` もある（`gzip -9 ${filename}.2` など）。

ファイルを、Asterisk の外から退避した（`logrotate` や `mv`）あとは、`logger reload` で、ファイルを開き直させる。開き直さないと、Asterisk は、退避したあとのファイルに、書き続ける。

## 実行中に出力先を足す

`logger.conf` を書き換えずに、一時的な出力先を足して、必要がなくなったら外せる。

```console
$ asterisk -rx 'logger add channel /var/log/asterisk/extra.log notice,warning'
$ bash -c "asterisk -rx 'logger show channels' | grep extra"
/var/log/asterisk/extra.log         File     default    Enabled    - NOTICE WARNING
$ asterisk -rx 'logger remove channel /var/log/asterisk/extra.log'
Removed dynamic logger channel '/var/log/asterisk/extra.log'
```

## 気をつけること

- **`debug` と `trace` を、本番の PBX で、常時出さない。** 出力が多く、ディスクを短時間で満たす。調べるときだけ、`core set debug N` で有効にして、終わったら戻す。
- ログに、パスワードや通話の内容は、通常は出ない。ただし、`debug` で SIP のメッセージを出すと、認証の情報が含まれうる。出力を、他人に渡す前に、確かめる。
- ログの書き出しは一つの待ち行列を通る。出力が処理を追い越すと、`logger_queue_limit`（既定 1000）を超えたメッセージは、捨てられる。

動かしていないもの: `syslog.local0` のような、syslog への出力。本書の環境には、syslog の仕組みがない。
