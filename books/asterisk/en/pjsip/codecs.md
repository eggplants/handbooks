# Choosing codecs

You find that an old phone cannot speak `ulaw` and can use only `alaw`. What happens when it talks to alice's new phone? The call goes through, but Asterisk steps in and converts the audio. This section looks at how the conversion works and what it costs.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Dial(PJSIP/bob,30)
exten => 601,1,Answer()
 same => n,Wait(10)
 same => n,Hangup()
```

## The codecs this build can handle

A codec is a method of encoding audio. For telephone audio, the common ones are G.711 µ-law (`ulaw`), used in Japan and North America, G.711 A-law (`alaw`), used in Europe and elsewhere, and `g722`, which has higher quality.

```console
$ asterisk -rx 'core show codecs audio' | grep -E ' (ulaw|alaw|g722|gsm|ilbc|g729) '
       4 audio alaw         alaw                 100 (G.711 a-law)
      24 audio g722         g722                 110 (G722)
      19 audio g729         g729                  45 (G.729A)
       3 audio ulaw         ulaw                 100 (G.711 u-law)
       5 audio gsm          gsm                   40 (GSM)
      23 audio ilbc         ilbc                  35 (iLBC)
```

This list shows the codecs whose definitions are registered in Asterisk. Having a definition and being able to convert are separate things. `g729` is in the list, but this build has no conversion module for it and cannot handle `g729` calls. `core show translation` shows which combinations can be converted.

## The order of `allow` is the order of preference

A phone offers Asterisk a list of the codecs it can use. Asterisk picks one from the codecs that are in both that list and the `allow` of the `endpoint`. When several qualify, **the one written first in `allow` is chosen.** The order of the phone's offer does not take precedence.

The phone of alice offers `ulaw`, then `alaw`. Change the order of `allow` to `alaw`, `ulaw` and place a call from alice.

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

`NativeFormats` is `alaw`. The codec chosen was `alaw`, the first in `allow`, and not `ulaw`, the first in the phone's offer.

## When the two sides of a call use different codecs

Suppose alice's phone can use only `alaw` and bob's phone only `ulaw`. The `allow` of both `endpoint` sections permits `alaw` and `ulaw`, so the call goes through.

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

The `Codec` column shows `alaw` for alice and `ulaw` for bob. The channel of alice converts the `ulaw` audio to `alaw` before sending it out (`WriteTranscode`). The `Technology` of the bridge is `simple_bridge`, not the `native_rtp` seen earlier. When the codecs differ, the audio has to be extracted and converted, so `native_rtp`, which only forwards packets, cannot be used.

Conversion takes CPU. Converting between `ulaw` and `alaw` is light, but as simultaneous calls increase you need to estimate how much it takes. `core show translation` gives a rough measure of the time conversion takes. Rows are the source, columns are the destination, and the unit is microseconds per second of audio.

```console
$ asterisk -rx 'core show translation' | sed -n 4,6p | cut -c1-72
           ulaw  alaw   gsm  g726 g726aal2 adpcm slin8 slin12 slin16 sli
     ulaw     -  9150 15000 15000    15000 15000  9000  17000  17000  17
     alaw  9150     - 15000 15000    15000 15000  9000  17000  17000  17
```

Keep the phone settings and `allow` as close to the same as you can, so that the codecs of a call match. Unless you have a special reason, writing only `allow=ulaw` (`allow=alaw` in Europe and elsewhere) after `disallow=all` avoids conversion and is easy to manage.
