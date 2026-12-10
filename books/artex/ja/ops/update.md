# 更新: 自己更新とロールバック

インターネットにつながる検証用の ARTEX に、更新の確認の API を呼ぶと、韓国語のエラーが一行だけ返った。「リポジトリ `Autumn-27/artex` には、まだ正式なリリースがない」という意味である。新しいバージョンはそのリポジトリにはなく、`jiwoochris/artex-global` にある。画面の更新は、探す場所が違うので、global 版では使えない。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/update/check?force=1' | jq -c .
{"arch":"amd64","boot_notice":"","current":"0.3.15-global.1","error":"저장소 Autumn-27/artex 에 아직 정식 릴리스가 없습니다","has_backup":false,"mode":"docker","os":"linux","repo":"Autumn-27/artex","rolled_back":false}
```

この呼び出しは検証用の ARTEX のコンテナの中から行った。画面の「System settings」にある「Version and Updates」のカードも、同じ API を呼ぶ（[「System settings: 全体の既定値」](../system/settings.md)）。

## 画面の更新は、探す場所を変えられない

「Version and Updates」のカードは、ARTEX 自身に、新しいバージョンの実行ファイルを取りに行かせる仕組みである。取りに行く先はソースに書き込まれた定数で、設定では変えられない。ソースのコメントによると、設定できるようにすると、設定を書き換えられる人に、遠隔でコードを実行させる経路を与えてしまうから、固定している。

その固定の先が元の `Autumn-27/artex` である。このリポジトリは 2026 年 12 月 10 日に、ホストから GitHub の API で確かめると、見つからなかった。global 版のリポジトリには、リリースがある。

```console
$ curl -s -o /dev/null -w '%{http_code}\n' https://api.github.com/repos/Autumn-27/artex/releases/latest
404
$ curl -s https://api.github.com/repos/jiwoochris/artex-global/releases/latest | jq -r '.tag_name, (.assets[].name)'
v0.3.15-global.1
artex-0.3.15-global.1-darwin-amd64.zip
artex-0.3.15-global.1-darwin-arm64.zip
artex-0.3.15-global.1-linux-amd64.zip
artex-0.3.15-global.1-linux-arm64.zip
artex-0.3.15-global.1-windows-amd64.zip
SHA256SUMS
```

インターネットに出られない検証環境では、確認は、名前の解決に失敗する。エラーの文には、問い合わせた URL が入るので、固定されたリポジトリがそのまま読める。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/update/check?force=1' | jq -r .error
GitHub 에 접속하지 못했습니다(시스템 설정에서 전역 프록시를 설정할 수 있습니다): Get "https://api.github.com/repos/Autumn-27/artex/releases/latest": dial tcp: lookup api.github.com on 127.0.0.11:53: server misbehaving
```

リポジトリが見つかったとしても、まだ使えない。更新の可否は現在のバージョンと最新のバージョンを、`major.minor.patch` の三つの数字として比べて決める。`0.3.15-global.1` には、`.` で区切った部分が四つあるので、数字の三つ組として読めず、比べられない。リポジトリの `selfupdate` パッケージを、そのまま切り出して動かすと、次のとおりだった。

```console
$ go run .
CompareVersions("0.3.15-global.1", "v0.3.16") = (0, false)
CompareVersions("0.3.15-global.1", "v0.3.15-global.2") = (0, false)
CompareVersions("0.3.15", "v0.3.16") = (-1, true)
CompareVersions("0.3.16", "v0.3.16") = (0, true)
```

組み合わせの結果は `(比較の結果, 比べられたか)` である。ソースを読むと、比べられないとき、確認の応答は `has_update` を `false` にする。適用の API はリリースを取れたあとで、`현재 버전 "0.3.15-global.1" 은(는) 정식 릴리스 버전이 아니므로 원클릭 업데이트를 사용할 수 없습니다`（現在のバージョンは正式なリリースのバージョンではないので、ワンクリック更新は使えない）と、400 で断る。この断りは本書の環境ではリリースを取れないので、見ていない。

つまり、global 版のバージョン番号は、どんな新しいバージョンが出ても、画面からは更新できない形をしている。更新は次の二つの方法のどちらかで行う。

## 自己更新の仕組み

ソースから読み取ると、画面の更新は、次の順で進む。global 版では動かないが、実行ファイルの隣に何が置かれるかを知っておくと、ディレクトリを見たときに迷わない。

