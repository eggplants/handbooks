# `--sign` / `--clearsign` / `--detach-sign`: 署名の形を選ぶ

署名は付け方で三つの形に分かれる。署名したあとのファイルをどう扱いたいかで選ぶ。

```console
$ printf '2026 年 12 月の議事録\n' > minutes.txt
$ gpg --sign minutes.txt
$ gpg --clearsign minutes.txt
$ gpg --detach-sign minutes.txt
$ ls -l minutes.txt*
-rw-rw-rw- 1 alice alice  28 Dec  4 12:47 minutes.txt
-rw-rw-rw- 1 alice alice 342 Dec  4 12:47 minutes.txt.asc
-rw-rw-rw- 1 alice alice 204 Dec  4 12:47 minutes.txt.gpg
-rw-rw-rw- 1 alice alice 147 Dec  4 12:47 minutes.txt.sig
```

| 形 | コマンド | できるファイル | 特徴 |
|---|---|---|---|
| 埋め込み | `--sign` | `minutes.txt.gpg` | 本文と署名が一つのバイナリになる。読むには `gpg` が要る |
| クリアテキスト | `--clearsign` | `minutes.txt.asc` | 本文がそのまま読める。メール本文に貼れる |
| 分離 | `--detach-sign` | `minutes.txt.sig` | 署名だけの別ファイル。本文は変わらない |

## `--sign`: 本文と署名を一つにする

`--sign`（`-s`）は、本文を圧縮し、署名を添えて、一つのファイルにする。出力は `gpg` で開く必要があり、取り出した内容に署名が付いているかを同時に確かめられる。

```console
$ gpg --decrypt minutes.txt.gpg
2026 年 12 月の議事録
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
gpg: Good signature from "alice <alice@example.com>" [ultimate]
```

`--decrypt` は、署名つきのファイルでも、本文を出力して署名を検証する。

## `--clearsign`: 読める形のまま署名する

`--clearsign` は、本文をそのまま残し、前後に署名を付ける。人が目で読めるので、メールや掲示、リリースノートに向く。

```console
$ cat minutes.txt.asc
-----BEGIN PGP SIGNED MESSAGE-----
Hash: SHA512

2026 年 12 月の議事録
-----BEGIN PGP SIGNATURE-----

iJEEARYKADkWIQQv0zjY+BsRbJAW93okWI3t5m43OQUCaxK2TRsUgAAAAAAEAA5t
YW51MiwyLjUrMS4xMiwyLDIACgkQJFiN7eZuNzmyVgD8CGdw/y8yo/Ffr8YKhuzC
dal6mzR4wItoEms2zkCK03MA/3BAp/Po3+Bze8mlaJ1rPk/XxrHu2YB0kz2XfamU
ddsI
=8w7l
-----END PGP SIGNATURE-----
$ gpg --verify minutes.txt.asc
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [ultimate]
gpg: WARNING: not a detached signature; file 'minutes.txt' was NOT verified!
```

`WARNING: not a detached signature` は、署名の検証が成功したあとに出ている。`--verify` に署名だけを渡すと、`gpg` は署名ファイルの名前から拡張子（`.asc`、`.sig`、`.gpg`）を除いた名前のファイルを、分離署名の対象として探す。ここでは、隣に `minutes.txt` があったので、それが検証されなかったことを知らせている。クリアテキストの署名は本文を含んでいるので、この警告が出ても、署名の検証には影響しない。

**クリアテキストの署名を貼った文書を人が編集すると、検証に失敗する。** 貼り付けるときは、行の折り返しや行末の空白が変わらないように気をつける。

## `--detach-sign`: 署名を別ファイルにする

`--detach-sign`（`-b`）は、本文を変えずに、署名だけを `.sig` として出力する。`--armor` を付けると、テキスト形式の `.asc` になる。

```console
$ gpg --armor --detach-sign --output minutes.txt.sig.asc minutes.txt
$ cat minutes.txt.sig.asc
-----BEGIN PGP SIGNATURE-----

iJEEABYKADkWIQQv0zjY+BsRbJAW93okWI3t5m43OQUCaxK2TRsUgAAAAAAEAA5t
YW51MiwyLjUrMS4xMiwyLDIACgkQJFiN7eZuNzlymwD/cTD2ALM6yLwLiecfNsWv
ruMhXJ2Hfz4l1a6kpF8UEOcBAKn+wo6c5njZrLKawH/UpALlqUcEtxr1dIWEg+MI
98EE
=ZYCm
-----END PGP SIGNATURE-----
```

配布物の署名はこの形が多い。受け取った人は `--verify 署名 本文` で確かめる。

## 署名に使う鍵を選ぶ

秘密鍵が複数あるときに、`-u` も `default-key` も指定しないと、`gpg` は鍵束から署名に使う鍵を自動で選ぶ。使う鍵は `--local-user`（`-u`）で選べる。次の例では `work` のメールアドレスの鍵を新しく作ってから署名した。

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'alice <alice@work.example.com>' > /dev/null 2>&1
$ gpg --detach-sign --output minutes2.sig minutes.txt
$ gpg --verify minutes2.sig minutes.txt
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   2  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 2u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
gpg: Good signature from "alice <alice@example.com>" [ultimate]
$ gpg --local-user alice@example.com --detach-sign --output minutes3.sig minutes.txt
$ gpg --verify minutes3.sig minutes.txt
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg:                issuer "alice@example.com"
gpg: Good signature from "alice <alice@example.com>" [ultimate]
```

`-u` を付けなかった署名は、新しく作った鍵ではなく、元の鍵のものになった。`gpg` が自動で選ぶのは、鍵束の順に調べて最初に見つかる、署名に使える鍵である。秘密鍵のない鍵、期限切れの鍵、失効した鍵は、署名に使えない。`gpg -K` の一覧も、鍵束の順に並ぶ。

`keyboxd` の鍵束は、鍵を作った順ではなく、主鍵のフィンガープリントの順に並ぶ。新しく作った鍵が元の鍵より先に来るかどうかは、その鍵のフィンガープリントしだいなので、作るたびに結果が変わることがある。従来の `pubring.kbx` では、鍵を足した順に並ぶ。

**意図しない鍵で署名しないために、秘密鍵が複数あるときは、`gpg.conf` の `default-key` か `-u` で、使う鍵を決めておく。**
