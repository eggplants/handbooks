# バックアップ: 設定とデータを退避する

ホストのディスクが壊れた朝に必要になるのは、昨日までの設定である。従業員、ルート、音声案内を一から入れ直すのは、半日では終わらない。MikoPBX の状態は `/cf` と `/storage` の二つにまとまっているので、この二つを写しておけば元に戻せる。

## 何を写すか

| ディレクトリ | 中身 | 失うと |
|---|---|---|
| `/cf` | 設定のデータベース | すべての設定を入れ直すことになる |
| `/storage` | 録音、通話履歴、登録したサウンドファイル、モジュール、ログ | 過去の記録と録音がなくなる |

設定だけを守りたいなら、`/cf` と、`/storage` のうちサウンドファイルの入った `media` を写せば足りる。`/cf` は 1 MB に満たないので、頻繁に写しても負担にならない。

## 止めてから写す

データベースは書き込みの途中で写すと壊れた写しになることがある。確実なのはコンテナを止めてから写す方法である。名前付きのボリュームを使っているなら、ボリュームを付けた使い捨てのコンテナで `tar` にまとめる。

```console
$ docker stop mikopbx
mikopbx
$ docker run --rm -v mikopbx_cf:/cf:ro -v mikopbx_storage:/storage:ro -v "$PWD/backup":/backup \
    debian:trixie-slim tar czf /backup/mikopbx-2026-12-03.tar.gz -C / cf storage
$ docker start mikopbx
mikopbx
$ du -h backup/mikopbx-2026-12-03.tar.gz
47M	backup/mikopbx-2026-12-03.tar.gz
```

ホストのディレクトリをそのまま割り当てている構成（[「MikoPBX の導入」](../intro/install.md)の `compose.yaml`）なら、コンテナを止めて、`/var/spool/mikopbx` を `tar` や `rsync` で写せばよい。

止めているあいだは電話が使えないので、夜間に行う。写した先は同じディスクではなく、別のマシンか外部のストレージにする。

## 戻す

戻すときは、空のボリュームに中身を展開し、そのボリュームを付けてコンテナを起動する。別のホストへの引っ越しも同じ手順である。

```console
$ docker volume create mikopbx_cf
mikopbx_cf
$ docker volume create mikopbx_storage
mikopbx_storage
$ docker run --rm -v mikopbx_cf:/cf -v mikopbx_storage:/storage -v "$PWD/backup":/backup:ro \
    debian:trixie-slim tar xzf /backup/mikopbx-2026-12-03.tar.gz -C /
$ docker run -d -t --name mikopbx --hostname mikopbx --cap-add NET_ADMIN \
    -p 127.0.0.1:8080:80 -p 127.0.0.1:8443:443 \
    -v mikopbx_cf:/cf -v mikopbx_storage:/storage \
    ghcr.io/tkytel/mikopbx-docker:2026.9.5
```

起動したら、管理画面に入り、従業員の一覧と通話履歴が戻っていることを確かめる。**戻せることを確かめていないバックアップは、当てにできない。** 最初のバックアップを取ったら、別の名前のボリュームとコンテナで、一度この手順を試しておく。

イメージのバージョンはバックアップを取ったときと同じか、それより新しいものを使う。新しいバージョンで作ったデータを、古いバージョンのイメージで開くことは想定されていない。

## 写さなくてよいもの

コンテナそのものと、環境変数で与えた設定は、ボリュームには入っていない。`compose.yaml` を、バックアップと一緒に保管しておく。ポートやタイムゾーンを環境変数で指定していても、その値は最初の起動のときに設定のデータベースに書き込まれているので、`/cf` を戻せば引き継がれる。

## モジュールで定期的に取る

マーケットプレイスにはバックアップを管理画面から取り、スケジュールで自動的に取るためのモジュール（Backup&Recovery module）がある。開発元のドキュメントによれば、Docker でこのモジュールを使うには、コンテナを `--privileged` で動かす必要がある。権限を広げたくないなら、上の方法をホストの cron で動かすほうが簡単である。
