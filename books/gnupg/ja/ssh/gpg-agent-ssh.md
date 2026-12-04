# `enable-ssh-support`: `gpg-agent` を SSH エージェントにする

サーバーに SSH でログインするたびに、`~/.ssh/id_ed25519` のパスフレーズを入れている。この鍵を、`gpg` の鍵と同じ `gpg-agent` の管理にまとめたい。

SSH の認証には認証用の副鍵（`[A]`）を使う。まず、アリスの鍵に認証用の副鍵を足す。

```console
$ FPR=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-add-key $FPR ed25519 auth 1y
$ gpg -k alice
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
sub   ed25519 2026-12-04 [A] [expires: 2027-12-04]
      3F02D007681147B343BF812C98F2A4F0AC10D1E3
```

次に、`gpg-agent.conf` に `enable-ssh-support` を書いて、`gpg-agent` を起動し直す。起動時にだけ読まれる設定なので、`--reload` ではなく、一度終了させる。

```console
$ echo enable-ssh-support >> ~/.gnupg/gpg-agent.conf
$ gpgconf --kill gpg-agent
$ gpgconf --launch gpg-agent
```

`ssh` が使う socket を、`gpg-agent` の SSH 用 socket に向ける。

```console
$ export SSH_AUTH_SOCK=$(gpgconf --list-dirs agent-ssh-socket)
$ echo $SSH_AUTH_SOCK
/home/alice/.gnupg/S.gpg-agent.ssh
$ ssh-add -L; echo "終了コード: $?"
The agent has no identities.
終了コード: 1
```

まだ鍵が一つも見えない。**`gpg-agent` は、鍵に `Use-for-ssh` という属性が付いたものだけを、SSH の鍵として扱う。** 属性は、鍵のキーグリップを指定して、`gpg-connect-agent` の `keyattr` 命令で付ける。認証用の副鍵のキーグリップは、`--with-keygrip` で調べる。

```console
$ gpg -k --with-keygrip alice | tail -3
      3F02D007681147B343BF812C98F2A4F0AC10D1E3
      Keygrip = AF6BFF17A08A2289C80FCC9C7C9BBF03D9AA5614
$ KEYGRIP=$(gpg -k --with-keygrip --with-colons alice | awk -F: '/^(sub|ssb)/ { a = ($12 ~ /a/) } a && /^grp/ { print $10; exit }')
$ gpg-connect-agent "keyattr $KEYGRIP Use-for-ssh: true" /bye
OK
$ ssh-add -L
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAICNznOwhbQATqLd6UsS7mvq8KP9vgczPVLYcftwDmxgy (none)
```

`keyattr` の属性名は、コロンまで含めて `Use-for-ssh:` と書く。`ssh-add -L` に、SSH の公開鍵が出た。この行を、ログイン先の `~/.ssh/authorized_keys` に追加すれば、`ssh` は、パスフレーズを `gpg-agent` に尋ねたうえで、この鍵で認証する。

```console
$ ssh-add -l
256 SHA256:vP4r0+80fiFGvjUZhTme+fbSFNsWc8dCn4cfjzpgKtI (none) (ED25519)
```

`ssh-add -l` は、鍵のフィンガープリントを出す。`(none)` は、鍵に付いたコメントがないことを示す。

古い方法では、鍵のキーグリップを `~/.gnupg/sshcontrol` というファイルに一行ずつ書いた。この方法も動くが、`sshcontrol` は非推奨になり、`Use-for-ssh` 属性への置き換えが勧められている。

## シェルの設定に書く

新しく開いたシェルでも `SSH_AUTH_SOCK` を `gpg-agent` に向けるために、初期化ファイルに書く。

```sh
# ~/.bashrc や ~/.zshrc に書く
export SSH_AUTH_SOCK=$(gpgconf --list-dirs agent-ssh-socket)
gpg-connect-agent updatestartuptty /bye > /dev/null
```

`updatestartuptty` は、パスフレーズを尋ねる端末を、今のターミナルに更新する命令である。複数のターミナルを切り替えて使うときに、パスフレーズの入力が別の端末に出るのを防ぐ。