| 段階 | 起きること |
|---|---|
| 確認 | `GET /api/update/check` が、GitHub の最新の正式版を調べる。結果は 30 分、失敗は 2 分、キャッシュする |
| 取得 | `POST /api/update/apply` が、自分の OS と CPU の zip と `SHA256SUMS` を取り、ハッシュを突き合わせる。通信できる先は、`github.com` などの GitHub のドメインに限る |
| 置く | 検証を通った新しい実行ファイルを、`artex.new` として、実行ファイルの隣に置く（`artex.new.sha256` も添える）。印のファイル `artex.upgrade.json` も、このとき書く。そして、終了コード 75 で終わる |
| 入れ替え | `start.sh` が、終了コード 75 を見て、すぐ起動し直す。起動し直された `artex` が、最初に、`artex.new` のハッシュを比べ、実際に一度動かして試す（`start.sh` は、検証も入れ替えもしない）。通れば、いまの `artex` を `artex.old` に退避して入れ替え、もう一度 75 で終わる。通らなければ、`artex.new` を捨てて、いまのバージョンで動き続ける |
| 確定か、巻き戻し | 入れ替えたバージョンが起動するたびに、印の試行の回数が増える。確定する前に終わった起動が 3 回続くと、その次の起動で、`artex.old` に自動で戻す（動かなかった新しいバージョンは、`artex.failed` として残る）。HTTP の待ち受けが始まって 30 秒動き続ければ、印を消して、確定する。`artex.old` は残る |

進み具合は `GET /api/update/stream`（SSE）で受け取れる。手で戻すなら、`POST /api/update/rollback` を呼ぶと、`artex.old` に戻る。検証環境のコンテナには、`artex.old` がなかったので、断られた。

```console
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/update/rollback
{"error":"롤백할 이전 버전이 없습니다(/app/artex.old 없음)"}
 [400]
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/update/apply
{"error":"저장소 Autumn-27/artex 에 아직 정식 릴리스가 없습니다"}
 [502]
```

API が返すエラーの文は、韓国語である。画面の更新は、プログラムを起動し直す `start.sh` が動かしている構成でだけ働く。画面のカードの下にも「`start.sh` で起動する。`artex` を直接動かすと、終了したあとに、自動では再起動しない」と書かれている。Docker のイメージは `start.sh` を `ENTRYPOINT` にしている（Dockerfile による）。

Docker では、画面の更新が入れ替えるのは、`artex` のプログラムだけである。`nmap` や Playwright のような、イメージの中の道具は更新されない。入れ替えはコンテナの書き込み層に対して行われるので、コンテナを作り直す（`docker compose up -d` など）と、イメージが持っていたバージョンに戻る。カードの注意書きにも、同じことが書かれ、イメージごと上げるなら `docker compose pull artex` と `docker compose up -d artex` を使うように、勧めている。

## 方法 1: イメージを差し替える

Compose で動かしているなら、イメージのタグを新しいバージョンに変えて、`artex` のコンテナだけを作り直す。公式のイメージは `ghcr.io/jiwoochris/artex-global` で、リリースのタグ（`v0.3.15-global.1` のように、`v` から始まる）と、`latest` で発行される（`release.yml` による）。

1. 更新の前に、[「データとバックアップ」](backup.md)の手順で、PostgreSQL と `data/` と `skills/` を採る。
2. `.env` の `ARTEX_TAG` に、新しいタグを書く。何も書かなければ、`latest` になる。
3. `docker compose pull artex` で、新しいイメージを取る。
4. `docker compose up -d artex` で、`artex` だけを作り直す。PostgreSQL のコンテナは触らない。
5. `docker compose logs -f artex` で、起動を確かめる。

PostgreSQL を触らないのは、`update.sh` のコメントが `postgres:16-alpine` に固定してあり、メジャーバージョンが変わると互換の危険もあるから、と述べているためである。`latest` に任せると、戻す先のタグを、自分で覚えていなくてはならない。タグを `.env` に書いておけば、前の値がそのまま戻し先になる。

リポジトリの `update.sh` はこの手順を、対話で行うスクリプトである。実行すると、「1) Docker で更新」と「2) ローカルで更新」のどちらかを聞く（メッセージは、韓国語である）。1 を選ぶと、先に `git pull --ff-only` をするかを聞き、次に、対象のイメージのタグを聞く。タグを入れると、`.env` の `ARTEX_TAG` を書き換えて、`docker compose pull artex` と `docker compose up -d artex` を実行する。`.env` がなければ、先に `./install.sh` を済ませるように言って、終わる。更新があるかどうかは調べず、毎回この二つを実行する。

