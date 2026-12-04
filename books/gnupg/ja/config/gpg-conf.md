# `gpg.conf`: オプションを既定にする

毎回 `--keyid-format long` を付けたり、`--local-user` で署名に使う鍵を指定したりするのは面倒である。コマンドラインで指定するオプションは、`~/.gnupg/gpg.conf` に書いておけば、毎回の指定を省ける。

書き方はオプションの名前から `--` を除いて、一行に一つ書く。引数を取るオプションは名前のあとに空白で区切って値を書く。`#` で始まる行はコメントである。

```console
$ cat ~/.gnupg/gpg.conf
# 鍵の ID は 16 桁で表示する
keyid-format long
# 暗号化のたびに、自分も宛先に加える
encrypt-to alice@example.com
# 署名に使う鍵を決めておく
default-key alice@example.com
$ gpg -k
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
pub   ed25519/25FF3E7E3D0954E6 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid                 [  full  ] bob <bob@example.com>
sub   cv25519/4358F372415FEC25 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519/24588DEDE66E3739 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid                 [ultimate] alice <alice@example.com>
sub   cv25519/902AFD0826DB49E3 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

`keyid-format long` が反映されて、一覧のキー ID が 16 桁になった。

## よく使う設定

| 設定 | 効果 |
|---|---|
| `keyid-format long` | キー ID を 16 桁で表示する |
| `default-key <鍵>` | `-u` を省いたときの署名の鍵を決める |
| `encrypt-to <鍵>` | 暗号化のたびに、指定した鍵を宛先に加える |
| `armor` | 出力を常にテキスト（`--armor`）にする |
| `with-fingerprint` | 一覧にフィンガープリントを必ず出す |

設定ファイルの値はコマンドラインで上書きできる。`encrypt-to` のように、設定を打ち消したいときは、`--no-encrypt-to` を使う。

```console
$ echo hello | gpg --batch --encrypt --recipient bob@example.com --no-encrypt-to | gpg --list-packets 2>/dev/null | grep -c 'pubkey enc'
1
```
