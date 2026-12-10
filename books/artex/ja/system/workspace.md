# Workspace: 作業ファイルを扱う

標的について書いた短いメモを、ARTEX のコンテナの中に置きたくなった。`docker cp` を打つ前に、サイドバーの「Features」にある「Workspace」を開いた。そこには、ARTEX のデータのディレクトリが、フォルダの一覧として、そのまま出ていた。

![Workspace のページ。左上に Workspace の見出し、右上に New folder、Upload、更新のボタンがある。表には、.delete-staging、.tools、archives、evidence、notes、sessions、tasks、traffic、transcripts のフォルダが並び、行の右端にごみ箱のボタンがある](../images/screen-workspace.png)

この画面はデータのディレクトリ（Docker では `/app/data`）の、ファイルの管理画面である。見る、編集する、フォルダを作る、ダウンロードする、アップロードする、消すの六つができる。タスクの画面から見えるのは、ARTEX が整理して見せたものだけである。ここでは、エージェントが実際に書いたファイルを、ディスクにあるまま読める。

## ルートの中身

ルートの直下は書く主体で三つに分かれる。

![data ディレクトリの直下を、エージェントが書くもの（tasks、sessions）、ARTEX が記録するもの（transcripts、traffic、evidence）、ARTEX が管理するもの（archives、drafts、.tools、.delete-staging）に分けた図](../images/data-dir.svg)

| ディレクトリ | 中身 |
|---|---|
| `tasks/<task>/` | タスクごとの作業場所。ワーカーは、意図ごとの `i<意図の番号>/` に、スクリプトやペイロード、取得した応答の本文などの中間生成物を書く。プロンプトで、`/tmp` ではなくここに書くよう指示している。長いツールの出力は、作業場所の `cmd-output/` に退避される。Chat の添付は、`uploads/` に入る |
| `sessions/<conv>/` | Chat の会話ごとの作業場所。添付は、`uploads/` に入る |
| `transcripts/` | エージェントのやり取りの記録。`exp<N>-planner.jsonl`、`exp<N>-worker-i<意図の番号>.jsonl`、`exp<N>-main.jsonl`、Chat の `conv-<N>.jsonl`。タスクの記録の `<N>` は、タスクの `exploration_id` である（検証環境では、タスクの番号と同じだった） |
| `traffic/` | 通信の記録。`_index/index.sqlite` が索引と、256 KiB までの本文を持つ。それより大きい本文は、`_blobs/sha256/<先頭 2 桁>/<ハッシュ>.bin` に、ハッシュで重複を除いて置く。`_ca/` には、記録用の CA の証明書と秘密鍵が入る |
| `evidence/` | 所見に結びつけた通信の控え。`blobs/<先頭 2 桁>/<ハッシュ>.bin` に置く |
| `archives/tasks/` | アーカイブしたタスクの一式。`task-<タスク番号>-<アーカイブ番号>.tar.zst` |
| `noa/` | 実験機能の「noa context compression」をオンにしたときだけできる。圧縮の生の出力を、セッションの ID ごとのディレクトリに残す。タスクの作業場所とは別に、データのディレクトリの直下に置かれる |
| `drafts/` | 「New task」のダイアログで添付したファイル。タスクに番号が付く前に、ダイアログが決めた ID のディレクトリに置く。そのパスがタスクの説明に書き足されるので、タスクを作ったあとも、ここから読まれる |
| `.tools/` | `script` 型のカスタムツールが走るたびに書いて、終わると消す一時ファイル。実行の作業場所の下にできる。ルートの直下になるのは、作業場所がルートのとき（`POST /api/tools/custom/test` など）だけである |
| `.delete-staging/` | タスクを削除する途中で、作業ファイルと記録をいったん移しておく場所。削除が終われば空になる |

`drafts/` は、ダイアログで添付を使ったときにだけ現れる。最初の画面のルートに見えなかったのは、そのためである。`.tools/` と `.delete-staging/` はドットで始まるが、画面には出る。

ワーカーのプロンプトに、中間生成物の置き場の指示が入っているので、作業場所の中身は、ほとんどがモデルの書いたファイルである。検証環境のモデルはスタブで、コマンドを走らせない。`tasks/41/i223/` は、ディレクトリだけで、空だった。本物のモデルを使うと、ここに、取得した応答や、調べるために書いたスクリプトが並ぶ（ソースのプロンプトによる。本書では、確かめていない）。

## 画面でできること

| 操作 | 働き |
|---|---|
| 上のパンくず | クリックで、その階層に戻る |
| 表の名前 | フォルダなら、中に入る。ファイルなら、右側にファイルのパネルが開く |
| New folder | フォルダ名を入れて作る。いまいる階層の下に作られる |
| Upload | ファイルを選んで、いまいる階層に置く。複数を一度に選べる。同じ名前があれば、確認なしで上書きされる |
| 右上の更新ボタン | 表を読み込み直す。他の画面やエージェントが書いたものは、自動では反映されない |
| 行の右端のダウンロード（ファイルだけ） | ブラウザにダウンロードする |
| 行の右端のごみ箱 | ブラウザの確認のダイアログのあとに消す。フォルダは、中身ごと消える |

