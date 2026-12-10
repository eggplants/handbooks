# Traffic: 通信を記録して証拠にする

所見には「`Server` ヘッダーに実装の名前が出ている」と書いてある。証拠の欄には、ワーカーが貼った `curl` の出力がある。だが、その出力がいつ、どの標的から、どんな要求に対して返ったのかは、貼られた文字列を読んでも分からない。ARTEX は、エージェントが送った HTTP のやり取りを、そのまま記録できる。記録があれば、所見の証拠を、貼られた文字列ではなく、実際の要求と応答で示せる。

## 記録をオンにする

通信の記録は既定ではオフである。サイドバーの「System settings」にある「Traffic Capture」をオンにする（[「System settings: 全体の既定値」](../system/settings.md)）。オンにすると、ワーカーが実行するコマンドの HTTP の通信が、記録用のプロキシを通って保存され、`traffic_search`、`traffic_get`、`traffic_blob` のツールと、プロキシの案内が、エージェントに渡される。切り替えると、エージェントは作り直されて、すぐに反映される。オフのあいだは、エージェントの通信は記録されず、エージェントにも、プロキシやトラフィックのツールは渡らない。

記録用のプロキシは ARTEX に組み込まれた go-mitmproxy で、起動のときから 8788 番で待ち受けている。スイッチをオンにすると、エージェントが、それを使い始める。スイッチがオフでも、このプロキシに届いた通信は記録される（[「アクセスの制限: バインドアドレスと CORS」](../ops/network.md)）。

```console
$ docker logs artex 2>&1 | grep -E 'traffic\]|capture proxy'
2026/12/09 20:30:48 [traffic] recording proxy on :8788 (set HTTP_PROXY=http://127.0.0.1:8788 + trust _ca CA)
2026/12/09 20:30:48 [mcp] browser MCP capture proxy configuration removed
2026/12/09 21:42:16 [mcp] browser MCP capture proxy attached: http://127.0.0.1:8788 (CA /app/data/traffic/_ca/mitmproxy-ca-cert.pem)
```

一行目は起動の直後、三行目はスイッチをオンにした直後である。

ワーカーがコマンドを実行するとき、ARTEX は環境変数に、`HTTP_PROXY`、`HTTPS_PROXY`、`ALL_PROXY`（小文字の同名のものを含む）、`NODE_USE_ENV_PROXY=1` を足す。HTTPS を読むために、プロキシの CA 証明書も `SSL_CERT_FILE`、`CURL_CA_BUNDLE`、`REQUESTS_CA_BUNDLE`、`GIT_SSL_CAINFO`、`NODE_EXTRA_CA_CERTS` で渡す。経路を環境変数で決めているので、`curl` や Python の `requests` のような、環境変数に従うコマンドの通信は記録される。環境変数を無視するコマンドや、HTTP でない通信（`nmap` の走査など）は記録されない。記録の対象は標的への HTTP の通信で、LLM への通信は含まれない（ここまでは、ソースの記述による。`curl` が記録されることは、実機で確かめた）。

## 記録を見る

サイドバーの「Traffic」を開くと、記録した通信が、すべてのタスクを混ぜて並ぶ。

![Traffic のページ。右上に Recording の印とプロキシのアドレス、表に acme-shop への GET が一件並ぶ](../images/screen-traffic.png)

右上の印は記録中なら「Recording」とプロキシのアドレス、記録していなければ「Stopped」である。表の列は時刻、ホスト、メソッド、URL、ステータスコード、content-type、応答の長さである。

表の上の部品は次のとおりである。

| 部品 | 働き |
|---|---|
| Select target… | 記録のあるホストを、パケット数つきで一覧する。チェックを付けた複数のホストの記録を、まとめて消せる |
| host… | ホスト名を書いて、表を絞り込む |
| Search all | URL、メソッド、種別、ステータスコードを横断して検索する |
| All methods | メソッドで絞る |
| Advanced filters | 応答の本文のキーワード（3 文字以上）、パス、ステータスコード、応答の長さ（最小と最大のバイト数）で絞る |
| Delete this target | 「host…」に書いた文字列を含むホストの記録を、すべて消す |
| Purge all | 絞り込みと関係なく、記録をすべて消して、保存領域を詰める |

行を押すと、右から詳細が開く。

![行の詳細。Request と Response の二つのタブがあり、Request には、GET の行、Host、User-Agent、Accept、Proxy-Connection が行番号つきで並ぶ](../images/screen-traffic-detail.png)

要求と応答は、生の HTTP のまま、行番号つきで出る。右上のアイコンで、折り返しの切り替えと、コピーができる。この要求の `User-Agent: curl/7.88.1` と `Proxy-Connection: Keep-Alive` は、ワーカーの `curl` が環境変数のプロキシを通って送ったことの跡である。

「Purge all」と「Delete this target」には、確認のダイアログが出る。「Purge all」を押すと、「Purged N traffic entries, freed … of storage」のように、消した件数と、空いた容量が通知される。

