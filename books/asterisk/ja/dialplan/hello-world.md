# `Answer()` / `Playback()` / `Hangup()`: 最初のダイヤルプラン

電話機に何かを聞かせる、最も短いダイヤルプランを動かす。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

alice が `600` に発信すると、`hello-world` が聞こえる。ログには、三つのアプリケーションが実行された様子が残る。

```console
$ grep -E 'Executing|Playing' /var/log/asterisk/full
[Dec  7 12:54:59] VERBOSE[50324][C-00000001] pbx.c: Executing [600@internal:1] Answer("PJSIP/alice-00000000", "") in new stack
[Dec  7 12:54:59] VERBOSE[50324][C-00000001] pbx.c: Executing [600@internal:2] Playback("PJSIP/alice-00000000", "hello-world") in new stack
[Dec  7 12:54:59] VERBOSE[50324][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'hello-world.ulaw' (language 'en')
[Dec  7 12:55:00] VERBOSE[50324][C-00000001] pbx.c: Executing [600@internal:3] Hangup("PJSIP/alice-00000000", "") in new stack
```

## `Answer()`: 応答する

`Answer()` は、まだ応答していない電話に応答する。応答済みなら、何もしない。応答すると、電話機の側では通話が始まる。`Playback()` は、オプションを付けなければ、自分で応答するので、`Answer()` を書かなくても動く。それでも、ダイヤルプランのどこで応答するのかを残すために、`Answer()` を書いておく。

## `Playback()`: 音声ファイルを再生する

`Playback()` は、ファイル名から拡張子を除いた名前を引数に取る。ログの `Playing 'hello-world.ulaw' (language 'en')` は `/var/lib/asterisk/sounds/en/hello-world.ulaw` を再生したことを示す。同じ名前で複数の形式（`.ulaw`、`.gsm`、`.wav`）があれば、チャンネルのコーデックに合う形式が選ばれる。

`&` でつなげば、続けて再生できる。ファイルが存在しなければ、`Playback()` は失敗して、`${PLAYBACKSTATUS}` に `FAILED` が入る。

```console
$ bash -c "ls /var/lib/asterisk/sounds/en/ | grep -E '^(hello-world|demo-thanks|demo-instruct)\\.'"
demo-instruct.gsm
demo-instruct.ulaw
demo-thanks.gsm
demo-thanks.ulaw
hello-world.gsm
hello-world.ulaw
```

`Playback(hello-world&demo-thanks)` は、二つを続けて再生する。音声ファイルの一覧は `core show sounds` で出る。

## `Hangup()`: 切る

`Hangup()` は、通話を切る。ダイヤルプランの最後まで実行すると、Asterisk はチャンネルを自動的に切るので、末尾の `Hangup()` は省いても動く。ただし、書いておくと、そこで終わる意図が読み取れる。

## 動作を調べる `NoOp()` と `Verbose()`

ダイヤルプランの途中で変数の値や分岐の結果を確かめたいときは、`NoOp()` か `Verbose()` を使う。どちらも通話には何もせず、メッセージを出す。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()

exten => 603,1,NoOp(alice が 603 をダイヤルした)
 same => n,Verbose(1,この行は、verbose のレベルが 1 以上なら表示される)
 same => n,Hangup()
```

```console
$ grep -E 'NoOp|Verbose|verbose' /var/log/asterisk/full
[Dec  7 12:55:02] VERBOSE[50362][C-00000002] pbx.c: Executing [603@internal:1] NoOp("PJSIP/alice-00000001", "alice が 603 をダイヤルした") in new stack
[Dec  7 12:55:02] VERBOSE[50362][C-00000002] pbx.c: Executing [603@internal:2] Verbose("PJSIP/alice-00000001", "1,この行は、verbose のレベルが 1 以上なら表示される") in new stack
[Dec  7 12:55:02] VERBOSE[50362][C-00000002] app_verbose.c: この行は、verbose のレベルが 1 以上なら表示される
```

`NoOp()` は、何もしないアプリケーションで、引数が実行のログ（`Executing [603@internal:1] NoOp(...)`）に出る。`Verbose()` は、第一引数にメッセージを出すレベルを、第二引数にメッセージを書く。変数を引数に使うと、その値がログに出るので、ダイヤルプランの動作確認に使いやすい（[「変数」](variables.md)）。
