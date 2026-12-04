# 信頼のしくみ

一覧に出てくる `ultimate`、`full`、`unknown` といった値は、二つの別々の判断が合わさってできている。署名するたびに、すべての鍵に手で決める必要はない。判断を人に任せられる範囲を広げていくのが、GnuPG の信頼モデル（trust model）である。

![アリスが署名したボブを信頼すると、ボブが署名したキャロルの鍵も有効になる信頼の連鎖の図](../images/trust.svg)

二つの判断とは、有効性（validity）と、所有者の信頼（owner trust）である。有効性は、その鍵が、ユーザー ID に書かれた本人のものだと、どの程度確からしいかを表す。所有者の信頼は、その鍵の持ち主が、他人の鍵を確かめて署名するときに、どの程度あてにできるかを表す。前者は鍵ごとの事実、後者は持ち主についての自分の評価である。

有効性は次のように決まる。自分の鍵は `ultimate` で、自分が署名した鍵は `full` になる。それだけでなく、自分が所有者を信頼している人が署名した鍵も、有効になる。

アリスがボブを知っていて、署名した状況から始める。ボブはキャロルの鍵に署名している。アリスはキャロルの鍵を取り込む。

```console
$ gpg --quick-sign-key 0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03

pub  ed25519/25FF3E7E3D0954E6
     created: 2026-12-04  expires: 2029-12-03  usage: SC  
     trust: unknown       validity: unknown
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6

     bob <bob@example.com>

This key is due to expire on 2029-12-03.
$ gpg --import carol.pub.asc
gpg: key E62481BB892F70D8: public key "carol <carol@example.com>" imported
gpg: Total number processed: 1
gpg:               imported: 1
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   1  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
$ gpg -k bob carol
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      D7B1F43F29F5902E4856E160E62481BB892F70D8
uid           [  undef ] carol <carol@example.com>
sub   cv25519 2026-12-04 [E]
      006B354D92520C5A09F2FA9AA5533363B82BFA90
```

ボブの鍵は、アリスが署名したので `full` である。キャロルの鍵は、ボブが署名していても、`undef`（有効性が決まらない）のままになる。アリスがボブの確認をまだ信頼していないからである。

アリスは、ボブが他人の鍵を確かめることに信頼を置く、と決める。`--edit-key` の `trust` コマンドを使う。

```console
$ printf 'trust\n4\nquit\n' | gpg --batch --no-tty --command-fd 0 --edit-key bob@example.com
$ gpg -k bob carol
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 1f, 0u
gpg: depth: 2  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      D7B1F43F29F5902E4856E160E62481BB892F70D8
uid           [  full  ] carol <carol@example.com>
sub   cv25519 2026-12-04 [E]
      006B354D92520C5A09F2FA9AA5533363B82BFA90
```

`trust` に続く選択肢のうち、`4` は「十分に信頼する」（full）である。選ぶと、信頼データベースが再計算され、ボブの署名したキャロルの鍵が `full` になった。署名の連鎖をたどって、有効だと判断された。

所有者の信頼の選択肢は次のとおりである。

| 選択肢 | 意味 |
|---|---|
| 1 | 分からない |
| 2 | 信頼しない |
| 3 | 限定的に信頼する（marginal） |
| 4 | 十分に信頼する（full） |
| 5 | 究極的に信頼する（ultimate）。自分の鍵に使う |

`gpg` の既定の信頼モデル（`pgp`）では、十分に信頼する人が 1 人署名した鍵か、限定的に信頼する人が 3 人署名した鍵が、有効になる。この数は一覧の前に出る `marginals needed: 3  completes needed: 1` の行に出ている。

## 所有者の信頼を保存する

所有者の信頼は鍵ではなく、信頼データベース（`trustdb.gpg`）に保存される。別のマシンへ移すときは、`--export-ownertrust` で書き出して、移した先で `--import-ownertrust` で取り込む。

```console
$ gpg --export-ownertrust
# List of assigned trustvalues, created Fri Dec  4 12:47:02 2026 UTC
# (Use "gpg --import-ownertrust" to restore them)
2FD338D8F81B116C9016F77A24588DEDE66E3739:6:
0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6:5:
```

この出力で、行の末尾の数字が信頼の値で、`6` が究極、`5` が十分な信頼（上の選択肢の `4`）を表す。信頼を手で書き換えたあとや、鍵を大量に取り込んだあとは、`--check-trustdb` で、信頼データベースを再計算できる。

```console
$ gpg --check-trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 1f, 0u
gpg: depth: 2  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
```

## `--trust-model always`: 検証を省く

`--trust-model always` を付けると、すべての鍵が有効だと見なされて、警告なしに暗号化できる。署名の連鎖を調べないので、鍵の確認を自分で済ませている場面でしか、使うべきではない。