表は、フォルダが先で、それぞれ名前の順（大文字と小文字を区別しない）に並ぶ。サイズはファイルだけに出て、フォルダは「—」になる。

ファイルの名前を押すと、右側にパネルが開く。

![ファイルのパネル。上に notes/hello.txt と 63 B の表示があり、本文の編集欄に二行のテキストが入っている。下に、Synced の表示と、Download、Save のボタンがある](../images/screen-workspace-file.png)

編集欄はその場で書き換えられる。書き換えると、左下の表示が「Synced」から「Unsaved changes」に変わり、「Save」が押せるようになる。保存すると、「Saved」と通知が出る。

パネルに中身が出るのは、UTF-8 のテキストで、2 MiB までのファイルである。それを超えるか、NUL バイトや UTF-8 として正しくないバイトを含むファイルは、「This is a binary file, so online preview and editing aren't supported.」か、「The file is too large to preview or edit online.」と出て、「Download file」のボタンだけが残る。

## エージェントから見えるか

Workspace に置いたファイルは ARTEX と同じファイルシステムにある。カスタムツールの試し実行で確かめると、作業ディレクトリは `/app/data` で、置いたファイルは相対パスでそのまま読めた。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"command","exec":{"command":"pwd; ls -d notes; cat notes/hello.txt","timeout_ms":5000},"params":{}}'
{"is_error":false,"output":"/app/data\nnotes\nNotes for the lab target.\nacme-shop answers GET and HEAD only.\n"}
```

ソースのコメントによると、エージェントの作業ディレクトリは、タスクごとの `tasks/<task>/`（ワーカーは、その下の `i<意図の番号>/`）である。エージェントにファイルを読ませたいときは、指示に絶対パス（`/app/data/notes/hello.txt`）を書く。ワードリストや、範囲を書いたメモを渡すのに向く。

「New task」のダイアログと、Chat の入力欄にも、添付のボタンがある。添付は Workspace の `upload` ではなく、`/api/chat/upload` に送られる。置き場は、`scope` で決まり、応答には、エージェントに渡すための絶対パス（`abs`）が付く。ソースのコメントによると、ダイアログは、そのパスを、タスクの説明に書き足し、エージェントは、パスを頼りに Read や Bash で開く。

```console
$ printf 'target: http://acme-shop:8080/\nscope: top page only\n' > scope.txt
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -F file=@scope.txt \
    'http://127.0.0.1:8787/api/chat/upload?scope=staging&id=d1-lab'
{"attachments":[{"name":"scope.txt","path":"uploads/scope.txt","size":52,"abs":"/app/data/drafts/d1-lab/uploads/scope.txt"}]}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -F file=@scope.txt \
    'http://127.0.0.1:8787/api/chat/upload?scope=task&id=41'
{"attachments":[{"name":"scope.txt","path":"uploads/scope.txt","size":52,"abs":"/app/data/tasks/41/uploads/scope.txt"}]}
```

`scope` は、`staging`（`drafts/<id>/uploads/`）、`task`（`tasks/<id>/uploads/`）、`session`（`sessions/<id>/uploads/`）の三つである。一回の送信は 128 MiB までで、これ以外の値は断られる。本書では添付を付けた指示で、実際のモデルがファイルを開くところまでは確かめていない。

## API で操作する

画面の操作はすべて `/api/workspace/` の下の API を呼んでいる。`path` は、ルートからの相対パスで、ルート自身は空文字列である。

| ルート | 働き |
|---|---|
| `GET /api/workspace/list?path=` | フォルダの一覧。`{path, entries[]}`。各行は `name`、`path`、`dir`、`size`、`mtime`（Unix ミリ秒） |
| `GET /api/workspace/read?path=` | ファイルの中身。`{path, size, binary, content}` |
| `POST /api/workspace/write` | `{path, content}` でテキストを書く。上書きもする。途中のフォルダは、なければ作る |
| `POST /api/workspace/mkdir` | `{path}` でフォルダを作る。すでにあっても成功する |
| `DELETE /api/workspace/delete?path=` | ファイルか、フォルダの木を消す |
| `GET /api/workspace/download?path=` | ファイルを、添付ファイルとして返す |
| `POST /api/workspace/upload?path=<dir>` | multipart の `file` フィールド（複数可）を、フォルダに置く |

書いて、一覧にして、読む。`notes/` がなくても、`write` が作る。

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/workspace/write \
    -d '{"path":"notes/hello.txt","content":"Notes for the lab target.\nacme-shop answers GET and HEAD only.\n"}'
{"ok":true,"path":"notes/hello.txt"}
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/list?path=notes'
{"entries":[{"name":"hello.txt","path":"notes/hello.txt","dir":false,"size":63,"mtime":1796858239598}],"path":"notes"}
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/read?path=notes/hello.txt'
{"binary":false,"content":"Notes for the lab target.\nacme-shop answers GET and HEAD only.\n","path":"notes/hello.txt","size":63}
```

