# Call history: look up records and recordings

"Apparently nobody picked up when a customer called around 3 o'clock yesterday." When someone says this, the call history is what you open. [Check the result in the call history](../basics/check-cdr.md) explained the basics of reading it on the screen. This page explains how a single call is recorded and how to retrieve records through the REST API.

## A single call consists of several legs

Each row of the call history is one call from the caller's point of view. Inside it are as many legs as the number of times MikoPBX rang a phone. If you retrieve through the API a call to queue 2010 in which Bob did not answer and Alice did, you see three legs.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr?limit=1&src_num=206&dst_num=2010' \
    | jq -c '.data.records[0] | {start, src_num, dst_num, disposition, totalDuration, totalBillsec}, (.records[] | {dst_num, disposition, duration, billsec})'
{"start":"2026-12-03 21:30:38.162","src_num":"206","dst_num":"2010","disposition":"ANSWERED","totalDuration":29,"totalBillsec":12}
{"dst_num":"2010","disposition":"NOANSWER","duration":9,"billsec":0}
{"dst_num":"205","disposition":"NOANSWER","duration":8,"billsec":0}
{"dst_num":"204","disposition":"ANSWERED","duration":12,"billsec":12}
```

The first line is the whole call: 29 seconds from when Carol (206) dialed 2010 until she hung up, of which 12 seconds were spent talking. The next three lines are the legs, which correspond to the wait after entering the queue, the ring to Bob, and the call with Alice. In the web interface, opening a row shows the other party and the recording for each leg.

| Field | Meaning |
|---|---|
| `disposition` | The result. `ANSWERED` if the call was answered, `NOANSWER` if not |
| `totalDuration`, `duration` | Seconds from the start of dialing until the call ends |
| `totalBillsec`, `billsec` | Seconds from when the call was answered until it ends |
| `linkedid` | An ID that groups the legs belonging to one call |

## Retrieve records by condition

You can add conditions to `/pbxcore/api/v3/cdr` with the following parameters.

| Parameter | Contents |
|---|---|
| `dateFrom`, `dateTo` | The start and end of the period |
| `src_num` | The caller's number |
| `dst_num` | The number that was called |
| `disposition` | The result (`ANSWERED`, `NOANSWER`, and so on) |
| `limit`, `offset` | The number of records to retrieve, and the number to skip |

You can count the calls that went unanswered on December 3 as follows.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr?dateFrom=2026-12-03&dateTo=2026-12-03&disposition=NOANSWER&limit=5' \
    | jq -c '.data.pagination'
{"total":5,"limit":5,"offset":0,"hasMore":false,"lastId":8}
```

## Retrieve recordings

A leg that has a recording comes with a URL for playback and a URL for download.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr?limit=1&disposition=ANSWERED&dst_num=205' \
    | jq '.data.records[0].records[0] | {recordingfile, download_url}'
{
  "recordingfile": "/storage/usbdisk1/mikopbx/astspool/monitor/2026/12/03/21/mikopbx-1796301086.17_93P357.webm",
  "download_url": "/pbxcore/api/v3/cdr:download?token=81f195dca01e0f7fb32e4ddb0548bc96"
}
```

`recordingfile` is the location of the recording file. Recordings are stored in WebM format under `/storage`, split into directories by year, month, day, and hour. Open `download_url` to download the file.

```console
$ curl -s -o call.webm -w '%{http_code} %{content_type} %{size_download}\n' \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr:download?token=81f195dca01e0f7fb32e4ddb0548bc96'
200 audio/webm 34185
```

**`download_url` and `playback_url` can be opened without an API key.** The browser's playback component cannot send an authentication header, so the design hands over the recording using only the `token` contained in the URL. The `token` becomes invalid after one hour, but until then anyone who knows the URL can listen to the recording. Keep this in mind when you paste the URL into chat or email.

## Delete records

In the web interface you can delete records one at a time with the trash button at the right end of the row. A deleted record cannot be restored. The setting that deletes recordings automatically after a set period is explained in [Storage: where recordings live and how long they are kept](../maintenance/storage.md).
