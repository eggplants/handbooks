# `--encrypt` / `--decrypt`: 暗号化して渡す

アリスはボブに見積書を渡したい。メールに添付するので、途中で誰が読んでもよいように暗号化する。

アリスの手元には、ボブの公開鍵がすでにあり、その鍵がボブのものであることをアリスは確かめて署名してある。鍵を受け取って確かめる手順は、[「鍵の交換と信頼」](../exchange/README.md)で説明する。

```console
$ gpg --list-keys
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

`--encrypt`（`-e`）に、`--recipient`（`-r`）で宛先を渡す。宛先はメールアドレスで指せる。

```console
$ printf '見積金額は 120 万円です\n' > estimate.txt
$ gpg --encrypt --recipient bob@example.com estimate.txt
$ ls -l estimate.txt*
-rw-rw-rw- 1 alice alice  33 Dec  4 12:46 estimate.txt
-rw-rw-rw- 1 alice alice 215 Dec  4 12:46 estimate.txt.gpg
```

`estimate.txt.gpg` が暗号化されたファイルで、もとの `estimate.txt` は残る。このファイルを、ボブに送る。

ボブの側で復号する。ボブのマシンのつもりで、ホームディレクトリを切り替える。

```console
$ export GNUPGHOME=$HOME/bobhome
$ gpg --decrypt estimate.txt.gpg
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
見積金額は 120 万円です
```

`--decrypt`（`-d`）は、復号した内容を標準出力に書く。`gpg:` で始まる行は標準エラー出力で、どの鍵で暗号化されていたかを示す。ボブの秘密鍵を使うので、パスフレーズを設定していれば、ここで入力を求められる。ファイルに保存するには、`--output`（`-o`）を使う。

```console
$ gpg --output estimate-bob.txt --decrypt estimate.txt.gpg
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
$ cat estimate-bob.txt
見積金額は 120 万円です
```

ボブ以外の人は復号できない。アリス自身も、ボブ宛てに暗号化したファイルは復号できない。

```console
$ export GNUPGHOME=$HOME/.gnupg
$ gpg --decrypt estimate.txt.gpg
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
gpg: public key decryption failed: No secret key
gpg: decryption failed: No secret key
```

ボブ宛てに暗号化したファイルは、アリスの秘密鍵では開けない。送った内容を自分でも読み返したいときは、`--recipient` に自分も加える。その方法は[「`--encrypt` / `--recipient`: 宛先を指定して暗号化する」](../encrypt/recipients.md)で説明する。

テキストしか通らない経路（メール本文など）に貼るときは、`--armor`（`-a`）を付けると、ASCII の文字だけの形式で出力される。

```console
$ gpg --armor --encrypt --recipient bob@example.com --output estimate.asc estimate.txt
$ head -3 estimate.asc
-----BEGIN PGP MESSAGE-----

hF4DQ1jzckFf7CUSAQdAKBd/72orbwVLXYJ7qIRQLYgualCy2kGuRIR80WTNYn4w
```
