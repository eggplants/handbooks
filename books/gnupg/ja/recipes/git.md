# Git のコミットに署名する

チームのリポジトリでは、コミットの作者名は、誰でも `git config user.name` で書き換えられる。コミットが本当に本人のものか確かめたいときは、GnuPG の鍵で署名する。

```console
$ git config --global user.name alice
$ git config --global user.email alice@example.com
$ git config --global user.signingkey 2FD338D8F81B116C9016F77A24588DEDE66E3739
```

`user.signingkey` に、署名に使う鍵（フィンガープリントかメールアドレス）を設定する。Git は署名に `gpg` コマンドを呼ぶ。別の名前の `gpg` を使うときは、`gpg.program` で指定する。

```console
$ git init -q repo
$ cd repo
$ echo "# repo" > README.md
$ git add README.md
$ git commit -q -S -m "署名つきのコミット"
$ git log --show-signature -1
commit 62e094a9c52abcd61bfbe2b7c28a348998fafbcd
gpg: Signature made Fri Dec  4 12:47:06 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
gpg: Good signature from "alice <alice@example.com>" [ultimate]
Author: alice <alice@example.com>
Date:   Fri Dec 4 12:47:06 2026 +0000

    署名つきのコミット
```

`-S` が、このコミットに署名する指定である。`git log --show-signature` は、署名を検証した結果を、コミットの前に出す。`Good signature` が出れば、署名した鍵がアリスの鍵で、コミットの内容が署名後に変わっていないことが分かる。

```console
$ git verify-commit HEAD; echo "終了コード: $?"
gpg: Signature made Fri Dec  4 12:47:06 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [ultimate]
終了コード: 0
```

## 毎回 `-S` を付けない

`commit.gpgsign` を `true` にすると、すべてのコミットに署名される。

```console
$ git config --global commit.gpgsign true
$ echo more >> README.md
$ git commit -q -a -m "二つ目のコミット"
$ git log --format='%h %G? %s'
f18d465 G 二つ目のコミット
62e094a G 署名つきのコミット
```

`%G?` は署名の状態を表し、`G` は正しい署名である。

## タグにも署名する

リリースのタグには `git tag -s` で署名する。

```console
$ git tag -s v1.0 -m "v1.0"
$ git tag -v v1.0 2>&1 | grep -E 'Good signature|BAD signature'
gpg: Good signature from "alice <alice@example.com>" [ultimate]
```

**署名の検証には、署名した人の公開鍵が検証する側の鍵束にある必要がある。** 公開鍵を持たない人が `git log --show-signature` を実行すると、`Can't check signature: No public key` と出る。公開鍵の配り方は[「鍵の交換と信頼」](../exchange/README.md)で説明した。
