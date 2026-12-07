# ソースからビルドする

パッケージで入る Asterisk は古いか、そもそも配布されていない（[「ディストリビューションのパッケージ」](packages.md)）。24 系の LTS を使うには、ソースからビルドする。流れはソースの取得、前提パッケージの用意、`./configure`、モジュールの選択、`make`、`make install` の順で、サンプルの設定ファイルを置いて終わる。

以下の例はまっさらな Debian 13（trixie）のコンテナで、root として実行した。8 コアの環境である。

## ソースを取得する

```console
$ wget -q https://downloads.asterisk.org/pub/telephony/asterisk/asterisk-24.0.0.tar.gz
$ wget -q https://downloads.asterisk.org/pub/telephony/asterisk/asterisk-24.0.0.sha256
$ ls -l asterisk-24.0.0.tar.gz
-rw-r--r-- 1 root root 26477455 Nov  5 13:20 asterisk-24.0.0.tar.gz
$ sha256sum -c asterisk-24.0.0.sha256
asterisk-24.0.0.tar.gz: OK
$ tar xzf asterisk-24.0.0.tar.gz
$ cd asterisk-24.0.0
$ ls -d */ | tr '\n' ' '
ChangeLogs/ addons/ agi/ apps/ autoconf/ bridges/ build_tools/ cdr/ cel/ channels/ codecs/ configs/ contrib/ doc/ formats/ funcs/ images/ include/ main/ menuselect/ pbx/ phoneprov/ res/ rest-api-templates/ rest-api/ sounds/ static-http/ tests/ third-party/ utils/
```

tarball は 26,477,455 バイト（約 25 MiB）である。同じ場所に SHA-256 のファイルがあるので、ダウンロードの破損や差し替えを調べるために照合する。サポート中の系列は `asterisk-24-current.tar.gz` という名前でも置かれ、その系列の最新のリリースを指す（[「リリースの系列とバージョンの選び方」](../architecture/versions.md)）。ここではバージョンを固定するため、`asterisk-24.0.0.tar.gz` を使った。

展開した中に、`channels`（チャンネルドライバー）、`apps`（アプリケーション）、`res`（リソース）、`configs`（サンプルの設定）、`contrib`（補助のスクリプト）などがある。モジュールの種類ごとにディレクトリが分かれている（[「モジュール: 機能を足し引きする単位」](../architecture/modules.md)）。

## `install_prereq`: 前提のパッケージを入れる

```console
$ ./contrib/scripts/install_prereq install 2>&1 | tail -n 3
#############################################
## install completed successfully
#############################################
```

`install_prereq` は、ディストリビューションを判別して、前提のパッケージをまとめて入れる。Debian 系では先に `aptitude` を入れ、足りないパッケージを `aptitude` で入れる。Red Hat 系は `yum`、SUSE 系、Gentoo、Arch もそれぞれのパッケージマネージャーを使う。Debian 13 では、依存を含めて約 400 のパッケージが入り、エラーなく終わった。`minimal` という引数を渡すと、ビルドツールの生成と基本のビルドに必要な最小限だけを入れる。

**前提のパッケージがすべて入っている状態で `install` を実行すると、何も表示せず、終了コード 1 で終わる。** 入れるものがないとき、スクリプトの最後の `grep` が何も見つけずに終了コード 1 を返し、`set -e` で止まるためで、失敗ではない。シェルスクリプトから呼ぶときは、この終了コードを失敗と取り違えない。

## `./configure`: ビルドの設定を作る

```console
$ wget -q https://downloads.asterisk.org/pub/telephony/asterisk/asterisk-24.0.0.tar.gz
$ tar xzf asterisk-24.0.0.tar.gz
$ cd asterisk-24.0.0
$ ./configure 2>&1 | tail -n 3
checking for libedit... no
checking for history_init in -ledit... no
configure: error: *** Please install the 'libedit' development package.
```

前提が足りないと、`./configure` は、足りないライブラリの名前を挙げて止まる。上はビルドツールと `wget`、`bzip2`、`patch` だけを入れたコンテナで実行した結果で、開発用の `libedit` がないと言われている。`libedit`、`uuid`、`sqlite3`、`jansson` は、ないとビルドが進まない。`jansson` は 2.11 以降が必要で、`./configure --with-jansson-bundled` を付けるとソースに同梱のものを使える。

前提がそろった環境では、`./configure` は、最後に次のように表示して終わる。

```console
$ ./configure 2>&1 | tail -n 5
configure: Package configured for:
configure: OS type  : linux-gnu
configure: Host CPU : x86_64
configure: build-cpu:vendor:os: x86_64 : pc : linux-gnu :
configure: host-cpu:vendor:os: x86_64 : pc : linux-gnu :
```

`./configure` は、同梱の PJSIP（pjproject）のソースもインターネットから取得してビルドの準備をする。取得するために、ネットワークと `wget`（BSD 系では `fetch`）が要る。ほかのライブラリ（TLS の `libssl`、SRTP の `libsrtp2`、ODBC の `unixODBC` など）は、見つからなくても `./configure` は止まらない。その機能のモジュールがビルドされないだけである。TLS や ODBC を使うつもりなら、ビルドの前に、対応するパッケージが入っていることを確かめる。

## `make menuselect`: ビルドするモジュールを選ぶ

