# `--symmetric`: パスフレーズだけで暗号化する

相手の公開鍵がない、あるいは相手が `gpg` の鍵を持っていないとき、パスフレーズだけで暗号化するやり方がある。自分用のバックアップや、パスフレーズを別の経路で伝えられる相手との受け渡しに向いている。

```console
$ printf '秘密のメモ\n' > memo.txt
$ gpg --batch --pinentry-mode loopback --passphrase 'correct horse' --symmetric --output memo.gpg memo.txt
$ gpg --list-packets memo.gpg 2>/dev/null | head -4
# off=0 ctb=8c tag=3 hlen=2 plen=13
:symkey enc packet: version 4, cipher 9, aead 0, s2k 3, hash 8
	salt BF629D5E1D6ED4CF, count 65011712 (255)
# off=15 ctb=d2 tag=18 hlen=2 plen=78 new-ctb
```

`--symmetric`（`-c`）は、パスフレーズで共通鍵を作って暗号化する。実行例は画面で入力する代わりに、`--passphrase` でパスフレーズを渡した。**`--passphrase` でコマンドラインに書いたパスフレーズは、`ps` の出力などで、同じマシンの他のユーザーに見える。** 実験のとき以外は pinentry の画面で入力するか、`--passphrase-file` や `--passphrase-fd` でファイルや標準入力から渡す。

復号は通常の `--decrypt` で行う。

```console
$ gpg --batch --pinentry-mode loopback --passphrase 'correct horse' --decrypt memo.gpg
gpg: AES256.CFB encrypted data
gpg: encrypted with 1 passphrase
秘密のメモ
$ gpg --batch --pinentry-mode loopback --passphrase 'wrong' --decrypt memo.gpg; echo "終了コード: $?"
gpg: AES256.CFB encrypted data
gpg: encrypted with 1 passphrase
gpg: decryption failed: Bad session key
終了コード: 2
```

パスフレーズが違えば、復号は失敗する。

## 暗号化の方式を選ぶ

共通鍵暗号の方式は既定で AES-256 になる。`--cipher-algo` で変えられる。使える方式は `gpg --version` の `Cipher:` の行に出る。

```console
$ gpg --version | sed -n '/^Cipher/,/^Hash/p'
Cipher: IDEA, 3DES, CAST5, BLOWFISH, AES, AES192, AES256, TWOFISH,
        CAMELLIA128, CAMELLIA192, CAMELLIA256
Hash: SHA1, RIPEMD160, SHA256, SHA384, SHA512, SHA224
```

**パスフレーズで暗号化したファイルの強さは、パスフレーズの強さで決まる。** 公開鍵暗号と違って、ファイルを手に入れた人は、パスフレーズの推測を何度でも試せる。短い単語や、辞書にある言葉は避ける。
