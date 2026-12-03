# 通話履歴: 記録と録音を調べる

「昨日の 3 時ごろ、お客さんからの電話に誰も出なかったらしい」。こう言われたときに開くのが通話履歴である。画面での基本の見方は[「通話履歴で結果を確かめる」](../basics/check-cdr.md)で説明した。ここでは一件の通話がどう記録されているかと、REST API での取り出し方を説明する。

## 一件の通話は、いくつかの区間でできている

通話履歴の一行は発信者から見た一回の通話である。その中には MikoPBX が電話機を呼び出した回数だけの区間が入っている。キュー 2010 にかけて、Bob が出ず、Alice が出た通話を API で取り出すと、三つの区間が見える。

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr?limit=1&src_num=206&dst_num=2010' \
    | jq -c '.data.records[0] | {start, src_num, dst_num, disposition, totalDuration, totalBillsec}, (.records[] | {dst_num, disposition, duration, billsec})'
{"start":"2026-12-03 21:30:38.162","src_num":"206","dst_num":"2010","disposition":"ANSWERED","totalDuration":29,"totalBillsec":12}
{"dst_num":"2010","disposition":"NOANSWER","duration":9,"billsec":0}
{"dst_num":"205","disposition":"NOANSWER","duration":8,"billsec":0}
{"dst_num":"204","disposition":"ANSWERED","duration":12,"billsec":12}
```

一行目が通話の全体で、Carol（206）が 2010 にかけてから切るまでが 29 秒、そのうち話していたのが 12 秒である。続く三行が区間で、キューに入ってからの待ち、Bob の呼び出し、Alice との通話にあたる。管理画面では行を開くと区間ごとの相手と録音が表示される。

| フィールド | 意味 |
|---|---|
| `disposition` | 結果。応答されたら `ANSWERED`、されなければ `NOANSWER` |
| `totalDuration`、`duration` | かけ始めてから切れるまでの秒数 |
| `totalBillsec`、`billsec` | 応答されてから切れるまでの秒数 |
| `linkedid` | 一件の通話に属する区間をまとめる ID |

## 条件を付けて取り出す

`/pbxcore/api/v3/cdr` には次のパラメータで条件を付けられる。

| パラメータ | 内容 |
|---|---|
| `dateFrom`、`dateTo` | 期間の始まりと終わり |
| `src_num` | 発信者の番号 |
| `dst_num` | 着信先の番号 |
| `disposition` | 結果（`ANSWERED`、`NOANSWER` など） |
| `limit`、`offset` | 取り出す件数と、読み飛ばす件数 |

12 月 3 日に応答されなかった通話の件数は、次のように数えられる。

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr?dateFrom=2026-12-03&dateTo=2026-12-03&disposition=NOANSWER&limit=5' \
    | jq -c '.data.pagination'
{"total":5,"limit":5,"offset":0,"hasMore":false,"lastId":8}
```

## 録音を取り出す

録音のある区間には再生用と取得用の URL が付いている。

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr?limit=1&disposition=ANSWERED&dst_num=205' \
    | jq '.data.records[0].records[0] | {recordingfile, download_url}'
{
  "recordingfile": "/storage/usbdisk1/mikopbx/astspool/monitor/2026/12/03/21/mikopbx-1796301086.17_93P357.webm",
  "download_url": "/pbxcore/api/v3/cdr:download?token=81f195dca01e0f7fb32e4ddb0548bc96"
}
```

`recordingfile` は、録音のファイルの場所である。録音は `/storage` の下に、年、月、日、時のディレクトリに分けて WebM の形式で置かれる。`download_url` を開くと、そのファイルが取得できる。

```console
$ curl -s -o call.webm -w '%{http_code} %{content_type} %{size_download}\n' \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr:download?token=81f195dca01e0f7fb32e4ddb0548bc96'
200 audio/webm 34185
```

**`download_url` と `playback_url` は API キーを付けなくても開ける。** ブラウザの再生の部品は認証のヘッダーを送れないので、URL に含まれる `token` だけで録音を渡す作りになっている。`token` は 1 時間で無効になるが、そのあいだは URL を知っている人なら誰でも録音を聞ける。URL をチャットやメールに貼るときは、その点を踏まえる。

## 記録を消す

管理画面では行の右端のごみ箱のボタンで一件ずつ消せる。消した記録は元に戻せない。録音を一定の期間で自動的に消す設定は、[「ストレージ: 録音の置き場所と保存期間」](../maintenance/storage.md)で説明する。