```console
$ make menuselect.makeopts 2>&1 | tail -n 2
menuselect/menuselect --check-deps menuselect.makeopts
menuselect/menuselect --check-deps menuselect.makeopts
$ grep -E '^MENUSELECT_(CORE_SOUNDS|MOH|EXTRA_SOUNDS)=' menuselect.makeopts
MENUSELECT_CORE_SOUNDS=CORE-SOUNDS-EN-GSM
MENUSELECT_MOH=MOH-OPSOUND-WAV
MENUSELECT_EXTRA_SOUNDS=
$ menuselect/menuselect --enable CORE-SOUNDS-EN-ULAW --enable CORE-SOUNDS-JA-ULAW --enable MOH-OPSOUND-ULAW menuselect.makeopts
$ grep -E '^MENUSELECT_(CORE_SOUNDS|MOH|EXTRA_SOUNDS)=' menuselect.makeopts
MENUSELECT_CORE_SOUNDS=CORE-SOUNDS-EN-ULAW CORE-SOUNDS-EN-GSM CORE-SOUNDS-JA-ULAW
MENUSELECT_MOH=MOH-OPSOUND-WAV MOH-OPSOUND-ULAW
MENUSELECT_EXTRA_SOUNDS=
```

`make menuselect` を実行すると、端末に選択画面が出る。そこで、ビルドするモジュールと、`make install` のときにダウンロードする音声のパッケージを選べる。選んだ結果は `menuselect.makeopts` に保存される。画面を開かずに選ぶには、`menuselect/menuselect` に `--enable`、`--disable` を渡す。上の例は英語と日本語の音声（µ-law 形式）と、µ-law 形式の保留音を足している。

`menuselect.makeopts` の書き方は種類によって逆になる。音声のカテゴリ（`MENUSELECT_CORE_SOUNDS` など）には、ダウンロードするものが並ぶ。モジュールのカテゴリ（`MENUSELECT_APPS` など）には、ビルドしないものが並ぶ。たとえば、`chan_dahdi` は、DAHDI のライブラリがないので、`MENUSELECT_CHANNELS` に並ぶ。

既定の音声は英語の GSM 形式、保留音は WAV 形式である。電話機が `ulaw` で通話するなら、音声を `ulaw` 形式で用意しておくと、再生のたびの変換が要らない。音声のダウンロードは `make install` のときに行われ、このビルドでは、音声が 30 MB、保留音が 26 MB であった。

## `make` と `make install`

```console
$ time make -j8 2>&1 | tail -n 8
   [LD] res_rtp_asterisk.o -> res_rtp_asterisk.so
Building Documentation For: channels pbx apps codecs formats cdr cel bridges funcs tests main res addons
 +--------- Asterisk Build Complete ---------+
 + Asterisk has successfully been built, and +
 + can be installed by running:              +
 +                                           +
 +                make install               +
 +-------------------------------------------+

real	3m14.676s
user	13m34.829s
sys	1m27.346s
$ make install 2>&1 | tail -n 22
 + Asterisk has successfully been installed. +
 + If you would like to install the sample   +
 + configuration files (overwriting any      +
 + existing config files), run:              +
 +                                           +
 + For generic reference documentation:      +
 +    make samples                           +
 +                                           +
 + For a sample basic PBX:                   +
 +    make basic-pbx                         +
 +                                           +
 +                                           +
 +-----------------  or ---------------------+
 +                                           +
 + You can go ahead and install the asterisk +
 + program documentation now or later run:   +
 +                                           +
 +               make progdocs               +
 +                                           +
 + **Note** This requires that you have      +
 + doxygen installed on your local system    +
 +-------------------------------------------+
$ asterisk -V
Asterisk 24.0.0
```

`make` は 3 分 14 秒かかった（`-j8` で並列にビルドした）。ビルドの結果は既定では `/usr` の下に入る。`asterisk` の実行ファイルは `/usr/sbin`、モジュールは `/usr/lib/asterisk/modules`、音声は `/var/lib/asterisk/sounds` である。置き場所を変えるには、`./configure --prefix=` を使う。`make install` は、設定ファイルを置かない。設定ファイルは次の `make samples` で置く。

## `make samples`: サンプルの設定ファイルを置く

```console
$ make samples 2>&1 | tail -n 4
Installing file phoneprov/000000000000.cfg
Installing file phoneprov/polycom.xml
Installing file phoneprov/polycom_line.xml
Installing file phoneprov/snom-mac.xml
$ ls /etc/asterisk | wc -l
106
$ echo '; alice が書き足した行' >> /etc/asterisk/extensions.conf
$ make samples OVERWRITE=n 2>&1 | grep 'extensions.conf'
Skipping config file configs/samples/extensions.conf.sample
$ make samples 2>&1 | grep 'extensions.conf'
Installing file configs/samples/extensions.conf.sample
$ ls /etc/asterisk | grep extensions.conf
extensions.conf
extensions.conf.old
```

`make samples` は、`configs/samples` のサンプルを、`.sample` を外した名前で `/etc/asterisk` に置く。106 個のファイルができた。サンプルは設定の説明が中心で、使う設定のひな形として読む。

**`make samples` は、すでにある同名のファイルを `.old` に改名してから上書きする。** 上の例では、書き足した行のある `extensions.conf` が `extensions.conf.old` に退避されて、サンプルの内容に戻った。すでに設定した PBX で実行すると、設定が初期状態に戻る。既存のファイルを残して、足りないファイルだけ置くには、`make samples OVERWRITE=n` を使う（既存のファイルは `Skipping config file` と表示されて飛ばされる）。

サンプルとは別に、`make basic-pbx` は、架空の会社（Super Awesome Company）を想定した、小さな PBX の設定のひな形を置く。本書は設定を一から書くので、`make basic-pbx` は使わない。ここまでで Asterisk は入った。動かし方は[「起動と動作の確認」](start.md)で述べる。
