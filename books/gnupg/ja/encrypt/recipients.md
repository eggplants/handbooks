# `--encrypt` / `--recipient`: 宛先を指定して暗号化する

ボブにだけ送るなら、宛先は一人でよい。ただし、決まった複数人に同じ資料を送る、送った内容を自分でも読み返したい、といった場面もある。宛先は `--recipient` を並べて増やす。

```console
$ printf '来月の予定\n' > plan.txt
$ gpg --encrypt --recipient bob@example.com --recipient alice@example.com --output plan.gpg plan.txt
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
$ gpg --list-packets plan.gpg 2>/dev/null | grep 'pubkey enc'
:pubkey enc packet: version 3, algo 18, keyid 4358F372415FEC25
:pubkey enc packet: version 3, algo 18, keyid 902AFD0826DB49E3
```

暗号化されたファイルに、宛先ごとの `pubkey enc packet` が入った。アリスとボブのどちらの秘密鍵でも、復号できる。

```console
$ gpg --decrypt plan.gpg
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
来月の予定
$ GNUPGHOME=$HOME/bobhome gpg --decrypt plan.gpg
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
来月の予定
```

## 宛先を省く

毎回自分を宛先に入れるのは面倒なので、設定ファイル `~/.gnupg/gpg.conf` に `encrypt-to` を書くと、常に宛先に加えられる。コマンドラインでは `--encrypt-to` を使う。

```console
$ gpg --encrypt --encrypt-to alice@example.com --recipient bob@example.com --output plan2.gpg plan.txt
$ gpg --decrypt plan2.gpg
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
来月の予定
```

`--recipient` を省くと、`gpg` は宛先を対話で尋ねる。スクリプトで使うときは、必ず `--recipient` で渡す。

## 宛先を隠す

暗号化されたファイルには、どの鍵宛てかを示すキー ID が入っている。宛先を隠したいときは、`--hidden-recipient`（`-R`）を使う。

```console
$ gpg --encrypt --hidden-recipient bob@example.com --output plan3.gpg plan.txt
$ gpg --list-packets plan3.gpg 2>/dev/null | grep 'pubkey enc'
:pubkey enc packet: version 3, algo 18, keyid 0000000000000000
$ GNUPGHOME=$HOME/bobhome gpg --decrypt plan3.gpg
gpg: encrypted with ECDH key, ID 0000000000000000
gpg: anonymous recipient; trying secret key 4358F372415FEC25 ...
gpg: okay, we are the anonymous recipient.
来月の予定
```

キー ID の欄が `0000000000000000` になっている。受け取った側の `gpg` は持っている秘密鍵を順に試して復号する。

## 出力ファイルが既にあるとき

`--output` で指定したファイルが既にあると、`gpg` は上書きするかを尋ねる。`--batch` では尋ねられずに、失敗する。

```console
$ gpg --batch --encrypt --recipient bob@example.com --output plan.gpg plan.txt
gpg: plan.txt: encryption failed: File exists
$ gpg --batch --yes --encrypt --recipient bob@example.com --output plan.gpg plan.txt
```

上書きしてよいときは `--yes` を付ける。
