# コールファイル: ファイルを置いて発信する

毎朝 9 時に、当番の人の電話に、「朝の確認です」と案内を流したい。スクリプトから、一つファイルを書くだけで、Asterisk に発信させたい。コールファイルは発信の指示を、一つのテキストファイルに書き、`/var/spool/asterisk/outgoing` に置く。`pbx_spool` モジュールがそのディレクトリを監視して、発信する。

## 書き方

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

コールファイルは `項目: 値` の行を並べたファイルで、`Channel` が必須である。

```text
Channel: PJSIP/alice
CallerID: "Reminder" <5550100>
WaitTime: 15
MaxRetries: 1
RetryTime: 60
Context: internal
Extension: 600
Priority: 1
Archive: yes
```

| 項目 | 内容 |
|---|---|
| `Channel` | 発信先。`Dial()` の宛先と同じ書き方で、一つだけ書ける |
| `CallerID` | 発信者番号 |
| `WaitTime` | 応答を待つ秒数 |
| `MaxRetries` | 応答がなかったときの、やり直しの回数 |
| `RetryTime` | やり直しまでの待ち時間（秒） |
| `Context`、`Extension`、`Priority` | 相手が応答したら、実行するダイヤルプラン |
| `Application`、`Data` | ダイヤルプランのかわりに、アプリケーションを直接実行する指定 |
| `Archive` | `yes` なら、完了したファイルを `outgoing_done` に残す |

## ファイルを置く

**コールファイルは書きかけの状態で `outgoing` に置かない。** Asterisk はディレクトリに現れたファイルを、すぐに読むので、書き込み途中のファイルを読んで、壊れた指示で発信してしまう。別の場所に書き上げて、`mv` で、同じファイルシステムの中を移動する（`mv` は、ファイルを一度に、現れさせる）。

置く前に、ファイルの所有者を Asterisk を動かすユーザー（ここでは `asterisk`）にする。Asterisk は試行の記録と結果を、このファイルに書き足すからである。

```console
$ chown asterisk:asterisk /tmp/reminder.call
$ mv /tmp/reminder.call /var/spool/asterisk/outgoing/
```

```console
$ ls /var/spool/asterisk/outgoing /var/spool/asterisk/outgoing_done
/var/spool/asterisk/outgoing:

/var/spool/asterisk/outgoing_done:
reminder.call
$ bash -c "grep -E 'Executing|answered' /var/log/asterisk/full | sed 's/.*Executing //; s/.*dial.c: //; s/ in new stack//'"
PJSIP/alice-00000000 answered
[600@internal:1] Answer("PJSIP/alice-00000000", "")
[600@internal:2] Playback("PJSIP/alice-00000000", "hello-world")
[600@internal:3] Hangup("PJSIP/alice-00000000", "")
$ grep Status /var/spool/asterisk/outgoing_done/reminder.call
Status: Completed
```

alice の電話が自動で応答し、`600@internal` の `hello-world` が再生された。完了したファイルは `outgoing_done` へ移り、末尾に `Status: Completed` が付いた。

## 応答がないとき

登録していない bob に発信させると、呼び出しに失敗する。`RetryTime` の 5 秒おきに、やり直しを `MaxRetries` の回数だけ繰り返してから、あきらめる。

```text
Channel: PJSIP/bob
WaitTime: 3
MaxRetries: 1
RetryTime: 5
Context: internal
Extension: 600
Priority: 1
Archive: yes
```

```console
$ chown asterisk:asterisk /tmp/fail.call
$ mv /tmp/fail.call /var/spool/asterisk/outgoing/
```

```console
$ grep -E 'StartRetry|Status' /var/spool/asterisk/outgoing_done/fail.call
StartRetry: 888 1 (1796833817)
StartRetry: 888 2 (1796833822)
Status: Expired
```

最初の試行（`StartRetry: ... 1`）と、やり直し（`... 2`）のあと、`Status: Expired` で終わった。

**Asterisk が書き込めないコールファイルでは、やり直しが止まらない。** 試行の回数は、Asterisk がファイルに書き足す行をもとに数えられる。root が作ったファイルを `chown` せずに置くと、`asterisk` ユーザーは書き足せないので、回数が進まない。この環境で試すと、ログに `Unable to set utime on ...: Operation not permitted` の警告が出て、1 回目の試行が `RetryTime` の 5 秒おきに繰り返された。相手が応答した場合も、`Status` の行が付かない。

## ディレクトリの権限

`outgoing` ディレクトリに書き込める人は、誰でも、PBX に発信を依頼できる。`pbx_spool` は、ディレクトリがなければ、`0777` から、プロセスの `umask` を引いた権限で作る（`pbx/pbx_spool.c` の `ast_mkdir()`）。`umask 022` で Asterisk を起動し直して、新しく作られたディレクトリの権限を確かめる。

```console
$ bash -c 'umask 022; asterisk; sleep 4; stat -c "%A %U" /var/spool/asterisk/outgoing'
drwxr-xr-x asterisk
```

`asterisk` ユーザーだけが書き込める権限になった。発信を依頼するプログラムが、別のユーザーで動くなら、グループを揃えて、`chmod 770` などで権限を与える。`umask` が `000` の環境で起動すると、このディレクトリが、誰でも書き込める `drwxrwxrwx` になる。`umask` を確かめてから起動する。
