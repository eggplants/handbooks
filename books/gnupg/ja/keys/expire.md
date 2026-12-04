# `--quick-set-expire`: 有効期限を延ばす

鍵の有効期限は切れる前に延ばしておく。期限が切れた鍵は、暗号化の宛先として使えなくなるので、受け取る側の鍵が切れていれば、送る側が困る。

`gpg` には、時刻を偽って実行する `--faked-system-time` がある。これを使うと、期限が切れた日の動作を、今日のうちに試せる。アリスの鍵は 3 年後の 2029-12-03 に切れる。その後の日付で暗号化を試す。

```console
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
$ echo hello | gpg --faked-system-time 20300101T000000 --encrypt --recipient alice > /dev/null
gpg: WARNING: running with faked system time: 2030-01-01 00:00:00
gpg: alice: skipped: Unusable public key
gpg: [stdin]: encryption failed: Unusable public key
```

`Unusable public key` と出て、暗号化は失敗した。期限が切れる前に、期限を延ばしておく。フィンガープリントと、新しい期限を渡す。

```console
$ FPR=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-set-expire $FPR 5y
$ gpg -k alice
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2031-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2031-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ echo hello | gpg --faked-system-time 20300101T000000 --encrypt --recipient alice > /dev/null
gpg: WARNING: running with faked system time: 2030-01-01 00:00:00
```

今度は 2030 年の日付でも暗号化できる。`gpg: WARNING: running with faked system time` の行は `--faked-system-time` を使ったことを示す警告である。

## 副鍵の有効期限

最初の一覧を見ると、`pub` の行には `expires` が出ているのに、`sub` の行には出ていない。**`--quick-gen-key` が作る副鍵には、副鍵自身の有効期限が付かない。** 副鍵は、主鍵が使える間だけ使えるので、主鍵の期限だけを延ばせば足りる。

副鍵に独自の期限を付けたいときは、`--quick-set-expire` の第 3 引数に、対象の副鍵のフィンガープリントを渡す。`*` を渡すと、すべての副鍵が対象になる。

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-set-expire $FPR 1y '*'
$ gpg -k alice
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2031-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2031-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E] [expires: 2027-12-04]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

期限を `never` にすれば、期限のない鍵になる。

**期限を延ばしたあとは、公開鍵を配り直す。** 一度配った公開鍵の期限は、相手が新しい公開鍵を取り込むまで、古いままである。配り直し方は[「`--export` / `--import`: 公開鍵を渡す」](../exchange/export-import.md)で説明する。
