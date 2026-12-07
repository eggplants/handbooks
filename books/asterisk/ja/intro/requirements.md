# 動作環境

Asterisk を入れる前に、手元の環境で動くかを知りたい。Linux であれば動く可能性が高く、公式が動作を確かめているのは x86 の Linux である。

## OS と CPU

公式ドキュメントは 32 ビットと 64 ビットの x86 プラットフォームで、サポートが終わっていない CentOS、RHEL、Fedora、Ubuntu、Debian を、プロジェクトが試験してサポートする対象にしている。それ以外の Linux や OS への対応は、コミュニティの手で行われる最善努力のものである（出典: 公式ドキュメントの Supported Platforms）。ソースの `README.md` には、macOS と BSD 系でも動くという報告があると書かれている。

本書の実行例はすべて x86_64 の Debian 13（trixie）で、Docker のコンテナの中で動かした。

## コンパイラ

Asterisk のビルドには GCC が必要である。Asterisk 1.8 以降は GCC の拡張機能（`RAII_VAR` マクロの実装に使う）に依存するからである。一部のモジュールが C++ で書かれているので、`g++` も入れる。Clang への対応は公式ドキュメントに作業中と書かれているだけで、確かめていない。

## ライブラリ

`./configure` の段階で、次のライブラリが見つからないとエラーになる。

| 必須のライブラリ | 用途 |
|---|---|
| `libedit` | CLI の行編集 |
| `libuuid` | 識別子の生成 |
| `libsqlite3` | 内蔵データベース（AstDB）の保存先 |
| `libjansson` 2.11 以降 | JSON の処理。`./configure --with-jansson-bundled` なら同梱のものを使う |

Asterisk に同梱される PJSIP（SIP の実装）は、既定でソースから取得してビルドする（`--with-pjproject-bundled` が既定）。この取得とビルドのために、`wget`、`bzip2`、`patch` が要る。ほかの機能ごとのライブラリ（`libssl`、`libcurl`、`libsrtp2`、`unixODBC`、`libspeex`、`libogg`、`libvorbis` など）は、入っていなければその機能のモジュールがビルドされない。TLS や SRTP、ODBC を使うなら、先に入れておく必要がある。

必要なパッケージを一括して入れるスクリプトが `contrib/scripts/install_prereq` である。使い方は[「ソースからビルドする」](../install/build.md)で実行する。

## 電話機とハードウェア

IP 電話機（SIP）だけで使うなら、特別なハードウェアは要らない。アナログ電話機や ISDN などの従来の回線を直接つなぐには、対応するカードが要る。`README.md` は、Sangoma のアナログ、デジタルのインターフェースカード全般と、PortAudio が対応する全二重のサウンドカード、Xorcom Astribank チャンネルバンクを対応ハードウェアに挙げている。本書は SIP だけを扱い、カードの設定には立ち入らない。

## 動かした環境

本書の実行例は Asterisk のコンテナ（`pbx` と、外線の事業者役の `itsp`）、電話機役のコンテナ（`alice`、`bob`、`carol`、SIP クライアントの baresip）を、Docker のブリッジネットワーク `192.168.50.0/24` に置いて動かした。`pbx` のアドレスは `192.168.50.10` である。電話機側の操作は「alice が 600 に発信する」のように文章で書く。
