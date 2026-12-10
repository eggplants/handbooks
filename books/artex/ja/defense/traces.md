# ARTEX が標的に残すもの

標的の `acme-shop` と同じネットワークの空間に、パケットを取るコンテナを置いて、ARTEX のワーカーに、最上位ページを一度だけ読ませた。届いた要求は二つで、どちらも `GET /` だった。ヘッダーを並べると、ARTEX という文字列は、どこにもなかった。

## 観察の準備

`ss` と `tcpdump` を、ARTEX のイメージに足した、使い捨てのイメージを作る。標的や ARTEX のコンテナには何も入れない。パケットを取るコンテナは、`--net container:` で、相手のコンテナとネットワークの空間を共有する。

```console
$ cat Dockerfile
FROM artex:0.3.15-global.1
USER root
ENTRYPOINT []
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 tcpdump \
    && rm -rf /var/lib/apt/lists/*
$ docker build -q -t forensics .
```

標的は本書の検証用の `acme-shop` で、8080 番を待ち受ける。ARTEX のワーカーには [「モデルなしで画面と流れを確かめる」](../recipes/stub-llm.md)の台本で、最上位ページを読ませた。台本は Bash の `curl` を一度だけ使う。今回は `WebFetch` を一度呼ぶ行を足した。足し方はその記事の「台本を書き換える」の節にある。

```console
$ docker run --rm --net container:acme-shop --cap-add NET_RAW forensics \
    tcpdump -nli eth0 -A -s0 'tcp dst port 8080 and tcp[tcpflags] & tcp-push != 0' \
    | grep -aoE 'IP [0-9.]+ > [0-9.]+\.8080|^[A-Za-z-]+: .*' | tr -d '\r'
IP 172.19.0.5.51352 > 172.19.0.3.8080
Host: acme-shop:8080
User-Agent: norma/0.4
Accept-Encoding: gzip
IP 172.19.0.5.51362 > 172.19.0.3.8080
Host: acme-shop:8080
User-Agent: curl/7.88.1
Accept: */*
Proxy-Connection: Keep-Alive
```

`tcpdump` に渡した条件は要求のデータを運ぶパケット（`PSH` が付いたもの）だけである。`grep` は、送信元と送信先の行と、`名前: 値` の形のヘッダーの行だけを残す。

## 標的が見るもの

| 手がかり | 見えたもの | ARTEX を指すか |
|---|---|---|
| 送信元のアドレス | `172.19.0.5`。ARTEX のコンテナのアドレス | 指す。ただし、アドレスだけでは、ARTEX だとは分からない |
| `WebFetch` の `User-Agent` | `norma/0.4`。`Accept-Encoding: gzip` が付く | 指さない。ARTEX が使う SDK の名前で、ARTEX の名前ではない |
| Bash の `curl` の `User-Agent` | `curl/7.88.1`。ARTEX のイメージの `curl` のバージョン | 指さない。ARTEX でなくても出る |
| `Proxy-Connection: Keep-Alive` | `curl` の通信にだけ付いた（「Traffic Capture」がオンのとき） | 指さない。ただし、普通は、オリジンのサーバーには届かない行である |

`Proxy-Connection` は、`curl` が HTTP プロキシに送る行である。ARTEX のワーカーは、「Traffic Capture」がオンのとき（既定はオフ）、記録用のプロキシ（`HTTP_PROXY=http://127.0.0.1:8788`）を通して `curl` を動かし、そのプロキシが行を取り除かずに、標的まで運ぶ。オフのあいだは、`curl` に記録用のプロキシが渡らないので、この行は付かない。`Via` や `X-Forwarded-For` は付かなかった。Suricata のルールのコメントも、記録プロキシは要求のヘッダーを書き換えない、と述べている。

この観察は平文の HTTP だけである。HTTPS の標的は試していない。

送信元のアドレスは、プロキシが ARTEX と同じコンテナの中にあるので、ARTEX 自身のアドレスになった。ARTEX の外に出る道を変える設定として、グローバルプロキシがある（[「System settings: 全体の既定値」](../system/settings.md)）。通したときの送信元は試していない。

ワーカーの数は設定で変えられる。既定ではタスクごとに 3 つである（`defaultWorkers = 3`）。防御ガイドは、ARTEX に、標的への要求を絞る仕組みはなく、頻度は、LLM が動かす道具で決まる、と述べている。本書では確かめていない。

## `artex-enrich/1.0` は、届かなかった

防御ガイドと Sigma、Suricata のルールは、ARTEX が資産を自動で補強するときに、`User-Agent: artex-enrich/1.0` の `GET` を、標的に送る、と書いている。このバージョンでは、その要求が一つも届かなかった。

ソースには、補強の処理（`enrich` パッケージ）がある。DNS を解決する `ResolveDomain` と、サイトを探る `ProbeSite` である。ワーカーの道具にはその処理を呼ぶための口（`SetEnrich`）も、つながれている。ところが、`ResolveDomain` と `ProbeSite` を呼ぶ箇所が、リポジトリのどこにもなかった。