アップロードとダウンロードは、次のとおりである。3,000,000 バイトのファイルは、`read` では中身が返らず、`too_large` が付く。

```console
$ head -c 3000000 /dev/zero > big.bin
$ printf 'target: http://acme-shop:8080/\nscope: top page only\n' > scope.txt
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -F file=@scope.txt -F file=@big.bin \
    'http://127.0.0.1:8787/api/workspace/upload?path=notes'
{"uploaded":2}
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/list?path=notes' \
    | jq -c '.entries[] | {name, dir, size}'
{"name":"big.bin","dir":false,"size":3000000}
{"name":"hello.txt","dir":false,"size":63}
{"name":"scope.txt","dir":false,"size":52}
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/read?path=notes/big.bin'
{"binary":true,"path":"notes/big.bin","size":3000000,"too_large":true}
$ curl -s -D - -o /dev/null -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/workspace/download?path=notes/scope.txt' | tr -d '\r' \
    | grep -iE '^(content-type|content-disposition|content-length)'
Content-Disposition: attachment; filename="scope.txt"; filename*=UTF-8''scope.txt
Content-Length: 52
Content-Type: text/plain; charset=utf-8
```

読み込める大きさは 2 MiB までである。アップロードは、1 回のリクエストで 512 MiB までで、ファイルの名前は、パスの部分を捨てて、最後の名前だけを使う。

パスの書き方でルートの外に出ることはできない。`..` で上がろうとしても、ルートの直下に押し戻される。`../../etc/passwd` は、コンテナの `/etc/passwd` ではなく、`/app/data/etc/passwd` として扱われ、存在しないので、見つからない。ルート自身は消せない。この検査はパスの文字列に対するもので、ルートの中のシンボリックリンクの先は調べない。リンクを使って外に出られるかは、本書では試していない。エラーの文は出力の言語（既定は `en`）に合わせた英語で返った。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/read?path=../../etc/passwd'
{"error":"The file does not exist"}
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/delete?path='
{"error":"The workspace root directory cannot be deleted"}
```

フォルダやファイルは、ARTEX のプロセスが作る。検証環境のコンテナでは、`root` が所有者で、フォルダが 755、ファイルが 644 だった。

## 気をつけること

ログインしている人なら誰でも、データのディレクトリ全体を、読み、書き、消せる。ここには、通信の記録と、記録用の CA の秘密鍵が含まれる。`traffic/_ca/mitmproxy-ca.pem` は、画面からも、API からも、そのままダウンロードできた。次の出力は秘密鍵と証明書が始まる行だけを抜き出したものである。

```console
$ curl -s -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/workspace/download?path=traffic/_ca/mitmproxy-ca.pem' | grep 'BEGIN'
-----BEGIN PRIVATE KEY-----
-----BEGIN CERTIFICATE-----
```

- 通信の記録は認証情報を伏せずに残る（[「Traffic: 通信を記録して証拠にする」](../results/traffic.md)）。`traffic/_index/index.sqlite` には、記録したヘッダーと、256 KiB までの本文が入っている。ログインできる人を、信頼できる人に絞り、ARTEX の画面を、広いネットワークに出さない（[「アクセスの制限: バインドアドレスと CORS」](../ops/network.md)）。
- ログインのトークンの署名の鍵 `jwt.key` はデータのディレクトリの外にあるので、この画面からは読めない。`path=../jwt.key` は `The file does not exist` で断られた。
- 消すと、元に戻せない。ごみ箱はない。確認のダイアログは、ブラウザの標準のものが一度出るだけである。
- ARTEX 自身が使っているディレクトリ（`traffic/`、`evidence/`、`transcripts/`、`archives/`）を、ここで書き換えたり消したりしたときの動きは、確かめていない。タスクは、一覧の「削除」か「アーカイブ」で、通信は、Traffic の「Purge all」で消す（[「一時停止、再開、削除、アーカイブ」](../tasks/control.md)）。
- 同じ名前のファイルを Upload すると、確認なしで上書きする。
- フォルダはアップロードもダウンロードもできない。ファイルだけである。表で複数の行を選ぶ、検索する、名前を変える、といった操作もない。
- 画面は、パスがデータのディレクトリより外にあるファイルは見せない。バックアップに含めるべきファイルと、その手順は、[「データとバックアップ」](../ops/backup.md)で説明する。
