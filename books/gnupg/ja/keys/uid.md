# `--quick-add-uid` / `--quick-revoke-uid`: ユーザー ID を足す・外す

仕事用のメールアドレスを増やしたくなったり、使わなくなったメールアドレスを外したくなったりしても、鍵を作り直す必要はない。ユーザー ID を足し引きすればよい。

```console
$ FPR=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ gpg --batch --quick-add-uid $FPR 'Alice Example <alice@work.example.com>'
$ gpg -k alice
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ unknown] Alice Example <alice@work.example.com>
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

足した直後の一覧では、新しいユーザー ID の有効性が `[ unknown]` と出る。信頼データベースが再計算されていないためで、次に `gpg` が計算を済ませると、自分の鍵のユーザー ID は `ultimate` になる。ユーザー ID は、ほかの人が署名して、本人のものだと保証する対象でもある。

外すときは、`--quick-revoke-uid` を使う。ここで **ユーザー ID は全体を一字一句そのまま渡す必要がある。** メールアドレスの部分だけでは一致しない。

```console
$ gpg --batch --quick-revoke-uid $FPR 'alice@work.example.com'
gpg: revoking the user ID failed: No user ID
$ gpg --batch --quick-revoke-uid $FPR 'Alice Example <alice@work.example.com>'
$ gpg -k alice
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ gpg -k --list-options show-unusable-uids alice
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
uid           [ revoked] Alice Example <alice@work.example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

最初のコマンドは `No user ID` で失敗した。次のコマンドは完全なユーザー ID を渡したので、取り消せた。取り消したユーザー ID は、通常の一覧には出なくなるが、鍵から消えるわけではない。`--list-options show-unusable-uids` を付けると、`[ revoked]` として表示される。公開鍵を配り直せば、相手の `gpg` もそのユーザー ID を使わなくなる。