実機でも確かめた。標的の 8080 番を指す `service` の資産と、ドメインの資産を、API で登録して、25 秒のあいだ、標的の側のパケットを見た。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/assets -d '{"assets":[
      {"type":"root_domain","domain":"lab-enrich.example.com"},
      {"type":"subdomain","domain":"www.lab-enrich.example.com","record_type":"A","record_value":["10.99.1.1"]},
      {"type":"service","url":"http://acme-shop:8080/","service_type":"http","ip":"10.99.1.2","port":8080}]}'
{"errors":null,"results":[{"index":0,"id":96,"type":"root_domain"},{"index":1,"id":99,"type":"subdomain"},{"index":2,"id":1,"type":"service"}]}
$ grep -c 'GET\|HEAD\|POST' http.txt
0
```

`http.txt` は、登録の前から、標的のネットワークの空間で取っていた記録である。同じ観察の仕組みで、ARTEX のコンテナから `curl` を一度打つと、その要求は、記録に残った。仕組みが働いていたことは、これで確かめられている。

確かめられなかったのは、DNS の側である。補強の処理はホストの解決先ではなく、DNS のライブラリ（`dnsx` v1.2.3）の既定の解決先を使う。Cloudflare、Google、Quad9、OpenDNS の公開のサーバーである。外への道がない隔離したネットワークでは、この問い合わせは、観察できなかった。ソースを読んだ範囲では、DNS の側も、呼ぶ箇所がない。

これは、このバージョンの観察で、ほかのバージョンには当てはまらない。補強の処理が、後のバージョンでつながれれば、`artex-enrich/1.0` は、また現れる。この文字列を探すルールを外す理由は、ない。ただ、見つからないことを、ARTEX が来ていない証拠にしてはならない。

## 画面を開くと、ARTEX は GitHub を引く

ARTEX を動かしているホストの出口には、別の手がかりが出る。画面のヘッダーには、新しいバージョンが見つかったときだけ出る「New version」のバッジがあり、そのバッジは、画面を開くたびに、更新の確認の API を呼ぶ。API は GitHub に最新のリリースを尋ねる。結果は成功なら 30 分、失敗なら 2 分、キャッシュされる（ソースのコメントによる）。つまり、画面を開くたびに、キャッシュが切れていれば、ARTEX は GitHub へ問い合わせる。固定された更新元はリリースを返さないので、失敗として数えられ、自動の確認の間隔は最短で 2 分になる。System settings の「Version and Updates」のカードで「Check for updates」を押したときは、キャッシュを使わず、毎回 GitHub を引く（ソースによる）。

画面を開いた直後に、ARTEX のコンテナの中の DNS を見ると、`api.github.com` を引いていた。隔離したネットワークなので、解決は失敗した。パケットを取り始めてから、画面を開き、少し待って `Ctrl-C` で止めた。

```console
$ docker run --rm --net container:artex --cap-add NET_RAW forensics \
    tcpdump -nli lo -vv 'udp port 53' | grep -aoE 'q: [A-Z]+\? [A-Za-z0-9.-]+' | sort | uniq -c
      2 q: AAAA? api.github.com.
      2 q: A? api.github.com.
```

この問い合わせの後に、ソースの上では HTTPS で `GET https://api.github.com/repos/Autumn-27/artex/releases/latest` が出て、`User-Agent` は `artex-selfupdate` になる（`selfupdate/github.go`）。リリースの本体を取るときにも、同じ `User-Agent` が使われる（`selfupdate/stage.go`）。本書の検証環境は、外へ出られないので、GitHub への通信そのものは、観察していない。固定された更新元は、`Autumn-27/artex` で、このパスは、ホストから確かめると、404 を返した（[「更新: 自己更新とロールバック」](../ops/update.md)）。

TLS を中身まで見ない出口では、宛先の名前しか見えない。User-Agent とパスを見るには、TLS を終端する機器のログが要る。

## 標的の側で、残る手がかり

標的の側に、ARTEX 固有の文字列は見つからなかった。防御ガイドも、手がかりの軸を、静的な文字列ではなく、振る舞いに置いている。同じ送信元からの、偵察、列挙、パラメーターの探り、認証の試みの連なりと、失敗のあとも続く試行である。この考え方に沿う、汎用のルールの雛形が防御ガイドの 4.2 節にある（[「Sigma と Suricata のルール」](rules.md)）。

標的の側で、ARTEX の `curl` や WebFetch の通信を見分ける手がかりは、本書の観察では次の三つだった。

- `User-Agent: norma/0.4`（WebFetch）。
- `Proxy-Connection: Keep-Alive`。「Traffic Capture」がオンのときだけ付く。オリジンのサーバーには、普通は届かない。
- 送信元のアドレス。ARTEX を動かしているホストである。

どれも、ARTEX だけに出る印ではない。ほかの道具の通信にも出る。

## 知っておくこと

- 標的の側に、ARTEX の名前は出なかった。出たのは、`curl/7.88.1`、`norma/0.4`、`Proxy-Connection: Keep-Alive`、送信元のアドレスである。
- `artex-enrich/1.0` は、このバージョンでは標的に届かなかった。ソースに、呼び出す箇所がない。
- 画面を開くと、ARTEX は、キャッシュが切れていれば GitHub を引く。ホストの出口で、ふつう見えるのは宛先の名前の問い合わせだけである。`artex-selfupdate` の User-Agent と、固定された更新元のパスが見えるのは、TLS を終端する機器のログがあるときだけである。
- 手がかりは、書き換えられる。見つからなくても、安全の証拠にならない。
