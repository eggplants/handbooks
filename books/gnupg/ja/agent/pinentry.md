# `pinentry-program`: パスフレーズの入力画面を選ぶ

パスフレーズを尋ねる画面は、`gpg-agent` が `pinentry` という別のプログラムを起動して出す。ターミナルの文字画面もあれば、デスクトップのウィンドウもある。何が使われるかは、`gpg-agent.conf` の `pinentry-program` で決まる。

```text
# ~/.gnupg/gpg-agent.conf
pinentry-program /usr/bin/pinentry-curses
```

`pinentry-program` に何も書かないと、`gpg-agent` は、GnuPG をビルドしたときの設定で決まる場所の `pinentry` を使う。`gpgconf --list-components` の `pinentry` の行で、その場所が分かる。

```console
$ gpgconf --list-components | grep pinentry
pinentry:Passphrase Entry:/usr/local/bin/pinentry
$ ls /usr/bin/pinentry* /usr/local/bin/pinentry 2>&1
ls: cannot access '/usr/local/bin/pinentry': No such file or directory
/usr/bin/pinentry
/usr/bin/pinentry-curses
```

本書の実行例を作った環境では、`--prefix=/usr/local` でビルドしたので、`gpg-agent` は `/usr/local/bin/pinentry` を探す。パッケージで入れた pinentry は `/usr/bin` にあり、そのままでは見つからない。見つからないまま、パスフレーズが要る操作をすると、`No pinentry` というエラーになる。

```console
$ echo hello > hello.txt
$ gpg --pinentry-mode ask --sign hello.txt
gpg: signing failed: No pinentry
gpg: signing failed: No pinentry
```

この場合は、`pinentry-program` で、入っている pinentry の絶対パスを指定する。ディストリビューションのパッケージで入れた GnuPG は、パッケージが入れる pinentry の場所を指しているので、通常は指定が要らない。pinentry のパッケージ名は環境ごとに違い、デスクトップなら `pinentry-gtk2` や `pinentry-qt`、ターミナルだけなら `pinentry-curses`、macOS の Homebrew なら `pinentry-mac` などがある。

## ターミナルの pinentry を使うときは `GPG_TTY` を設定する

`pinentry-curses` のようにターミナルに出す pinentry は、どの端末に出すかを `GPG_TTY` から知る。シェルの初期化ファイルに、次の二行を書く。

```sh
# ~/.bashrc や ~/.zshrc に書く
GPG_TTY=$(tty)
export GPG_TTY
```

`GPG_TTY` が実際の端末と合っていないと、`pinentry` はパスフレーズを尋ねる画面を、正しい端末に出せない。

## `--pinentry-mode loopback`: 画面を使わずに渡す

スクリプトや CI から `gpg` を使うときは、人が画面で入力できない。`--pinentry-mode loopback` を付けると、`gpg-agent` が pinentry を起動せずに、`gpg` に直接パスフレーズを尋ねさせる。パスフレーズは `--passphrase`、`--passphrase-file`、`--passphrase-fd` のどれかで渡す。

```console
$ echo 'secret' > pass.txt
$ chmod 600 pass.txt
$ gpg --batch --pinentry-mode loopback --passphrase-file pass.txt --sign hello.txt
$ ls hello.txt.gpg
hello.txt.gpg
```

**パスフレーズを書いたファイルは、鍵を守るパスフレーズそのものである。** 権限を `600` にして、バージョン管理や共有のディレクトリには置かない。
