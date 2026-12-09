# キューの調整

担当者の数が増えて、鳴らす順番や、待たせる時間、待たせすぎたときの逃がし方を決める必要が出てきた。

## 戦略: 誰を鳴らすか

`strategy` は、複数の使えるメンバーのうち、誰を鳴らすかを決める。

| 戦略 | 動作 |
|---|---|
| `ringall` | 使えるメンバー全員を、同時に鳴らす |
| `leastrecent` | 最後に電話を受けてから、最も時間がたっているメンバーを鳴らす |
| `fewestcalls` | 受けた電話の数が最も少ないメンバーを鳴らす |
| `random` | ランダムに選ぶ |
| `rrmemory` | メンバーを順に（ラウンドロビンで）鳴らす。前回の続きから始める |
| `linear` | `queues.conf` に書いた順に鳴らす |
| `wrandom` | ペナルティを重みにして、ランダムに選ぶ |

担当者の電話機を同時に全部鳴らす `ringall` は、小さなチームでは分かりやすい。人数が増えたら、一人ずつ順に鳴らす `leastrecent`、`rrmemory`、`fewestcalls` のほうが負担を公平にできる。

## 待たせる時間と待たせすぎたとき

`Queue()` の最後の引数がキューで待たせる上限の秒数である。上限を過ぎると、`${QUEUESTATUS}` が `TIMEOUT` になって、次の行へ進む。次の例は、その行で `TIMEOUT` かどうかを見て、案内を流して切る枝へ進む。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Queue(support,t,,,10)
 same => n,GotoIf($["${QUEUESTATUS}" = "TIMEOUT"]?timeout)
 same => n,Hangup()
 same => n(timeout),Playback(vm-goodbye)
 same => n,Hangup()
```

```console
$ grep -E 'Executing' /var/log/asterisk/full | sed 's/.*Executing //; s/("PJSIP[^"]*", /(/; s/ in new stack//'
[600@internal:1] Answer("")
[600@internal:2] Queue("support,t,,,10")
[600@internal:3] GotoIf("1?timeout")
[600@internal:5] Playback("vm-goodbye")
[600@internal:6] Hangup("")
```

誰も出ないまま、10 秒で `Queue()` が終わり、`TIMEOUT` の枝（`vm-goodbye`）へ進んだ。待たせすぎたかけてきた人を、別の窓口へ回す、案内を流して切る、といった処理を、この枝に書く。`QUEUESTATUS` には、ほかに、`FULL`（`maxlen` に達した）、`JOINEMPTY`（メンバーがいない）、`LEAVEEMPTY`（待っているあいだにメンバーがいなくなった）、`JOINUNAVAIL`、`LEAVEUNAVAIL`（メンバーが使えない状態で、入れなかった、または抜けた）、`CONTINUE`、`WITHDRAW` がある（`core show application Queue` に一覧がある）。

## 待っているあいだの案内

待っている人に、順番や待ち時間を定期的に知らせる設定がある。

| 項目 | 内容 |
|---|---|
| `announce-frequency` | 順番や待ち時間を知らせる間隔（秒）。0 は知らせない |
| `announce-holdtime` | 待ち時間の予想（`yes`、`no`、`once`）を告げるか |
| `announce-position` | 順番（「あなたは 3 番目です」）を告げるか |
| `periodic-announce` | 定期的に流す案内の音声ファイル |
| `periodic-announce-frequency` | 案内の間隔 |
| `musiconhold` | 待っているあいだに流す保留音の種類 |

案内の言葉は言語ごとの音声（`queue-thereare`、`queue-callswaiting` など）から組み立てられる。日本語の音声パッケージがこれらを持つかは `ja` ディレクトリを調べて確かめる。

## 待ち行列のルール: `queuerules.conf`

待たせる時間が長くなるほど、メンバーの範囲を広げる（ペナルティの高いメンバーも鳴らす）、というルールを、`queuerules.conf` に書ける。`Queue()` に渡す `QUEUE_RAISE_PENALTY` や、`penaltychange` で、時間経過とともに、鳴らす対象を広げる。複雑な運用の設定なので、動かして確かめていない。

## `Local` チャンネルでメンバーを書く

メンバーに、電話機の `endpoint`（`PJSIP/bob`）のかわりに、`Local/100@internal` を書く方法がある。メンバーの電話を鳴らす前後に、ダイヤルプランで処理（記録、時間帯の判定、複数の電話の同時呼び出し）を挟める（[「`Local` チャンネル: 一つの呼び出しを二つに分ける」](../dialplan-advanced/local-channels.md)）。メンバーの状態は、`Local` の向こうの電話機の状態が、そのまま伝わらないので、`member => Local/100@internal,0,Bob,hint:100@internal` のように、状態を見るヒントを足す（[「ヒントと内線の状態」](../device-states/hints.md)）。
