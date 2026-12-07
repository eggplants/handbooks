# 音声プロンプトの言語を切り替える

案内の音声を日本語にしたい。どこで、どの言語を指定するのかを、確かめる。

## 音声ファイルの置き場所

音声は `/var/lib/asterisk/sounds` の下に、言語の名前のディレクトリで分かれている。

```console
$ ls /var/lib/asterisk/sounds
custom
en
ja
$ bash -c "ls /var/lib/asterisk/sounds/en | wc -l; ls /var/lib/asterisk/sounds/ja | wc -l"
726
373
```

`en` と `ja` がある。`ja` には、`en` にあるプロンプトと同じ名前のファイル（`hello-world`、`vm-intro` など）が、日本語の音声として入っている。ファイルは、拡張子で形式（`.ulaw`、`.gsm`）が分かれ、チャンネルのコーデックに合うものが選ばれる。日本語の音声はビルドのとき、`menuselect` で `CORE-SOUNDS-JA-ULAW` を選んで入れた（[「ソースからビルドする」](../install/build.md)）。

## 言語を指定する三つの場所

| 場所 | 書き方 | 範囲 |
|---|---|---|
| `asterisk.conf` | `defaultlanguage = ja` | 全体の既定。何も指定がないときに使われる |
| `endpoint` | `language=ja` | その内線から来た通話 |
| ダイヤルプラン | `Set(CHANNEL(language)=ja)` | その通話の、これ以降 |

いまの既定は `core show settings` で分かる。

```console
$ bash -c "asterisk -rx 'core show settings' | grep -i 'language'"
  Default language:            en
  Language prefix:             Enabled
```

`Default language` は `en` である。範囲の狭い指定が広い指定に優先される。`endpoint` に `language=ja` を書いて、alice から `600`（`hello-world`）を再生してみる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()

exten => 801,1,Answer()
 same => n,Set(CHANNEL(language)=ja)
 same => n,Playback(hello-world)
 same => n,Hangup()

exten => 802,1,Answer()
 same => n,Set(CHANNEL(language)=fr)
 same => n,Playback(hello-world)
 same => n,Hangup()
```

```console
$ sed -i '/^\[endpoint-internal\](!)/a language=ja' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'dialplan reload'
Dialplan reloaded.
$ asterisk -rx 'pjsip show endpoint alice' | grep -E '^ language'
 language                           : ja
```

```console
$ bash -c "grep Playing /var/log/asterisk/full | sed 's/.*Playing //'"
'hello-world.ulaw' (language 'ja')
```

`(language 'ja')` と出ており、`ja` ディレクトリの `hello-world` が再生された。電話をかけた内線に `language=ja` を指定しただけで、ダイヤルプランを変えずに、案内が日本語になった。

通話の途中で言語を変えたいときは、ダイヤルプランで `Set(CHANNEL(language)=...)` を使う。たとえば、「英語は 1、日本語は 2」を `Background()` で尋ねて、押された番号で `Set()` し、以降の案内を切り替える。

## 言語のディレクトリにファイルがないとき

存在しない言語を指定すると、どうなるか。`fr`（フランス語）を指定する。`/var/lib/asterisk/sounds/fr` はない。

```console
$ bash -c "grep Playing /var/log/asterisk/full | sed 's/.*Playing //'"
'hello-world.ulaw' (language 'fr')
```

ログは `(language 'fr')` と出るが、再生されたのは英語の `hello-world` である。ファイルの探し方は指定した言語（`fr_CA` のように地域を付けた形なら、`_` 以降を落とした `fr`）、言語の指定なし、既定の言語（`en`）の順である（ソースの `main/file.c`）。**指定した言語にファイルがなければ、エラーにはならずに、英語の音声が流れる。** 音声が、期待した言語になっていないときは、ログに出る言語の名前ではなく、ディレクトリに実際にファイルがあるかを確かめる。

音声ファイルの置き場所には言語のディレクトリのほかに、自分で録音した音声を置く場所も必要になる。独自の案内の録音は[「自動応答を組み立てる」](../auto-attendant/build.md)で扱う。
