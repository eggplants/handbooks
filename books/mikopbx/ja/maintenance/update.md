# 更新: イメージを入れ替える

MikoPBX の新しいバージョンは、出る間隔が一定しない。2026 年は、数日おきに出た時期もあれば、2 か月あいた時期もある。機能の追加だけでなく、インターネットにさらされる PBX にとって大事な、安全性の修正も含まれる。

実機や仮想マシンに入れた MikoPBX は、管理画面の「PBXの更新」から新しいバージョンを取得して入れ替える。Docker ではこの画面に更新のボタンは出ない。代わりに次の案内が表示される。

![Docker で動かしているときの「PBXの更新」の画面。コンテナを作り直して更新するよう案内している](../images/screen-update.png)

案内のとおり、更新はコンテナを作り直して行う。

## 更新の手順

Docker Compose を使っているなら、`compose.yaml` の `image:` のタグを新しいバージョンに書き換えて、作り直す。

```console
$ docker compose pull
$ docker compose up -d
```

`docker run` で起動したコンテナなら、止めて消し、新しいタグで同じオプションを付けて起動し直す。2026.8.2 から 2026.9.5 に上げる例を示す。

```console
$ docker exec mikopbx cat /etc/version
2026.8.2
$ docker stop mikopbx
mikopbx
$ docker rm mikopbx
mikopbx
$ docker run -d -t --name mikopbx --hostname mikopbx --cap-add NET_ADMIN \
    -p 127.0.0.1:8080:80 -p 127.0.0.1:8443:443 \
    -v mikopbx_cf:/cf -v mikopbx_storage:/storage \
    ghcr.io/tkytel/mikopbx-docker:2026.9.5
```

新しいコンテナは起動のときにボリュームの中の設定のデータベースを調べ、古いバージョンの形式なら新しい形式に直す。起動のログの「Updating database structure...」に続く行が、その作業である。起動が終わると、新しいバージョンになっている。

```console
$ docker exec mikopbx cat /etc/version
2026.9.5
```

更新の前に作った従業員は、そのまま残っている。

## 更新の前にしておくこと

データベースの形式は新しいバージョンに合わせて書き換えられる。更新のあとで問題が見つかっても、古いイメージに戻すだけでは元の状態に戻らないことがある。更新の前に、二つのボリュームのバックアップを取っておく（[「バックアップ: 設定とデータを退避する」](backup.md)）。

タグに `latest` を使っていると、いつ、どのバージョンに上がったのかが分からなくなる。`compose.yaml` には `2026.9.5` のようにバージョンを書き、自分で決めたときに上げる。

モジュールは MikoPBX のバージョンに合わせて作られている。本体を更新したら、モジュールの画面を開いて、更新のあるモジュールがないかを確かめる。

## 新しいバージョンを知る

新しいバージョンは[リリースページ](https://github.com/mikopbx/Core/releases)で公開される。変更の内容もそこに書かれている。Docker のイメージは、リリースのあとでタグが追加されるので、使っているイメージの配布元でタグを確かめる。
