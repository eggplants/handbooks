# コーデックの選択

古い電話機が `ulaw` を話せず `alaw` しか使えないと分かった。alice の新しい電話機と通話させると、どうなるのか。通話は成立するが、そのとき Asterisk が間に入って音声を変換する。変換のしくみと、その費用を見ておく。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Dial(PJSIP/bob,30)
exten => 601,1,Answer()
 same => n,Wait(10)
 same => n,Hangup()
```

## このビルドで扱えるコーデック

コーデックは音声を符号化する方式である。電話の音声には日本と北米で使われる G.711 µ-law（`ulaw`）、欧州などで使われる G.711 A-law（`alaw`）、より高い音質の `g722` がよく使われる。

```console
$ asterisk -rx 'core show codecs audio' | grep -E ' (ulaw|alaw|g722|gsm|ilbc|g729) '
       4 audio alaw         alaw                 100 (G.711 a-law)
      24 audio g722         g722                 110 (G722)
      19 audio g729         g729                  45 (G.729A)
       3 audio ulaw         ulaw                 100 (G.711 u-law)
       5 audio gsm          gsm                   40 (GSM)
      23 audio ilbc         ilbc                  35 (iLBC)
```

この一覧は、Asterisk に定義が登録されたコーデックである。定義があることと、変換できることは別で、`g729` は一覧にあっても、このビルドには変換のモジュールがなく、`g729` の通話を扱えない。変換できる組み合わせは `core show translation` で分かる。

## `allow` の並びが優先順位になる

電話機は使えるコーデックを一覧にして Asterisk に提案する。Asterisk はその一覧と、`endpoint` の `allow` の両方に含まれるコーデックから一つを選ぶ。複数が当てはまるときは、**`allow` に先に書いたほうが選ばれる。** 電話機の提案の順は優先されない。

alice の電話機は `ulaw`、`alaw` の順に提案する。`allow` の順を `alaw`、`ulaw` に変えて、alice から発信してみる。

```console
$ sed -i 's/^allow=ulaw/allow=alaw,ulaw/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ grep -n '^allow' /etc/asterisk/pjsip.conf
11:allow=alaw,ulaw
29:allow=alaw,ulaw
```

```console
$ asterisk -rx 'core show channel PJSIP/alice-00000000' | grep -E 'NativeFormats|WriteFormat|ReadFormat'
  NativeFormats: (alaw)
    WriteFormat: alaw
     ReadFormat: alaw
```

`NativeFormats` が `alaw` で、電話機の提案で先頭だった `ulaw` ではなく、`allow` の先頭の `alaw` が選ばれた。

## 通話の両側でコーデックが違うとき

alice の電話機が `alaw` だけ、bob の電話機が `ulaw` だけを使えるとする。`endpoint` の `allow` はどちらも `alaw`、`ulaw` を許しているので、通話は成立する。

```console
$ asterisk -rx 'pjsip show channelstats' | grep -E 'alice|bob'
 a3311f5e alice-00000000     00:00:05 alaw      152       0    0   0.000    154       0    0   0.001   0.000
 a3311f5e bob-00000001       00:00:05 ulaw      154       0    0   0.000    152       0    0   0.001   0.000
$ asterisk -rx 'core show channel PJSIP/alice-00000000' | grep -E 'NativeFormats|WriteFormat|ReadFormat|Transcode'
  NativeFormats: (alaw)
    WriteFormat: ulaw
     ReadFormat: alaw
 WriteTranscode: Yes (ulaw@8000)->(alaw@8000)
  ReadTranscode: No
$ asterisk -rx 'bridge show all' | tail -n 1
a3311f5e-28fc-4ece-9b76-038221f5e65b <unknown>                                2 basic           simple_bridge   00:00:03
```

`Codec` の列に、alice が `alaw`、bob が `ulaw` と出ている。alice のチャンネルは `ulaw` の音声を `alaw` に変換してから送り出している（`WriteTranscode`）。ブリッジの `Technology` はさきほどの `native_rtp` ではなく `simple_bridge` である。コーデックが違うと、音声を取り出して変換する必要があり、パケットを転送するだけの `native_rtp` は使えない。

変換には、CPU が要る。`ulaw` と `alaw` の変換は軽いが、同時の通話が増えると、どれだけ要るかを見積もる必要がある。変換にかかる時間の目安は `core show translation` に出る。行が変換元、列が変換先で、単位は 1 秒分の音声あたりのマイクロ秒である。

```console
$ asterisk -rx 'core show translation' | sed -n 4,6p | cut -c1-72
           ulaw  alaw   gsm  g726 g726aal2 adpcm slin8 slin12 slin16 sli
     ulaw     -  9150 15000 15000    15000 15000  9000  17000  17000  17
     alaw  9150     - 15000 15000    15000 15000  9000  17000  17000  17
```

通話のコーデックがそろうよう、電話機の設定と `allow` を、できるだけ同じにしておく。特別な事情がなければ、`disallow=all` のあとに `allow=ulaw`（欧州などは `allow=alaw`）だけを書くのが、変換が起きず、扱いやすい。
