# `queue_log`: キューの統計

「先週のサポートの電話は、何本かかってきて、何本に出られたのか」。キューは通話の出来事を `queue_log` に書き出す。これを集計すると、応答率や待ち時間が分かる。

## 一本の電話の記録

bob と carol のキューに、alice が電話をかけて、carol が出て、通話が終わるまでを記録する。

```console
$ cat /var/log/asterisk/queue_log
1796617797|1796617797.0|support|NONE|ENTERQUEUE||alice|1
1796617800|1796617797.0|support|PJSIP/carol|CONNECT|3|1796617797.1|3
1796617803|1796617797.0|support|PJSIP/carol|COMPLETECALLER|3|3|1
```

一行が一つの出来事で、`|` で区切った欄からなる。

| 欄 | 内容 |
|---|---|
| 1 | 出来事が起きた時刻（UNIX 時間） |
| 2 | 通話の識別子（`Uniqueid`） |
| 3 | キューの名前 |
| 4 | メンバー（`NONE` は、メンバーが関係しない出来事） |
| 5 | 出来事の名前 |
| 6 以降 | 出来事ごとの追加の情報 |

この通話は三つの行になった。

- `ENTERQUEUE`: かけてきた人（`alice`）がキューに入った。末尾の `1` は待ち行列の位置である。
- `CONNECT`: メンバー（`carol`）につながった。欄 6 は、待った秒数、欄 8 は、メンバーを鳴らしていた秒数である。
- `COMPLETECALLER`: かけてきた人が先に切って、通話が終わった。欄 6 は、待った秒数、欄 7 は、通話した秒数、欄 8 は、入ったときの待ち行列の位置である。メンバーが先に切ったときは、`COMPLETEAGENT` になる。

## 出来事の名前

| 出来事 | 意味 |
|---|---|
| `ENTERQUEUE` | かけてきた人が、キューに入った |
| `CONNECT` | メンバーにつながった |
| `COMPLETECALLER`、`COMPLETEAGENT` | 通話が終わった（切った側で名前が決まる） |
| `ABANDON` | つながる前に、かけてきた人が諦めて切った |
| `RINGNOANSWER` | メンバーを鳴らしたが、出なかった |
| `EXITWITHTIMEOUT` | キューで待つ上限の時間を過ぎて、抜けた |
| `PAUSE`、`UNPAUSE` | メンバーが、一時停止、再開した |
| `ADDMEMBER`、`REMOVEMEMBER` | メンバーが、キューに追加された、削除された |

## 集計の例

`awk` で、メンバーごとの、受けた電話の数を数える。

```console
$ bash -c "awk -F'|' '\$5==\"CONNECT\"{n[\$4]++} END{for(a in n) print a, n[a]}' /var/log/asterisk/queue_log"
PJSIP/carol 1
```

## 保存先

既定では `/var/log/asterisk/queue_log` のファイルに書かれる。大規模な運用ではデータベースに書かせて、集計に SQL を使う（[「通話記録とキューのログをデータベースに書く」](../database/cdr.md)）。ログのローテーションは `logger.conf` の `queue_log` の設定で行う（[「`logger.conf`: ログの出力先と種類」](../logging/logger.md)）。

24.0.0 の更新で、MySQL と MariaDB のデータベースに書く場合の、`queue_log` の `time` 列が `DATETIME` から `DATETIME(6)` に変わった。Asterisk は、マイクロ秒の精度の時刻を書いているのに、これまでの列は、秒までしか保存していなかったためである。この変更で、表を作り直す ALTER が走り、大きな表では、変更の間、書き込みが待たされる。PostgreSQL は影響を受けない（出典: 24.0.0 の ChangeLog）。
