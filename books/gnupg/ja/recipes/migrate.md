# 鍵をバックアップして別のマシンへ移す

新しいマシンに買い替えるときや、鍵のバックアップを取るときは、秘密鍵と、信頼の設定を書き出す。公開鍵だけでなく、秘密鍵のファイルがあれば、鍵を使える状態を再現できる。

パスフレーズ付きの鍵を作って、書き出す。

```console
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --quick-gen-key 'dan <dan@example.com>'
gpg: directory '/home/alice/.gnupg' created
gpg: /home/alice/.gnupg/trustdb.gpg: trustdb created
gpg: directory '/home/alice/.gnupg/openpgp-revocs.d' created
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/F654F198B5DBB2B5CD3F1A36F8897F591D38F253.rev'
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --armor --export-secret-keys dan@example.com > dan.sec.asc
$ gpg --export-ownertrust > ownertrust.txt
$ ls -l dan.sec.asc ownertrust.txt
-rw-rw-rw- 1 alice alice 939 Dec  4 12:47 dan.sec.asc
-rw-rw-rw- 1 alice alice 163 Dec  4 12:47 ownertrust.txt
```

`dan.sec.asc` は秘密鍵で、`ownertrust.txt` は、所有者の信頼の設定である。**`dan.sec.asc` は、パスフレーズで保護されていても、盗まれる可能性のある場所に置かない。** 暗号化した外部ストレージや、オフラインの媒体に保管する。

移し先のマシンのつもりで、空のホームディレクトリに取り込む。

```console
$ mkdir -m 700 /tmp/newpc
$ export GNUPGHOME=/tmp/newpc
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --import dan.sec.asc
gpg: keybox '/tmp/newpc/pubring.kbx' created
gpg: /tmp/newpc/trustdb.gpg: trustdb created
gpg: key F8897F591D38F253: public key "dan <dan@example.com>" imported
gpg: key F8897F591D38F253: secret key imported
gpg: Total number processed: 1
gpg:               imported: 1
gpg:       secret keys read: 1
gpg:   secret keys imported: 1
$ gpg -K
/tmp/newpc/pubring.kbx
----------------------
sec   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      F654F198B5DBB2B5CD3F1A36F8897F591D38F253
uid           [ unknown] dan <dan@example.com>
ssb   cv25519 2026-12-04 [E]
      8B4B05B7A50B915CC26168DABB06C0AFC80E0996
```

鍵が移った。有効性が `unknown` になっているのは、所有者の信頼を、まだ移していないためである。

```console
$ gpg --import-ownertrust < ownertrust.txt
gpg: inserting ownertrust of 6
$ gpg -K
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
/tmp/newpc/pubring.kbx
----------------------
sec   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      F654F198B5DBB2B5CD3F1A36F8897F591D38F253
uid           [ultimate] dan <dan@example.com>
ssb   cv25519 2026-12-04 [E]
      8B4B05B7A50B915CC26168DABB06C0AFC80E0996
```

自分の鍵が `ultimate` に戻った。

## 秘密鍵のうち、副鍵だけを移す

主鍵を安全な場所に置いて、副鍵だけを日常のマシンに置く運用もできる。`--export-secret-subkeys` は、副鍵の秘密鍵だけを書き出す。

```console
$ unset GNUPGHOME
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --armor --export-secret-subkeys dan@example.com > dan.sub.asc
$ rm -rf /tmp/laptop; mkdir -m 700 /tmp/laptop
$ GNUPGHOME=/tmp/laptop gpg --batch --pinentry-mode loopback --passphrase 'secret' --import dan.sub.asc
gpg: keybox '/tmp/laptop/pubring.kbx' created
gpg: /tmp/laptop/trustdb.gpg: trustdb created
gpg: key F8897F591D38F253: public key "dan <dan@example.com>" imported
gpg: To migrate 'secring.gpg', with each smartcard, run: gpg --card-status
gpg: key F8897F591D38F253: secret key imported
gpg: Total number processed: 1
gpg:               imported: 1
gpg:       secret keys read: 1
gpg:   secret keys imported: 1
$ GNUPGHOME=/tmp/laptop gpg -K
/tmp/laptop/pubring.kbx
-----------------------
sec#  ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      F654F198B5DBB2B5CD3F1A36F8897F591D38F253
uid           [ unknown] dan <dan@example.com>
ssb   cv25519 2026-12-04 [E]
      8B4B05B7A50B915CC26168DABB06C0AFC80E0996
```

主鍵の行が `sec#` になっている。`#` は、秘密鍵がこのマシンにないことを示す。この状態では、副鍵の署名や復号は使えるが、新しい副鍵を足したり、有効期限を延ばしたりといった、主鍵が必要な操作はできない。
