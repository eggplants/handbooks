# `--list-keys` / `--list-secret-keys`: 鍵を一覧する

鍵が増えてくると、どの鍵が自分のもので、どれが人から受け取ったものか、有効期限がいつなのかを確かめる機会が増える。

`--list-keys`（`-k`）は、鍵束にある公開鍵を一覧する。`--list-secret-keys`（`-K`）は、秘密鍵のある鍵だけを出す。引数にユーザー ID の一部を渡すと、一致する鍵だけに絞れる。

```console
$ gpg -k
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ gpg -K
[keyboxd]
---------
sec   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
ssb   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ gpg -k bob
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
```

行の読み方は鍵の部品に対応している。`pub` は主鍵（`-K` では `sec`）、`uid` はユーザー ID、`sub` は副鍵（`-K` では `ssb`）である。角括弧の中には、鍵の用途（`S` は署名、`C` は他の鍵への証明、`E` は暗号化、`A` は認証）と有効期限が出る。`uid` の角括弧は、その鍵がどの程度信用できるかを示し、`ultimate`（自分の鍵）、`full`（確かだと見なす）、`unknown`（まだ判断できない）といった値をとる。この値の意味は[「信頼のしくみ」](../exchange/trust.md)で説明する。

## フィンガープリントとキー ID

鍵を指す名前にはメールアドレスのほかに、フィンガープリントと、その末尾を使ったキー ID がある。フィンガープリントは鍵の内容から計算した 40 桁の 16 進数で、鍵を一意に指す。`--fingerprint` を付けると、4 桁ずつ区切って読みやすく表示される。

```console
$ gpg --fingerprint alice
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD3 38D8 F81B 116C 9016  F77A 2458 8DED E66E 3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D5 95BE 1F52 8ACA 2807  F3F1 902A FD08 26DB 49E3
```

`--keyid-format long` を付けると、キー ID を 16 桁で表示する。短い 8 桁のキー ID は、衝突する鍵を作れることが知られているので、使わない。

```console
$ gpg -k --keyid-format long alice
pub   ed25519/24588DEDE66E3739 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid                 [ultimate] alice <alice@example.com>
sub   cv25519/902AFD0826DB49E3 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

## `--with-colons`: スクリプトから読む

人が読む出力の書式は、バージョンで変わる可能性がある。スクリプトから鍵の情報を取り出すときは、`--with-colons` を付けて、コロンで区切った形式で読む。

```console
$ gpg -k --with-colons alice
tru::1:1796388423:1890994885:3:1:5
pub:u:255:22:24588DEDE66E3739:1796386885:1890994885::u:::scESC:::::ed25519:::0:
fpr:::::::::2FD338D8F81B116C9016F77A24588DEDE66E3739:
uid:u::::1796386885::60AEE28606FB474ABFECFC7305AB322CE01C5DF9::alice <alice@example.com>::::::::::0:
sub:u:255:18:902AFD0826DB49E3:1796386885::::::e:::::cv25519::
fpr:::::::::31D595BE1F528ACA2807F3F1902AFD0826DB49E3:
```

先頭のフィールドがレコードの種類（`pub`、`fpr`、`uid`、`sub` など）で、`fpr` の行の 10 番目のフィールドがフィンガープリントである。フィンガープリントだけがほしいときは、次のように取り出せる。

```console
$ gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }'
2FD338D8F81B116C9016F77A24588DEDE66E3739
```

## 署名を見る

`--list-sigs` は、鍵に付いた署名も一緒に出す。署名の行は `sig` で始まり、誰がいつ付けたかが分かる。

```console
$ gpg --list-sigs bob
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sig 3    N   25FF3E7E3D0954E6 2026-12-04  [self-signature]
sig          24588DEDE66E3739 2026-12-04  alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
sig      N   25FF3E7E3D0954E6 2026-12-04  [self-signature]
```

自己署名（`[self-signature]`）は、鍵の持ち主が自分のユーザー ID と副鍵に付けた署名で、ほかの人からの署名と並んで出る。ほかの人が付けた署名の意味は、[「`--quick-sign-key`: 相手の鍵に署名する」](../exchange/sign-key.md)で説明する。
