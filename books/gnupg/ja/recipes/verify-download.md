# 配布物の署名を検証する

ダウンロードしたソースの tarball が、配布元のものかを確かめたい。多くのプロジェクトは tarball に署名した `.sig` や `.asc` を一緒に置いていて、`gpg` で検証できる。ここでは、アリスが配布元、ボブがダウンロードした側として、流れを試す。

アリスは配布物を作り、署名を付けて公開する。

```console
$ mkdir -p release && cd release
$ echo 'acme source' > acme-1.0.tar.gz
$ sha256sum acme-1.0.tar.gz > SHA256SUMS
$ gpg --armor --detach-sign acme-1.0.tar.gz
$ gpg --clearsign SHA256SUMS
$ ls
SHA256SUMS
SHA256SUMS.asc
acme-1.0.tar.gz
acme-1.0.tar.gz.asc
```

ボブの側で、公開鍵を取り込み、署名を検証する。公開鍵のフィンガープリントを、配布元の Web ページなど、配布物とは別の場所で確かめる。ここでは、ボブがアリスの公開鍵に署名してある状態から始める。

```console
$ export GNUPGHOME=$HOME/bobhome
$ gpg --verify acme-1.0.tar.gz.asc acme-1.0.tar.gz
gpg: Signature made Fri Dec  4 12:47:08 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
```

`Good signature` と `[full]` が出た。署名ファイルを、ファイル名の拡張子から対象を推測させて検証することもできる。

```console
$ gpg --verify acme-1.0.tar.gz.asc
gpg: assuming signed data in 'acme-1.0.tar.gz'
gpg: Signature made Fri Dec  4 12:47:08 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
```

## チェックサムの署名を検証する

配布物が大きいときや、複数のファイルがあるときは、ファイルごとに署名を付けるのではなく、チェックサムの一覧（`SHA256SUMS`）に署名する方法も使われる。まず一覧の署名を検証し、そのあと、ファイルがチェックサムと一致することを確かめる。

```console
$ gpg --verify SHA256SUMS.asc
gpg: Signature made Fri Dec  4 12:47:08 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
gpg: WARNING: not a detached signature; file 'SHA256SUMS' was NOT verified!
$ gpg --decrypt SHA256SUMS.asc 2>/dev/null | sha256sum --check
acme-1.0.tar.gz: OK
```

最初のコマンドの末尾の警告は、隣に `SHA256SUMS` があるために出る（[「`--sign` / `--clearsign` / `--detach-sign`: 署名の形を選ぶ」](../sign/sign.md)で説明した）。署名の検証は成功している。2 つ目のコマンドは署名を取り除いた本文を `sha256sum --check` に渡して、ファイルがチェックサムと一致することを確かめる。

**署名の検証と、チェックサムの照合は、両方行って、はじめて配布物の確認になる。** チェックサムだけでは、一覧とファイルが同じ場所で同時に書き換えられたことに気づけない。署名だけでは、ファイルが署名したものと一致するかは、一覧がなければ分からない。

## 公開鍵を持っていないとき

配布元の公開鍵を取り込んでいないと、`Can't check signature: No public key` と出る。鍵サーバーや WKD から取得できる場合もあるが、取り込んだだけでは、その鍵が配布元のものである保証にはならない。フィンガープリントを、別の経路で照合してから使う。照合の方法は[「フィンガープリントで鍵を確かめる」](../exchange/fingerprint.md)で説明した。
