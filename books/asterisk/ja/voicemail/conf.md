# `voicemail.conf`: メールボックスを作る

alice、bob、carol の三人に、メールボックスを作る。まず `voicemail.conf` を書く。

## 設定ファイルを書く

```ini
; /etc/asterisk/voicemail.conf
[general]
format=wav
serveremail=asterisk@pbx.example.com
attach=no
maxsecs=60
minsecs=2

[default]
100 => 1234,Alice,alice@example.com
200 => 1234,Bob,bob@example.com
300 => 1234,Carol,carol@example.com
```

`voicemail.conf` は、三つの部分でできている。

- `[general]`: ボイスメール全体の設定
- `[zonemessages]`: 受信時刻を読み上げるときの、タイムゾーンと書式（省略可）
- `[default]` のような、そのほかのセクション: メールボックスを並べる、ボイスメールのコンテキスト

`[general]` に書いた項目の意味は次のとおりである。

| 項目 | 内容 |
|---|---|
| `format` | 録音ファイルの形式。`wav`（無圧縮）、`wav49`（GSM を WAV に入れた形式）、`gsm` など。`wav49\|gsm\|wav` のように縦棒でつなぐと、複数の形式で保存する |
| `serveremail` | 通知メールの差出人 |
| `attach` | 通知メールに録音を添付するか |
| `maxsecs` | 一つのメッセージの最大の長さ（秒） |
| `minsecs` | これより短いメッセージは、保存しない。サンプルでは、既定は制限なしである |

メールボックスは `番号 => パスワード,名前,メールアドレス` の形で書く。四つ目に、ポケットベル用のアドレスを、五つ目に、そのメールボックス専用の設定（`attach=no\|tz=central` のように縦棒で区切る）を書ける。メールボックスは番号だけでは区別されず、`番号@コンテキスト`（`200@default`）の形で、Asterisk のほかの設定から参照される。

`make samples` が置く `voicemail.conf` には、`1234 => 4242,Example Mailbox,root@localhost` という見本のメールボックスがある。実際に使う PBX では見本を消して、パスワードを見本のままにしない。

## 反映して確かめる

```console
$ asterisk -rx 'module reload app_voicemail.so'
Module 'app_voicemail.so' reloaded successfully.
$ asterisk -rx 'voicemail show users'
Context    Mbox  User                      Zone       NewMsg
default    100   Alice                                     0
default    200   Bob                                       0
default    300   Carol                                     0
3 voicemail users configured.
```

`voicemail show users` は、定義されたメールボックスと、聞いていない新着の数（`NewMsg`）を一覧する。`[zonemessages]` に書いたタイムゾーンの設定は、`voicemail show zones` で確かめられる。このファイルでは何も定義していないので、「定義されたゾーンがない」と表示されて、コマンドは失敗する。

メッセージの保存先は `/var/spool/asterisk/voicemail/<コンテキスト>/<番号>/` である。録音のあと、実際のファイルを確かめる（[「`VoiceMail()` と `VoiceMailMain()`: 留守番電話を使う」](dialplan.md)）。
