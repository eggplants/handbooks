# `--decrypt`: 復号の出力を読む

復号は、`--decrypt` に暗号化されたファイルを渡すだけだが、出力には、確かめておきたい情報が含まれている。

```console
$ printf 'hello\n' > hello.txt
$ gpg --encrypt --recipient alice --recipient bob --output hello.gpg hello.txt
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
$ gpg --decrypt hello.gpg
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
hello
```

標準出力に復号した内容が、標準エラー出力に `gpg:` で始まる行が出る。パイプで別のコマンドに渡すときは、標準出力だけが流れる。

```console
$ gpg --decrypt hello.gpg 2>/dev/null | wc -c
6
```

## 改ざんされたファイルを復号する

暗号化されたファイルが途中で書き換えられると、復号は失敗する。`gpg` は、暗号化と同時に、完全性を確かめる情報を付けている。

```console
$ cp hello.gpg broken.gpg
$ printf '\x00' | dd of=broken.gpg bs=1 seek=$(( $(stat -c %s broken.gpg) - 5 )) conv=notrunc 2>/dev/null
$ gpg --decrypt broken.gpg; echo "終了コード: $?"
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
gpg: gcry_cipher_checktag (final) failed: Checksum error
gpg: [don't know]: invalid packet (ctb=00)
gpg: WARNING: encrypted message has been manipulated!
gpg: [don't know]: invalid packet (ctb=00)
終了コード: 2
```

`WARNING: encrypted message has been manipulated!` は、本文が書き換えられたことを `gpg` が検出した警告で、終了コードは 0 ではない。`--output` でファイルに書き出す場合は、失敗するとファイルが残らない。

```console
$ gpg --output out.txt --decrypt broken.gpg 2>/dev/null; echo "終了コード: $?"
終了コード: 2
$ ls out.txt
ls: cannot access 'out.txt': No such file or directory
```

**標準出力に流す形では、復号が失敗しても、それまでに出力した内容は取り消せない。** スクリプトでは `gpg` の終了コードを必ず確かめる。

## パケットの構造を見る

どの方式で暗号化されているかは、`--list-packets` で分かる。

```console
$ gpg --list-packets hello.gpg 2>/dev/null
# off=0 ctb=84 tag=1 hlen=2 plen=94
:pubkey enc packet: version 3, algo 18, keyid 902AFD0826DB49E3
	data: [263 bits]
	data: [392 bits]
# off=96 ctb=84 tag=1 hlen=2 plen=94
:pubkey enc packet: version 3, algo 18, keyid 4358F372415FEC25
	data: [263 bits]
	data: [392 bits]
# off=192 ctb=d4 tag=20 hlen=2 plen=81 new-ctb
:ocb encrypted packet: cipher=9 aead=2 cb=16
	length: 81
# off=213 ctb=a3 tag=8 hlen=1 plen=0 indeterminate
:compressed packet: algo=2
# off=215 ctb=ac tag=11 hlen=2 plen=21
:literal data packet:
	mode b (62), created 1796388420, name="hello.txt",
	raw data: 6 bytes
```

`pubkey enc packet` が宛先ごとの鍵の包み、`ocb encrypted packet` が本文である。復号の秘密鍵を持っていなくても、構造は見られる。
