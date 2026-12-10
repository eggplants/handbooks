# ファイルを編集して反映する

`shop`（`web` と `cache` の 2 サービス）を起動した状態から始める。`web` の nginx を、ホストの `8080` 番から `8081` 番に変えて公開したい。`compose.yaml` の 1 行を直せば済む。ただし、Arcane ではファイルを直すことと、動いているコンテナに反映することが別の操作になっている。

## 画面のエディターで編集する

プロジェクトの詳細画面で「Configuration」のタブを開くと、プロジェクトのファイルの一覧と、エディターが出る。一覧には `compose.yaml` だけがある。エディターで `ports` の行を `"8081:80"` に直すと、右上に「保存されていない変更」と出て、「Reset」と「Save」のボタンが現れる。

![Configuration のタブで compose.yaml を編集した状態。右上に「保存されていない変更」と、Reset、Save のボタンが出ている](../images/screen-project-edit.png)

「Save」を押すと、ホストの `compose.yaml` が書き換わる。画面を使わずに、ホストのエディターで直しても、同じ結果になる。ここでは、画面の保存と同じ内容を、`sed` で書き換えて確かめる。

```console
$ docker ps --format 'table {{.Names}}\t{{.Ports}}\t{{.Status}}'
NAMES             PORTS                                                   STATUS
shop-web-1        0.0.0.0:8080->80/tcp, [::]:8080->80/tcp                 Up 6 seconds
shop-cache-1      6379/tcp                                                Up 6 seconds
hook              0.0.0.0:9000->9000/tcp, [::]:9000->9000/tcp             Up 2 minutes
s3                0.0.0.0:9100->8000/tcp, [::]:9100->8000/tcp             Up 2 minutes
arcane            0.0.0.0:3552->3552/tcp, [::]:3552->3552/tcp             Up 20 minutes
legacy2-cache-1   6379/tcp                                                Up 21 minutes
dex               0.0.0.0:18085->18085/tcp, [::]:18085->18085/tcp         Up 30 minutes
wiki-web-1        0.0.0.0:8300->80/tcp, [::]:8300->80/tcp                 Up 35 minutes
gitea             2222/tcp, 0.0.0.0:3000->3000/tcp, [::]:3000->3000/tcp   Up 2 hours
registry          0.0.0.0:5000->5000/tcp, [::]:5000->5000/tcp             Up 3 hours
$ cd ~/arcane/projects/shop
$ sed -i 's/8080:80/8081:80/' compose.yaml
$ grep 8081 compose.yaml
      - "8081:80"
$ docker ps --format 'table {{.Names}}\t{{.Ports}}\t{{.Status}}'
NAMES             PORTS                                                   STATUS
shop-web-1        0.0.0.0:8080->80/tcp, [::]:8080->80/tcp                 Up 6 seconds
shop-cache-1      6379/tcp                                                Up 7 seconds
hook              0.0.0.0:9000->9000/tcp, [::]:9000->9000/tcp             Up 2 minutes
s3                0.0.0.0:9100->8000/tcp, [::]:9100->8000/tcp             Up 2 minutes
arcane            0.0.0.0:3552->3552/tcp, [::]:3552->3552/tcp             Up 20 minutes
legacy2-cache-1   6379/tcp                                                Up 21 minutes
dex               0.0.0.0:18085->18085/tcp, [::]:18085->18085/tcp         Up 30 minutes
wiki-web-1        0.0.0.0:8300->80/tcp, [::]:8300->80/tcp                 Up 35 minutes
gitea             2222/tcp, 0.0.0.0:3000->3000/tcp, [::]:3000->3000/tcp   Up 2 hours
registry          0.0.0.0:5000->5000/tcp, [::]:5000->5000/tcp             Up 3 hours
```

ファイルは `8081` になったが、動いているコンテナは `8080` のままである。保存しただけでは動いているコンテナに何も起きない。プロジェクトの「Services」のタブには、`8081` と出る。このタブのポートはファイルの内容から表示しているので、実際のコンテナの状態とは限らない。

## 「Redeploy」で変更を反映する

ファイルの変更をコンテナに反映するには、「Redeploy」を押す。確認のダイアログが出る。

