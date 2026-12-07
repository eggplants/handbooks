# モジュール: 機能を足し引きする単位

ある電話機が SIP でつながらない。原因を調べるとき、まず知りたいのは「SIP を扱うモジュールが読み込まれているか」だろう。モジュールの状態は CLI で調べられる。

## モジュールの種類

モジュールの種類はファイル名の先頭で分かれる。このビルドで読み込まれているモジュールの数も併せて示す。

| 先頭 | 役割 | 数 |
|---|---|---|
| `chan_` | チャンネルドライバー。電話機や外線との通信を扱う（`chan_pjsip`） | 7 |
| `app_` | ダイヤルプランのアプリケーション（`app_dial`、`app_voicemail`、`app_queue`） | 76 |
| `func_` | ダイヤルプランの関数（`func_strings`、`func_odbc`） | 59 |
| `res_` | 他のモジュールが使う資源。SIP の実装（`res_pjsip*`）、保留音、パーキング、ARI など | 127 |
| `codec_` | 音声の変換（`codec_ulaw`、`codec_gsm`） | 11 |
| `format_` | 音声ファイルの読み書き（`format_wav`、`format_gsm`） | 27 |
| `bridge_` | ブリッジの種類（二者通話、会議） | 7 |
| `cdr_` | 通話記録（CDR）の書き出し先 | 6 |
| `cel_` | 通話イベント記録（CEL）の書き出し先 | 4 |
| `pbx_` | ダイヤルプランの記述方式（`pbx_config`、`pbx_ael`、`pbx_lua`） | 6 |

`res_` の数が突出している。SIP の機能が `res_pjsip` と、その上に載る数十の `res_pjsip_*` に分かれているためである。

## `module show`: 読み込まれているモジュールを調べる

```console
$ asterisk -rx 'module show like pbx_'
Module                         Description                              Use Count  Status      Support Level
pbx_ael.so                     Asterisk Extension Language Compiler     0          Running          extended
pbx_config.so                  Text Extension Configuration             0          Running              core
pbx_dundi.so                   Distributed Universal Number Discovery ( 0          Running          extended
pbx_loopback.so                Loopback Switch                          0          Running              core
pbx_realtime.so                Realtime Switch                          0          Running          extended
pbx_spool.so                   Outgoing Spool Support                   0          Running              core
6 modules loaded
```

`like` に続く文字列を含むモジュールだけが出る。`Use Count` は、そのモジュールを今使っているもの（通話や他のモジュール）の数で、0 以外の間はアンロードできない。`Support Level` は、プロジェクトがそのモジュールをどの程度保守するかを表し、`core`、`extended`、`deprecated` がある。`deprecated` は、将来のバージョンで削除される。

引数なしの `module show` は全モジュールを出す。

```console
$ asterisk -rx 'module show' | tail -n 1
335 modules loaded
```

## `module unload` / `module load`: モジュールを入れ替える

モジュールは Asterisk を止めずに外せる。アプリケーションを提供するモジュールを外すと、そのアプリケーションが消える。

```console
$ asterisk -rx 'core show application PlayTones' | head -n 2

  -= Info about Application 'PlayTones' =-
$ asterisk -rx 'module unload app_playtones.so'
Unloaded app_playtones.so
$ asterisk -rx 'core show application PlayTones'
Your application(s) is (are) not registered
Command 'core show application PlayTones' failed.
$ asterisk -rx 'module load app_playtones.so'
Loaded app_playtones.so
$ asterisk -rx 'core show application PlayTones' | head -n 2

  -= Info about Application 'PlayTones' =-
```

**使用中のモジュールは `module unload` を実行しても外れない。** たとえば通話中のチャンネルが使っているコーデックのモジュールは、通話が終わるまで外せない。設定を読み直すだけなら、外して載せ直すより `module reload` のほうが安全である。

```console
$ asterisk -rx 'module reload res_musiconhold.so'
Module 'res_musiconhold.so' reloaded successfully.
```

## `modules.conf`: 起動時に読むモジュールを決める

起動時に読み込むモジュールは、`/etc/asterisk/modules.conf` が決める。`make samples` が置く内容は次のとおりである。

```console
$ grep -v '^;' /etc/asterisk/modules.conf | grep -v '^$'
[modules]
autoload=yes
noload = res_hep.so
noload = res_hep_pjsip.so
noload = res_hep_rtcp.so
noload = app_voicemail_imap.so
noload = app_voicemail_odbc.so
```

`autoload=yes` は、モジュールのディレクトリにあるモジュールを、すべて読み込む設定である。`noload` に挙げたモジュールだけが除外される。ここでは `res_hep` と、IMAP と ODBC に保存するボイスメールの二つのモジュールが外れている。使わないモジュールを `noload` に挙げておくと、起動が速くなり、攻撃を受ける面も減る。逆に、`autoload=no` として `load` で読むモジュールを一つずつ挙げる方法もある。

どのモジュールをビルドするかは、ビルドの段階（`make menuselect`）で選ぶ。これは[「ソースからビルドする」](../install/build.md)で述べる。