## 所見に結びつける

記録は結びつけて初めて、所見の証拠になる。結びつけ方は二つある。

一つは、Traffic のページからである。表の左端のチェックボックスで行を選び、表の上の「Link to finding」を押すと、所見を選ぶダイアログが開く。選んだ件数はその左の「N traffic entries selected」に出る。

![Link to vulnerability のダイアログ。検索欄と、所見が番号つきで並び、下に Previous page、Next page、Cancel、Confirm link がある](../images/screen-traffic-link.png)

所見を選んで「Confirm link」を押すと、「Linked 1 traffic items to vulnerability #12」と通知が出る。

もう一つは、所見の詳細ページからである。「Linked traffic」の右の「Link traffic」を押すと、ホスト、メソッド、キーワードで通信を絞り、複数を選べる画面が開く。選びはページをまたいで残る。

結びつけると、詳細ページの「Linked traffic」に、結びつけた通信が並ぶ。

![Linked traffic の欄。1 番目の Supporting evidence として、GET の 200 の通信が出て、View raw、Edit description、上下の矢印、Unlink のボタンがある](../images/screen-finding-linked-traffic.png)

通信ごとに、用途（Role）、説明、順序を付けられる。用途は次の四つである。

| 用途 | 使いどころ |
|---|---|
| Baseline comparison | 問題のない、基準の要求と応答。比べる相手 |
| Vulnerability proof | 問題を示す要求と応答 |
| Supplementary verification | 補足の確認のための要求と応答 |
| Supporting evidence | 上のどれにも当てはまらない、裏づけ。Traffic のページから結びつけると、最初はこの用途になる |

「Edit description」で、その通信が結論をどう支えるかを書く。上下の矢印で、再現する順に並べる。「View raw」は結びつけた時点の要求と応答を、生のまま開く。「Unlink」は結びつけを外す。所見の一覧の行には「1 traffic evidence items」のように、結びつけた件数が出る。

通信を結びつけると、所見の証拠のバージョンが上がる（この例では、`evidence_version` が 0 から 1 になった）。詳細な報告書が書かれたあとに結びつけると、報告書に、書き直しが要る印が付く（[「レポート: 所見ごとの報告書」](reports.md)）。

人に頼らず、`reporter` に結びつけさせることもできる。「System settings」の「Automatic Agent Traffic Binding」をオンにすると、報告書を書くエージェントが、既存の通信を照らして、関連するものを結びつけてから書く。既定ではオフで、通信を調べる分だけ、トークンの使用量が増える。

## 結びつけた証拠は残る

結びつけた通信は記録とは別の保管場所に、その時点のまま複製される。「Purge all」で記録を消しても、結びつけた証拠は消えない。

```console
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/traffic/all
{"deleted":1,"reclaimed":132280}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/exploration/findings/12/traffic \
    | jq -c '.bindings[0] | {role, url: .snapshot.url, method: .snapshot.method, status: .snapshot.status}'
{"role":"supporting","url":"http://acme-shop:8080/","method":"GET","status":200}
$ docker exec artex find /app/data/evidence -type f
/app/data/evidence/blobs/9f/9f9d58bdae5bf898994d4ed73560bb5829dd710357e87f425cab00ec33ea0eb3.bin
/app/data/evidence/blobs/e3/e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.bin
```

複製は `data/evidence/blobs/` に、内容の SHA-256 を名前にしたファイルで置かれる。二つ目は空の本文の SHA-256 である。この要求には、本文がなかった。所見の書き出しで、分割の形式を選ぶと、結びつけた通信の元データが、`evidence/` の下に入る。

## 知っておくこと

記録は伏せ字なしで、すべて保存される。ヘッダーや本文に含まれる認証情報も、そのまま残る（ソースの記述による）。記録は `data/traffic/` と `data/evidence/` に置かれる。所見に結びつけた通信のヘッダーは、PostgreSQL の `traffic_evidence_snapshots`（`req_head` と `resp_head`）にも入る。これらは秘密を含むデータとして扱う。バックアップや受け渡しの手順は、[「データとバックアップ」](../ops/backup.md)にある。

`data/traffic/_ca/` には記録用の CA の証明書と、秘密鍵（`mitmproxy-ca.pem`）が置かれる。検証環境のコンテナの中では、この鍵のファイルは、`-rw-r--r--` の、誰でも読める権限だった。ソースには、この CA を OS の信頼の一覧に入れる処理は見当たらない。ワーカーが起動するコマンドには、環境変数で渡される。

記録用のプロキシは標的の証明書を検証しない設定になっている（ソースの `SslInsecure: true`）。標的が自己署名の証明書でも記録できる反面、途中の経路が差し替えられても気づけない。

本文が 256 KiB を超えるものは、索引の外の別ファイルに保存され、本文の検索の索引に入るのは、1 件につき 4 MiB までである（ソースの定数による）。記録を長く残すと、`data/traffic/` は大きくなる。不要になったら、「Purge all」で消す。
