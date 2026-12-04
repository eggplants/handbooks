# `--verify` と `gpgv`: 署名を検証する

署名を検証した結果は、人が読むメッセージと、スクリプトが読む終了コードや状態の出力の、二つの形で得られる。

```console
$ printf 'v1.0 を公開する\n' > release.txt
$ gpg --detach-sign release.txt
$ GNUPGHOME=$HOME/bobhome gpg --verify release.txt.sig release.txt
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
```

`Good signature from "alice <alice@example.com>" [full]` が成功のメッセージである。`using EDDSA key` の行が署名に使われた鍵のフィンガープリントを示す。

## 公開鍵を持っていないとき

署名した人の公開鍵がないと、検証はできない。

```console
$ mkdir -m 700 /tmp/empty
$ gpg --homedir /tmp/empty --verify release.txt.sig release.txt; echo "終了コード: $?"
gpg: keybox '/tmp/empty/pubring.kbx' created
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Can't check signature: No public key
終了コード: 2
```

`Can't check signature: No public key` は、署名が正しいかどうかが分からないという意味で、署名が偽物であるという意味ではない。公開鍵を取り込んでから、もう一度検証する。

## 結果を終了コードで判定する

`--verify` は、署名が正しければ終了コード 0 を返す。改ざんなどで署名が正しくなければ 1、公開鍵がなく検証できないときなどは 2 を返す。スクリプトではメッセージの文言ではなく、終了コードで判定する。

```console
$ gpg --verify release.txt.sig release.txt 2>/dev/null; echo "正しい署名: $?"
正しい署名: 0
$ printf 'v1.0 を公開しない\n' > release.txt
$ gpg --verify release.txt.sig release.txt 2>/dev/null; echo "改ざん: $?"
改ざん: 1
$ printf 'v1.0 を公開する\n' > release.txt
$ gpg --homedir /tmp/empty --verify release.txt.sig release.txt 2>/dev/null; echo "公開鍵なし: $?"
公開鍵なし: 2
```

## `--status-fd`: 機械が読む形で結果を得る

`--status-fd 1` を付けると、結果が `[GNUPG:]` で始まる行として標準出力に出る。他のプログラムから `gpg` を使うときに、出力の文言に依存せずに結果を読める。

```console
$ gpg --status-fd 1 --verify release.txt.sig release.txt 2>/dev/null
[GNUPG:] NEWSIG
[GNUPG:] KEY_CONSIDERED 2FD338D8F81B116C9016F77A24588DEDE66E3739 0
[GNUPG:] SIG_ID YOhkLWRtAPISjgKtwM0AUTx0eQ8 2026-12-04 1796388429
[GNUPG:] GOODSIG 24588DEDE66E3739 alice <alice@example.com>
[GNUPG:] VALIDSIG 2FD338D8F81B116C9016F77A24588DEDE66E3739 2026-12-04 1796388429 0 4 0 22 10 00 2FD338D8F81B116C9016F77A24588DEDE66E3739
[GNUPG:] TRUST_ULTIMATE 0 pgp
```

`GOODSIG` が成功で、`BADSIG` が失敗である。`VALIDSIG` の行には、署名した鍵のフィンガープリントと署名時刻が入る。**署名が正しいことと、署名した鍵が信頼できることは別である。** `GOODSIG` を見たら、`TRUST_` で始まる行で、その鍵の有効性も確かめる。

## `gpgv`: 検証だけを行う

`gpgv` は、署名の検証だけを行う小さなコマンドで、信頼データベースを使わず、渡した鍵束の鍵だけを正しいと見なす。配布物の署名を、決まった公開鍵で検証したい場面に向く。

```console
$ gpg --export alice@example.com > alice.gpg
$ gpgv --keyring ./alice.gpg release.txt.sig release.txt; echo "終了コード: $?"
gpgv: Signature made Fri Dec  4 12:47:09 2026 UTC
gpgv:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpgv: Good signature from "alice <alice@example.com>"
終了コード: 0
```

`--keyring` に渡す公開鍵のファイルは、`--export` で作る。`gpgv` は、鍵が信頼できるかどうかを判断しない。渡した鍵が、確かめ済みのものである責任は、渡す側にある。