```console
$ docker ps --format 'table {{.Names}}\t{{.Ports}}\t{{.Status}}'
NAMES             PORTS                                                   STATUS
shop-web-1        0.0.0.0:8081->80/tcp, [::]:8081->80/tcp                 Up Less than a second
shop-cache-1      6379/tcp                                                Up 10 seconds
hook              0.0.0.0:9000->9000/tcp, [::]:9000->9000/tcp             Up 2 minutes
s3                0.0.0.0:9100->8000/tcp, [::]:9100->8000/tcp             Up 2 minutes
arcane            0.0.0.0:3552->3552/tcp, [::]:3552->3552/tcp             Up 21 minutes
legacy2-cache-1   6379/tcp                                                Up 21 minutes
dex               0.0.0.0:18085->18085/tcp, [::]:18085->18085/tcp         Up 30 minutes
wiki-web-1        0.0.0.0:8300->80/tcp, [::]:8300->80/tcp                 Up 35 minutes
gitea             2222/tcp, 0.0.0.0:3000->3000/tcp, [::]:3000->3000/tcp   Up 2 hours
registry          0.0.0.0:5000->5000/tcp, [::]:5000->5000/tcp             Up 3 hours
```

`shop-web-1` だけが作り直され、ポートが `8081` になった。`shop-cache-1` は設定が変わっていないので、そのまま動き続けている。Redeploy が作り直すのは、変更があったサービスのコンテナだけである。変更がなければ、コンテナの ID は変わらない。

保存していない変更があるときに「Redeploy」を押すと、先に保存するかを確かめるダイアログが出る。「Save & Redeploy」を選べば、保存と反映をまとめて行える。

プロジェクトを操作するボタンの働きは、次のとおりである。

| ボタン | 働き |
|---|---|
| Up | 止まっているプロジェクトを起動する。`docker compose up -d` と同じで、コンテナがなければ作る |
| Down | コンテナを止めて消す。ボリュームは残る |
| Restart | コンテナを再起動する。ファイルの変更は反映されない |
| Redeploy | プルポリシーに従ってイメージを取得し、変更のあるコンテナを作り直す。ファイルの変更が反映される |

ポートを変えたあとに「Restart」を押しても、ポートは変わらなかった。ファイルの変更を反映するには、「Redeploy」か、いったん「Down」してから「Up」する。

### 反映の方法を細かく決める

「Redeploy」の右の `▼` を押すと、反映のときの方法を選べる。

![Redeploy の右の ▼ を押したメニュー。プルポリシー、強制的な再作成、孤立したコンテナの削除、ボリュームの再作成、出力の監視が並ぶ](../images/screen-deploy-options.png)

- 「デフォルトのプルポリシー」: イメージをいつ取得するかを選ぶ。「行方不明」は表示のままの名前で、`missing`（ローカルにないときだけ取得する）のことである。「Always」は毎回取得し、「一切なし」は取得しない。既定は Settings の「デフォルトのプルポリシー」で決まり、初期値は `missing` である（ソースで確かめた）
- 「コンテナを強制的に再作成する」: 変更がなくても、すべてのコンテナを作り直す
- 「孤立したコンテナを削除する」: `compose.yaml` にないサービスのコンテナを消す（`--remove-orphans` に当たる）
- 「変更されたボリュームの再作成（データ損失）」: 定義が変わったボリュームを作り直す。中のデータは失われる
- 「出力の監視」: 実行の出力を画面で見ながら進める

## エディターの検査

エディターは書いた内容を Compose のスキーマと照らして調べる。上のバーに、エラーと警告の数が出る。`ports: 8080` のように、リストであるべき値を数値で書くと、警告として行に印が付く。

![エディターで ports に数値を書いて保存しようとしたところ。行に警告の印が付き、保存に失敗したことが右下に出ている](../images/screen-project-invalid.png)

この検査はすべての間違いを見つけるわけではない。`image` を `imge` と書き間違えても、指摘されなかった。保存のときには、サーバーが Compose ファイルとして読めるかを確かめ、読めない内容は保存せずに断る。上の例では「invalid compose file: services.web.ports: invalid type int for port」と出て、ファイルは元のままだった。

## ファイルの追加とワークスペースの切り替え

一覧の上のボタンで、「新しいファイル」「新しいフォルダ」を作ったり、「ファイルをアップロード」したりできる。`compose.yaml` には鍵の印が付いている（意味は確かめていない）。`.env` を作ると、一覧に加わる（[「環境変数と変数ファイル」](variables.md)）。エディターで開けるファイルの大きさは、設定 `projectWorkspaceMaxFileSizeMb`（既定は 10 MB。画面での名前は確かめていない）で決まる。

「Configuration」のタブの「ワークスペース」のスイッチを切ると、ファイルの一覧のない画面に変わる。`compose.yaml` のエディターの下に、「オーバーライドファイルを追加する」と「.env ファイルを追加する」の欄が並ぶ。画面は開くたびにディスクのファイルを読むので、ホストのエディターで直した内容も、そのまま表示される。
