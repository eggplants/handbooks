# `--quick-add-key`: 副鍵を足す

暗号化用の副鍵だけがある鍵に、署名用や認証用の副鍵を足したくなることがある。SSH の認証に使う鍵はその一例である。副鍵はフィンガープリントで鍵を指して足す。

```console
$ FPR=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ echo $FPR
2FD338D8F81B116C9016F77A24588DEDE66E3739
```

引数を付けずに実行すると、暗号化用の副鍵が足される。アルゴリズム、用途、有効期限を続けて渡すと、用途に合った副鍵を作れる。署名用と認証用の副鍵を足してみる。

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-add-key $FPR ed25519 sign 1y
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-add-key $FPR ed25519 auth 1y
$ gpg -k --keyid-format long alice
pub   ed25519/24588DEDE66E3739 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid                 [ultimate] alice <alice@example.com>
sub   cv25519/902AFD0826DB49E3 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
sub   ed25519/1F1A24023DA282BE 2026-12-04 [S] [expires: 2027-12-04]
      99F154D621C2DF65D3B76A8B1F1A24023DA282BE
sub   ed25519/CE3F3AF8AE9F08B3 2026-12-04 [A] [expires: 2027-12-04]
      71542F46E621EC5ACA845235CE3F3AF8AE9F08B3
```

署名用の副鍵（`[S]`）と認証用の副鍵（`[A]`）が増えた。一覧に有効期限が出ているのは、期限を `1y` で渡したためである。主鍵のパスフレーズが要るので、パスフレーズを設定した鍵では、pinentry が開く。

**副鍵を足しても、相手の手元の公開鍵には反映されない。** 副鍵は主鍵の署名を伴う公開鍵の一部なので、足したあとの公開鍵を相手に渡し直す必要がある。渡し方は[「`--export` / `--import`: 公開鍵を渡す」](../exchange/export-import.md)で説明する。相手の鍵束に古い公開鍵のままだと、新しい副鍵で作った署名は検証できず、新しい副鍵宛ての暗号化もできない。

## 副鍵の有効期限

副鍵には主鍵とは別の有効期限を付けられる。期限を付けた副鍵は、切れる前に期限を延ばすか、新しい副鍵に入れ替える。延ばし方は次の[「`--quick-set-expire`: 有効期限を延ばす」](expire.md)で説明する。