この節の手順は `update.sh`、`docker-compose.yml`、`.env.example` を読んで書いた。実行はしていない。本書の検証環境は Compose ではなく `docker run` で動いている。それに、本書を書いた時点で、`jiwoochris/artex-global` の最新のリリースは `v0.3.15-global.1` で、本書のバージョンと同じだった。上げる先のバージョンがなかった。

更新が済んだら、`/api/health` で、バージョンを確かめる。

```console
$ curl -s http://127.0.0.1:8787/api/health
{"ok":true,"service":"artex","version":"0.3.15-global.1"}
```

### データベースの構造は、起動のたびに合わせられる

データベースの移行の手順は別に実行しない。ARTEX は起動のたびに、`schema.sql` を流す。`ADD COLUMN` や `CREATE INDEX IF NOT EXISTS` を含む、何度流しても同じ結果になる書き方なので、新しいバージョンで起動すれば、それが、そのまま移行になる。`update.sh` の冒頭にも「再起動が、そのまま移行である」と書かれている。

この移行は前に進むだけである。戻す手順は用意されていない。次の「戻す」の節で、これが戻し方に効く。

## 方法 2: ソースから作り直す

`update.sh` の「ローカルで更新」は Go 1.26 以上と `npm` で、画面を作り直し、画面を埋め込んだ単一のバイナリを、`go build -tags embedui` で作る。作ったあとに、動いている `artex` のプロセスを、自分で再起動する。`npm` がなければ、画面を含まないバックエンドだけを作る。

本書の導入のとおり、`Dockerfile.local` でイメージを作っているなら（[「ARTEX の導入」](../intro/install.md)）、新しいタグのソースで、同じ `docker build` をやり直し、コンテナを作り直す。

```console
$ docker build -f Dockerfile.local -t artex:NEW-TAG .
$ docker rm -f artex
$ docker run -d --name artex --network artex-net -p 127.0.0.1:8787:8787 \
    -e ARTEX_PG_DSN='postgres://artex:change-me@pg:5432/artex?sslmode=disable' \
    -v "$PWD/data:/app/data" -v "$PWD/skills:/app/skills" artex:NEW-TAG
```

導入の `docker run` に足したのは、`skills/` のマウントだけである。コンテナの書き込み層にあった `/app/jwt.key` と `/app/skills` は `docker rm` のあと、なくなる。署名の鍵は、作り直され、ログインしたトークンは、使えなくなる。`skills/` は、`docker rm` の前に、[「データとバックアップ」](backup.md)の手順で取り出しておく。マウントしたディレクトリは、イメージが持つ同梱のスキルを隠すので、取り出した古い `skills/` が新しいバージョンでも使われる。

## 戻す

戻す方法は更新の方法で変わる。

| 更新の方法 | 戻し方 |
|---|---|
| イメージの差し替え | `ARTEX_TAG` を前のタグに戻して、`docker compose up -d artex` |
| ソースからの作り直し | 前のタグでビルドし直したイメージで、コンテナを作り直す |
| 画面の更新 | 「Roll back to the previous version」、または `POST /api/update/rollback`（global 版では動かない） |

どれも、プログラムを前のバージョンに戻すだけで、データベースの構造は戻らない。画面の「Roll back」の確認のダイアログも、「データベースの構造は戻らない。前のバージョンは、新しいバージョンが書いたデータを、認識できないかもしれない」と、断っている。前のバージョンが新しい構造のデータベースで動くかは、保証されない。動かなければ、更新の前に採ったバックアップを、[「データとバックアップ」](backup.md)の手順で、空のデータベースとディレクトリに戻す。更新の前のバックアップはそのために採る。

## 知っておくこと

- 画面の「Update now」は global 版では使えない。更新元が元のリポジトリに固定されていて、バージョン番号も比べられない。
- 更新はイメージの差し替えか、ソースからの作り直しで行う。
- 更新の前に、バックアップを採る。データベースの構造の変更は前に進むだけで、戻せない。
- コンテナを作り直すなら、`skills/` と `jwt.key` の扱いを、先に決めておく。
