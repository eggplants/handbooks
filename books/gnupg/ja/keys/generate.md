# `--quick-gen-key`: アルゴリズムと有効期限を指定して鍵を作る

ユーザー ID だけを渡した鍵は、ほとんどの用途に足りる。用途に合わせて作り分けたいときは、ユーザー ID の後ろに、アルゴリズム、用途、有効期限を順に渡す。

```console
$ gpg --quick-gen-key <ユーザー ID> [<アルゴリズム> [<用途> [<有効期限>]]]
```

アルゴリズムか用途を指定すると、主鍵だけが作られ、副鍵は作られない。指定したくても主鍵と副鍵の両方がほしいときは、アルゴリズムと用途に `default` を渡す。有効期限だけを変える場合の例である。

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'alice <alice@example.com>' default default 1y
gpg: directory '/home/alice/.gnupg' created
gpg: /home/alice/.gnupg/trustdb.gpg: trustdb created
gpg: directory '/home/alice/.gnupg/openpgp-revocs.d' created
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/F740A8B8C71FA976B09E15F7324E74FA0E6B087A.rev'
$ gpg -K --keyid-format long
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2027-12-04
[keyboxd]
---------
sec   ed25519/324E74FA0E6B087A 2026-12-04 [SC] [expires: 2027-12-04]
      F740A8B8C71FA976B09E15F7324E74FA0E6B087A
uid                 [ultimate] alice <alice@example.com>
ssb   cv25519/3A691A761387B86A 2026-12-04 [E]
      EA6EA41F891BECA0D1765E673A691A761387B86A
```

有効期限は `2y`（2 年）、`6m`（6 か月）、`30d`（30 日）のように、数と単位で書ける。`2027-12-31` のような日付も使える。`never` を渡すと、期限のない鍵になる。有効期限は、鍵を作ったあとでも変えられる。変え方は[「`--quick-set-expire`: 有効期限を延ばす」](expire.md)で説明する。

## アルゴリズムを選ぶ

アルゴリズムには `default`、`rsa3072`、`rsa4096`、`ed25519` のような名前を渡す。名前の意味は次のとおりである。

| 指定 | 作られる鍵 |
|---|---|
| `default` | Ed25519 の主鍵と Curve25519 の暗号化用副鍵 |
| `rsa4096` など | RSA の鍵。主鍵だけが作られる |
| `ed25519` | 署名用の楕円曲線鍵。主鍵だけが作られる |
| `pqc` | ポスト量子暗号の Kyber を使う暗号化用副鍵を付けた鍵 |

古い環境にある `gpg` と鍵を交換するなら、広く対応している RSA を選ぶこともある。そうした相手がいなければ、`default` で足りる。

量子コンピューターで将来破られる可能性のある暗号を使いたくないときは、`pqc` を指定する。

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'pq <pq@example.com>' pqc
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/734D6C44109ABD724D1B60225C1AEA1C2B4AB1C5.rev'
$ gpg -K pq@example.com
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   2  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 2u
gpg: next trustdb check due at 2027-12-04
sec   brainpoolP384r1 2026-12-04 [SC] [expires: 2029-12-03]
      734D6C44109ABD724D1B60225C1AEA1C2B4AB1C5
uid           [ultimate] pq <pq@example.com>
ssb   ky768_bp256 2026-12-04 [E]
      5B37C136A44CBC8DFF41914BCB419F535A324ACBB9DB9663E81ED3F7FE5998A5
```

主鍵は Brainpool P-384 の曲線、暗号化用の副鍵は Kyber（ML-KEM）と Brainpool の組になった。`pqc` の鍵は Kyber に対応した `gpg` でないと暗号化に使えない。相手が古い `gpg` を使っていないか、確かめてから使う。

## 用途を選ぶ

用途には `sign`、`encr`、`auth`、`cert` を渡せる。複数あるときは、`sign,auth` のようにコンマで区切る。`cert` は、ほかの鍵に署名するだけの主鍵を作るときに使う。

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'erin <erin@example.com>' rsa4096 sign 1y
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/D0C13DD7BCA12DCEEB49E3366366394E554A7C6E.rev'
$ gpg -k erin@example.com
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   3  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 3u
gpg: next trustdb check due at 2027-12-04
pub   rsa4096 2026-12-04 [SC] [expires: 2027-12-04]
      D0C13DD7BCA12DCEEB49E3366366394E554A7C6E
uid           [ultimate] erin <erin@example.com>
```

用途に `sign` だけを指定した鍵は、暗号化の宛先には使えない。宛先にするには、暗号化用の副鍵を足す必要がある。副鍵の足し方は[「`--quick-add-key`: 副鍵を足す」](subkey.md)で説明する。

## `--full-gen-key`: 質問に答えて鍵を作る

`--full-generate-key`（`--full-gen-key`）は、アルゴリズム、鍵の長さ、有効期限、ユーザー ID を対話で尋ねる。選択肢を見ながら決められるが、本書のような手順書には載せにくいので、`--quick-gen-key` の指定で済ませることが多い。
