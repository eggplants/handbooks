# `GNUPGHOME`: 鍵束を切り替える

別の鍵束を使いたいことがある。普段の鍵に触れずに実験する、プロジェクトごとに署名の鍵を分ける、CI で使い捨ての鍵束を作る、といった場面である。ホームディレクトリは環境変数 `GNUPGHOME` か、`--homedir` で切り替えられる。

```console
$ gpg -k
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ GNUPGHOME=$HOME/bobhome gpg -k
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [ultimate] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [  full  ] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

同じ `gpg -k` がホームディレクトリに応じて別の鍵を出した。鍵束だけでなく、設定ファイルも、`gpg-agent` やその他のデーモンも、ホームディレクトリごとに別々に動く。

`--homedir` はコマンドラインでだけ使えるオプションで、`GNUPGHOME` より優先される。

```console
$ gpg --homedir $HOME/bobhome -k
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [ultimate] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [  full  ] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

## 使い捨ての鍵束を作る

テストなどで、使い捨ての鍵束を作るなら、アクセス権を `700` にした空のディレクトリを用意する。

```console
$ mkdir -m 700 /tmp/scratch
$ GNUPGHOME=/tmp/scratch gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'test <test@example.com>'
gpg: keybox '/tmp/scratch/pubring.kbx' created
gpg: /tmp/scratch/trustdb.gpg: trustdb created
gpg: directory '/tmp/scratch/openpgp-revocs.d' created
gpg: revocation certificate stored as '/tmp/scratch/openpgp-revocs.d/7C632EB5FE3EB1E5309331DFF9D70BFA19852C2D.rev'
$ GNUPGHOME=/tmp/scratch gpg -k
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
/tmp/scratch/pubring.kbx
------------------------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      7C632EB5FE3EB1E5309331DFF9D70BFA19852C2D
uid           [ultimate] test <test@example.com>
sub   cv25519 2026-12-04 [E]
      A3245C176E029542D45F357679C1626C5B01834D
```

終わったら、`gpgconf` でデーモンを止めてから、ディレクトリを削除する。

```console
$ GNUPGHOME=/tmp/scratch gpgconf --kill all
```

最後の一覧の 1 行目に、鍵を保存している場所が出る。ここまでの例で `[keyboxd]` と出ていたのは、公開鍵を `keyboxd` が預かっているという意味である。使い捨てのディレクトリでは `/tmp/scratch/pubring.kbx` と出た。**公開鍵の保存先はホームディレクトリの作られ方で変わる。** ホームディレクトリがまだ存在しない状態で `gpg` を最初に実行すると、`gpg` は `common.conf` に `use-keyboxd` を書いて、`keyboxd` を使いはじめる。`mkdir -m 700` で先に作ったディレクトリでは、従来の `pubring.kbx` が使われる。古いバージョンから使い続けている `~/.gnupg` も、`pubring.kbx` のままである。
