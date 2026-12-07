# 起動と動作の確認

`make install` が終わっても、Asterisk はまだ動いていない。誰の権限で起動するのか、動いているかをどう確かめるのか。ここでは、起動から CLI での確認までを行う。

## `asterisk`: 起動する

引数なしの `asterisk` は、デーモンとして裏で動きはじめる。root で実行しても、`asterisk.conf` の `runuser` と `rungroup` に指定したユーザーへ権限を落とす。サンプルの `asterisk.conf` では、この二行がコメントアウトされている。外から攻撃を受けた場合に被害を受ける範囲を狭めるため、`asterisk` ユーザーを作ったうえで、コメントを外しておく。

```ini
; /etc/asterisk/asterisk.conf
[options]
runuser = asterisk
rungroup = asterisk
```

次のように、起動して、動いているプロセスの所有者を確かめる。

```console
$ asterisk -rx 'core stop now'
$ asterisk -rx 'core show uptime'
Unable to connect to remote asterisk (does /var/run/asterisk/asterisk.ctl exist?)
$ asterisk
$ asterisk -rx 'core waitfullybooted'
Unable to connect to remote asterisk (does /var/run/asterisk/asterisk.ctl exist?)
$ ps -o user=,args= -C asterisk
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk asterisk
```

動いていない Asterisk に `-rx` で接続しようとすると、制御用ソケット `/var/run/asterisk/asterisk.ctl` が無いと言われる。**このメッセージは、Asterisk が動いていないときのほか、CLI を実行するユーザーにソケットを開く権限がないときにも出る。** 後者の場合は、`ps` で Asterisk のプロセスを確かめて、動いているのにつながらないなら権限を疑う。

### 起動のオプション

| オプション | 内容 |
|---|---|
| `-f` | 裏に回らず、前面で動く。コンテナや systemd のように、プロセスを監視する仕組みの下で使う |
| `-c` | 起動した端末に CLI を出す。前面で動く |
| `-U <ユーザー>`、`-G <グループ>` | 権限を落とす先。`asterisk.conf` の `runuser`、`rungroup` の代わりになる |
| `-C <ファイル>` | `asterisk.conf` の場所を変える |
| `-v` | 表示を詳しくする。`-vvv` のように重ねるほど詳しい |
| `-m` | コンソールへのデバッグ表示と出力を止める |

`asterisk -h` で全部のオプションが分かる。

### systemd で動かす

ソースの `contrib/systemd/asterisk.service` に、systemd のユニットの例がある。`User=asterisk`、`Group=asterisk` で動かし、`ExecStart=/usr/sbin/asterisk -mqf -C /etc/asterisk/asterisk.conf` で前面で起動し、`ExecReload=/usr/sbin/asterisk -rx 'core reload'` で設定の再読み込みを行う。`Type=notify` を使うので、Asterisk をビルドするときに `libsystemd` が必要になる。Debian 系や Red Hat 系では、`make config` が `/etc/init.d` の起動スクリプトを置く。本書の環境はコンテナで systemd が動かないので、この部分は動かして確かめていない。

## `asterisk -r`: CLI につなぐ

動いている Asterisk に接続するには `asterisk -r` を使う。`-v` を重ねると、通話の処理の様子（どの番号に入り、どのアプリケーションが動いたか）が流れる。`asterisk -rvvv` が、Asterisk の動作を観察するときの基本の形である。

一つのコマンドだけを実行して戻るには `-x` を使う。本書の実行例はこれで書く。

```console
$ asterisk -rx 'core show version'
No such command 'core show version' (type 'core show help core' for other possible commands)
$ asterisk -rx 'core show uptime'
System uptime: 0 seconds
Last reload: 0 seconds
$ asterisk -rx 'core show settings' | head -n 12
No such command 'core show settings' (type 'core show help core' for other possible commands)
```

CLI のコマンドは Tab キーで補完できる。コマンドの一覧は `core show help`、一つのコマンドの説明は `core show help <コマンド>` で出る。

```console
$ asterisk -rx 'core show help core show uptime'
Usage: core show uptime [seconds]
       Shows Asterisk uptime information.
       The seconds word returns the uptime in seconds only.
```

### よく使うコマンド

| コマンド | 内容 |
|---|---|
| `core show channels` | 今あるチャンネル（通話）を一覧する |
| `core set verbose <レベル>` | CLI に流す情報の詳しさを変える |
| `core reload` | 全モジュールの設定を読み直す |
| `module reload <モジュール>` | 一つのモジュールの設定だけを読み直す |
| `dialplan reload` | ダイヤルプランだけを読み直す |
| `core stop gracefully` | 新しい通話を受け付けず、いま続いている通話がすべて終わってから終了する |
| `core stop now` | 通話を切って、すぐに終了する |
| `core restart gracefully` | `core stop gracefully` と同じ条件で、終了ではなく再起動する |

運用中の PBX では `core stop now` や `core restart now` を使うと、通話中の人の電話が切れる。設定の変更を反映するだけなら、再起動ではなく `core reload` か、対象のモジュールの `module reload` を使う。

## 動作を確かめる

起動の確認は次の三つである。

- `core show version` がバージョンを返す。
- `core show uptime` が稼働時間を返す。
- `module show` が、期待するモジュールを一覧に載せる。

ログも見る。起動時の問題（読み込めなかったモジュール、設定ファイルの誤り）は、`/var/log/asterisk/full` に残る。

```console
$ grep -c . /var/log/asterisk/full
118
$ grep -E 'ERROR|WARNING' /var/log/asterisk/full | head -n 6
[Dec  7 12:39:43] ERROR[46072] res_config_ldap.c: No directory URL or host found.
[Dec  7 12:39:43] ERROR[46072] res_config_ldap.c: Cannot load LDAP RealTime driver.
[Dec  7 12:39:43] WARNING[46072] res_phoneprov.c: Unable to find a valid server address or name.
[Dec  7 12:39:43] WARNING[46072] loader.c: Some non-required modules failed to load.
[Dec  7 12:39:43] WARNING[46072] loader.c: Module 'res_adsi' has been loaded but may be removed in a future release.
[Dec  7 12:39:43] WARNING[46072] loader.c: Module 'app_adsiprog' has been loaded but may be removed in a future release.
```

サンプルの設定のままで起動すると、使わないモジュール（LDAP、電話機の自動設定など）が、設定が足りないという理由で読み込みを辞退して、ERROR や WARNING を出す。これは、サンプルの設定が「説明のためのもの」で、動かす前提でないためである。自分の設定を書いたあとで、不要なモジュールを `modules.conf` の `noload` に挙げると消える（[「モジュール: 機能を足し引きする単位」](../architecture/modules.md)）。
