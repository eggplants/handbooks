# AMI: TCP で PBX を操作する

PBX の通話の状態を、ほかのシステムに、リアルタイムで伝えたい。受付の画面に、「alice が通話中」と出したい。外のプログラムから、電話をかけさせたい。AMI は TCP の接続一本で、命令（Action）と、出来事（Event）をやり取りする。

## 有効にする

AMI は既定では無効である。`manager.conf` に、有効にする設定と、ユーザーを書く。

```ini
; /etc/asterisk/manager.conf
[general]
enabled = yes
port = 5038
bindaddr = 127.0.0.1

[admin]
secret = ami-secret-1
deny = 0.0.0.0/0.0.0.0
permit = 127.0.0.1/255.255.255.255
read = system,call,log,verbose,command,agent,user,config,reporting
write = system,call,command,originate,reporting
```

| 項目 | 内容 |
|---|---|
| `enabled` | AMI を有効にする。サンプルでは `no` である |
| `bindaddr` | 待ち受けるアドレス。**サンプルの既定は `0.0.0.0`（すべてのアドレス）で、そのままだと、ネットワークのどこからでも接続できる。** 同じマシンから使うなら、`127.0.0.1` にする |
| `[admin]` | ユーザーの名前 |
| `secret` | パスワード |
| `deny`、`permit` | 接続を許す、拒否する送信元。先に全部を拒否して、必要なアドレスだけ許す |
| `read` | このユーザーが受け取れる Event の種類 |
| `write` | このユーザーが実行できる Action の種類 |

`read` と `write` は必要なものだけを与える。たとえば、通話の状態を見るだけのプログラムには、`read = call` だけで、`write` は与えない。

```console
$ asterisk -rx 'manager show settings' | head -n 6

Global Settings:
----------------
  Manager (AMI):             Yes
  Web Manager (AMI/HTTP):    No
  TCP Bindaddress:           127.0.0.1:5038
$ asterisk -rx 'manager show users'

username
--------
admin
-------------------
1 manager users configured.
```

## 接続して命令を送る

AMI のメッセージは `項目: 値` の行を並べ、空行で終わる、テキストである。`nc` で、接続して、ログイン、状態の取得、CLI のコマンドの実行、切断を行う。

```console
$ bash -c "printf 'Action: Login\r\nUsername: admin\r\nSecret: ami-secret-1\r\n\r\nAction: CoreStatus\r\n\r\nAction: Command\r\nCommand: core show uptime\r\n\r\nAction: Logoff\r\n\r\n' | nc -q 2 127.0.0.1 5038"
Asterisk Call Manager/13.0.0
Response: Success
Message: Authentication accepted

Event: FullyBooted
Privilege: system,all
Uptime: 22
LastReload: 0
Status: Fully Booted

Response: Success
CoreStartupDate: 2026-12-07
CoreStartupTime: 13:40:16
CoreReloadDate: 2026-12-07
CoreReloadTime: 13:40:38
CoreCurrentCalls: 0
CoreProcessedCalls: 0

Response: Success
Message: Command output follows
Output: System uptime: 22 seconds
Output: Last reload: 0 seconds

Response: Goodbye
Message: Thanks for all the fish.
```

最初の行 `Asterisk Call Manager/13.0.0` は AMI のプロトコルのバージョンである。`Action: Login` で認証し、`Response: Success` が返る。`CoreStatus` は、起動時刻と、通話数を返す。`Command` は、CLI のコマンドを実行して、`Output:` の行で結果を返す。

## 電話をかけさせる: `Originate`

`Originate` は、電話をかけさせる Action である。`Channel` に宛先、`Application` に、応答したら実行するアプリケーションを指定する。このとき、受け取る Event を `call` に絞る。

```console
$ bash -c "(printf 'Action: Login\r\nUsername: admin\r\nSecret: ami-secret-1\r\nEvents: call\r\n\r\n'; sleep 0.5; printf 'Action: Originate\r\nChannel: PJSIP/alice\r\nApplication: Playback\r\nData: hello-world\r\nCallerID: Reminder <5550100>\r\nTimeout: 15000\r\nAsync: true\r\nActionID: orig-1\r\n\r\n'; sleep 6; printf 'Action: Logoff\r\n\r\n') | nc -q 8 127.0.0.1 5038 | grep -E '^(Response|Event|Message|ActionID|ChannelStateDesc|Application)' | cut -c1-80"
Response: Success
Message: Authentication accepted
Response: Success
ActionID: orig-1
Message: Originate successfully queued
Event: Newchannel
ChannelStateDesc: Down
Event: NewCallerid
ChannelStateDesc: Down
Event: NewConnectedLine
ChannelStateDesc: Down
Event: DialBegin
Event: Newstate
ChannelStateDesc: Ringing
Event: DeviceStateChange
Event: DialState
Event: OriginateResponse
ActionID: orig-1
Response: Success
Application: Playback
Event: Newstate
ChannelStateDesc: Up
Event: DialEnd
Event: DeviceStateChange
Event: Hangup
ChannelStateDesc: Up
Event: DeviceStateChange
Response: Goodbye
Message: Thanks for all the fish.
```

`Originate successfully queued`（命令を受け付けた）のあと、`Newchannel`（チャンネルができた）、`Newstate`（`Ringing`、`Up`）、`OriginateResponse`（発信の結果）、`Hangup`（切れた）の順に、Event が流れた。`ActionID` は、命令に、プログラム側が付ける目印で、返事の `Response` に、同じ値が付くので、どの命令の返事かを区別できる。

## 使いどころと注意

AMI は受付の画面（通話の状態の表示）、クリックして発信する機能、通話の記録の連携に使われる。多くの言語に、AMI のライブラリがある。

**AMI の認証はパスワードと、接続元のアドレスだけである。** 暗号化されていないので、ネットワークをまたぐときは、TLS（`manager.conf` の `tlsenable`）か、VPN を使う。`write` に `system` や `command` を与えると、PBX を止める、設定を読み直す、といった操作ができる。`originate` を与えると、外線へ発信させられるので、料金の発生する不正利用の入口になる。

AMI を、HTTP で使うこともできる（`http.conf` と `manager.conf` の `webenabled`）。ただし、新しく作る外部アプリケーションには、ARI が勧められる（[「ARI」](../ari/README.md)）。
