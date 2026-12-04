# 鍵サーバーと Web Key Directory

相手が遠くにいて、フィンガープリントを照合した公開鍵のファイルを、メールで受け取るのが面倒なこともある。公開鍵を置いておく場所が二種類あり、`gpg` はどちらからも鍵を取得できる。この環境では、ネットワークに出る操作は試していないので、コマンドの形と、それぞれの意味だけを示す。

## 鍵サーバー

鍵サーバーは公開鍵を預かって、誰でも検索と取得ができる公開の置き場である。**`gpg` には既定の鍵サーバーがない。** 使うには、使うサーバーを設定する。`dirmngr` の設定ファイル `~/.gnupg/dirmngr.conf` に、サーバーの URL を書く。

```text
# ~/.gnupg/dirmngr.conf
keyserver hkps://keys.openpgp.org
```

設定を変えたら、`gpgconf --reload dirmngr` で `dirmngr` に読み直させる。設定を書かずに、コマンドごとに `--keyserver` で指定することもできる。

```console
$ gpg --keyserver hkps://keys.openpgp.org --send-keys 2FD338D8F81B116C9016F77A24588DEDE66E3739
$ gpg --keyserver hkps://keys.openpgp.org --recv-keys 0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
$ gpg --keyserver hkps://keys.openpgp.org --search-keys bob@example.com
$ gpg --keyserver hkps://keys.openpgp.org --refresh-keys
```

`--send-keys` は自分の公開鍵をサーバーに送り、`--recv-keys` は、指定したフィンガープリントの鍵を取得する。`--search-keys` は、メールアドレスなどで検索する。`--refresh-keys` は、鍵束にある鍵の更新（延長された有効期限、失効証明書）を取り込み直す。

**取得した鍵は取り込んだだけで、確かめたことにはならない。** 鍵サーバーには誰でも鍵を登録できるので、同じメールアドレスを名乗る別の鍵があり得る。取得したあとは、フィンガープリントを別の経路で照合してから使う。

## Web Key Directory

Web Key Directory（WKD）は、メールアドレスのドメインが運営する Web サーバーに、そのドメインの人の公開鍵を置く方式である。`bob@example.com` の鍵は、`example.com` が管理する URL にある。メールアドレスだけで、鍵の置き場が決まるので、検索の必要がない。

`--locate-keys` は、メールアドレスから鍵を探して取り込む。探す順番は `--auto-key-locate` で決まり、既定は `local,wkd` である。鍵束にまず探し、なければ WKD に問い合わせる。**宛先に指定したメールアドレスの鍵が鍵束にないと、`gpg` は設定を書かなくても、WKD に自動で問い合わせる。** ネットワークに出られない環境では、問い合わせが失敗して、暗号化もエラーで終わる。

```console
$ gpg --auto-key-locate clear,wkd --locate-keys bob@example.com
```

`clear,wkd` は、既定の探し方を空にしたうえで、WKD だけを使うという指定である。WKD への問い合わせを止めたいときは、`gpg.conf` に `no-auto-key-locate` を書く。

ドメインの管理者が WKD を用意するときは、`gpg-wks-client` と `gpg-wks-server` が使える。WKD は、ドメインの管理者がその利用者の鍵を認めたという信頼が前提で、鍵のフィンガープリントを自分で照合したことにはならない。
