# `--gen-revoke`: 失効証明書を作る

ノート PC を電車に置き忘れたとする。パスフレーズを付けてあっても、拾った人が時間をかければ破られる可能性は残る。この鍵はもう使わないと、世の中に知らせる手段がほしい。それが失効証明書（revocation certificate）である。

![失効証明書を相手の鍵束に取り込むと、その鍵が失効として扱われるようになる図](../images/revoke.svg)

失効証明書は鍵に対する「この鍵を使わないでください」という署名つきの宣言で、秘密鍵で作る。取り込んだ人の `gpg` はその鍵での暗号化を拒むようになる。**失効証明書は鍵を作ったときに、すでに自動で作られている。**

```console
$ ls ~/.gnupg/openpgp-revocs.d/
2FD338D8F81B116C9016F77A24588DEDE66E3739.rev
```

`~/.gnupg/openpgp-revocs.d/` にある `<フィンガープリント>.rev` がその鍵の失効証明書である。ファイルの先頭には、取り扱いの注意が書かれている。

```console
$ head -8 ~/.gnupg/openpgp-revocs.d/*.rev
This is a revocation certificate for the OpenPGP key:

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid          alice <alice@example.com>

A revocation certificate is a kind of "kill switch" to publicly
declare that a key shall not anymore be used.  It is not possible
```

この証明書を取り込むと、鍵は取り消せない形で失効するので、先頭の行に `:` が付けてあり、そのままでは取り込めないようにしてある。使うときは、`BEGIN` の行頭の `:` を消す。**失効証明書は秘密鍵とは別の、安全な場所に控えておく。** 秘密鍵を失くしたときには、秘密鍵で新しく作ることができないからである。

## 失効の効果を試す

失効の影響が見えるように、アリスの公開鍵だけを持つ別の鍵束を作って、そこに取り込んでみる。

```console
$ F=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ gpg --export --armor alice > alice.pub.asc
$ mkdir -m 700 /tmp/h2 && gpg --homedir /tmp/h2 --import alice.pub.asc
gpg: keybox '/tmp/h2/pubring.kbx' created
gpg: /tmp/h2/trustdb.gpg: trustdb created
gpg: key 24588DEDE66E3739: public key "alice <alice@example.com>" imported
gpg: Total number processed: 1
gpg:               imported: 1
$ sed 's/^:-----BEGIN/-----BEGIN/' ~/.gnupg/openpgp-revocs.d/$F.rev > revoke.asc
$ gpg --homedir /tmp/h2 --import revoke.asc
gpg: key 24588DEDE66E3739: "alice <alice@example.com>" revocation certificate imported
gpg: Total number processed: 1
gpg:    new key revocations: 1
gpg: no ultimately trusted keys found
$ gpg --homedir /tmp/h2 -k alice
pub   ed25519 2026-12-04 [SC] [revoked: 2026-12-04]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ revoked] alice <alice@example.com>
$ echo hello | gpg --homedir /tmp/h2 --encrypt --recipient alice
gpg: alice: skipped: No public key
gpg: [stdin]: encryption failed: No public key
```

鍵の行に `[revoked]` が付き、暗号化は拒まれた。失効は取り込んだ鍵束にだけ効く。世界中の人に知らせるには、失効した公開鍵を、相手に配るか、鍵サーバーに送る。

## `--gen-revoke`: 手で作る

自動で作られた証明書はパスフレーズなしで使える形で、ディスクの `~/.gnupg/` の下にある。別の場所に置き換えたいときや、理由を付けて作り直したいときは、`--gen-revoke` で作る。

```console
$ gpg --output revoke.asc --gen-revoke alice@example.com
```

実行すると、`gpg` が理由（`0` は理由なし、`1` は鍵の漏えい、`2` は新しい鍵への置き換え、`3` は使わなくなった）と、補足の説明を尋ねる。**`--gen-revoke` は対話の操作で、`--batch` を付けると `can't do this in batch mode` で失敗する。** スクリプトから使うときは、回答を `--command-fd` で渡す。

```console
$ printf 'y\n1\nlost laptop\n\ny\n' | gpg --no-tty --pinentry-mode loopback --passphrase '' --command-fd 0 --output revoke2.asc --gen-revoke alice
$ head -2 revoke2.asc
-----BEGIN PGP PUBLIC KEY BLOCK-----
Comment: This is a revocation certificate
```

作った証明書を、印刷して金庫に入れるなど、秘密鍵とは別の場所に保管する。
