# SRTP: encrypt the audio

Even with SIP wrapped in TLS, the audio (RTP) still travels in plain text. To protect what is said in a call, encrypt the audio with SRTP.

## `media_encryption=sdes`: encrypt the audio

Write `media_encryption` in the `endpoint`. Its values are `no` (no encryption, the default), `sdes`, and `dtls`. `sdes` exchanges the SRTP keys by carrying them in the SDP inside SIP messages, and the official help asks you to use it together with an encrypted SIP path (TLS) so that the keys do not leak. `dtls` is the method that WebRTC uses, covered in [Setting up Asterisk for WebRTC](../webrtc/config.md).

Specify `sdes` in alice's `endpoint`.

```console
$ sed -i '0,/^type=endpoint/s//type=endpoint\nmedia_encryption=sdes/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

Have alice's phone, set to use SRTP (SDES), register again over TLS. Call 601 and examine the SIP messages while `Wait()` holds the call.

```console
$ bash -c "grep -E '^(m=audio|a=crypto)' /var/log/asterisk/full | sed 's/inline:.*/inline:…/'"
m=audio 10092 RTP/AVP 0 8 101
a=crypto:1 AES_CM_128_HMAC_SHA1_80 inline:…
m=audio 10092 RTP/AVP 0 8 101
a=crypto:1 AES_CM_128_HMAC_SHA1_80 inline:…
m=audio 17004 RTP/AVP 0 101
a=crypto:1 AES_CM_128_HMAC_SHA1_80 inline:…
$ asterisk -rx 'pjsip show channelstats' | grep alice
          alice-00000000     00:00:03 ulaw      154       0    0   0.000      0       0    0   0.001   0.000
```

Both the INVITE from the phone and the response from Asterisk have an `a=crypto` line. `AES_CM_128_HMAC_SHA1_80` is the encryption method, and what follows `inline:` is the key of this call (omitted here). Because the key is carried in the SDP, without TLS anyone who eavesdrops on the SIP messages can see it.

`Count` on the receiving side (`Receive`) of `pjsip show channelstats` is not 0. An `endpoint` that uses SRTP is excluded from `direct_media`, and its audio passes through Asterisk. The reason is that when phones exchange audio directly, Asterisk cannot hold the keys and so cannot handle the encryption.

## When a phone that cannot encrypt places a call

What happens if alice's `endpoint` demands `sdes` but alice's phone is set up so that it cannot use SRTP?

```console
$ grep -E 'ERROR|^SIP/2.0 4' /var/log/asterisk/full | cut -c1-150
SIP/2.0 401 Unauthorized
[Dec  7 12:52:26] ERROR[49528] res_pjsip_session.c:  alice: Couldn't negotiate stream 0:audio-0:audio:sendrecv (nothing)
SIP/2.0 488 Not Acceptable Here
```

The call is rejected with `488 Not Acceptable Here`, and the log shows `Couldn't negotiate stream`. If you also want calls with phones that cannot encrypt, add `media_encryption_optimistic=yes`. Asterisk then encrypts when it can, and when it cannot, it continues the call without encryption.

```console
$ sed -i '0,/^media_encryption=sdes/s//media_encryption=sdes\nmedia_encryption_optimistic=yes/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ asterisk -rx 'core show channels' | grep -E 'alice|active channel'
PJSIP/alice-00000001                                             601@internal:2                   Up      Wait(10)
1 active channel
$ grep -c 'a=crypto' /var/log/asterisk/full
0
```

The call goes through, and there are 0 `a=crypto` lines. Encryption was not possible, so the audio of this call is plain text. **`media_encryption_optimistic=yes` silently allows unencrypted calls.** Do not use it on a PBX where you want encryption to be mandatory.

## Calls between a side that encrypts and a side that does not

Each `endpoint` has its own encryption setting. What happens when alice (SRTP) and bob (no encryption) talk? Register alice's phone again with the SRTP setting, and call alice from bob.

```console
$ asterisk -rx 'bridge show all' | tail -n 1
852cd4d5-b864-4c54-86fd-15075779fcd1 <unknown>                                2 basic           simple_bridge   00:00:03
$ asterisk -rx 'pjsip show channelstats' | grep -E 'alice|bob'
 852cd4d5 alice-00000003     00:00:03 ulaw      157       0    0   0.000    152       0    0   0.001   0.000
 852cd4d5 bob-00000002       00:00:03 ulaw      152       0    0   0.000    157       0    0   0.001   0.000
```

The call goes through. Asterisk passes the audio by a different method on each leg: SRTP on the leg with alice and plain RTP on the leg with bob. **Encryption is done separately on each leg between a phone and Asterisk.** If the leg with bob is plain text, then even with SRTP on the leg with alice, the audio is unencrypted inside Asterisk and on the leg with bob. To protect every leg of a call, specify `media_encryption` on every `endpoint` and do not use `media_encryption_optimistic`.
