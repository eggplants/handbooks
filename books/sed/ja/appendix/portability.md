# POSIX と BSD の `sed` との違い

GNU sed のスクリプトを、別の環境（macOS の BSD sed、BusyBox の sed、POSIX の仕様どおりの sed）に持っていくときは、GNU の拡張を使っていないかを確かめる。

## `--posix` で使えなくなる拡張を調べる

GNU sed の `--posix` は拡張を無効にする。手元の GNU sed 4.10 で、`--posix` を付けたときの結果は次のとおりだった。

| 拡張 | `--posix` での結果 |
|---|---|
| `first~step`（`1~2p`） | エラー |
| `addr,+N`、`addr,~N` | エラー |
| `0,/re/` | エラー |
| アドレスの `I`（`/re/Ip`） | エラー |
| `s///I`、`s///M` | エラー |
| `e`、`F`、`z`、`R`、`W`、`v`、`Q`、`T` | エラー |
| `q5` のような終了ステータス | エラー |
| `a text` の 1 行で書く形 | エラー（`a\` のあとに改行する形だけ） |
| 正規表現の `\+`、`\?`、<code>\&#124;</code> | 警告が出て、文字として扱われる |
| `\w`、`\s`、`\b` など | 警告が出る |
| 置き換えの `\U`、`\L`、`\t`、`\n` | 警告が出る |

表の「警告」は、4.10 の `--posix` が、`s` コマンドの中のバックスラッシュの記法に出すようになったものである。

```console
$ echo 'abc' | sed --posix 's/\w/x/'
sed: warning: using "\w" in the 's' command is not portable
abc
$ seq 3 | sed --posix -n '1~2p'
sed: -e expression #1, char 2: unknown command: '~'
```

`-E`（拡張正規表現）は POSIX に取り入れられた。BSD の sed も昔から受け付ける。`-r` は GNU の古い書き方で、移植を考えるなら `-E` に統一する。

## `-i` の接尾辞

GNU sed の `-i` は接尾辞が省略できる。BSD 系の sed は `-i` のあとに接尾辞の引数を必ず取るので、バックアップが要らないときは `-i ''` と書く。この書き方は GNU sed ではまったく別の意味になる。

```console
$ sed -i '' 's/apple/X/' fruits.txt; echo $?
sed: can't read s/apple/X/: No such file or directory
2
```

GNU sed は `''` を（空の）スクリプトと読み、`'s/apple/X/'` を入力のファイル名と見て、エラーになる。GNU と BSD の両方で動かすスクリプトは、`-i.bak` のように、接尾辞を `-i` に続けて書き、バックアップを残して、あとで消す。あるいは `sed ... > tmp && mv tmp file` のように、`-i` を使わない。BSD 版の挙動は、この環境では動かしていないので、移植するときは、対象の sed のマニュアルで確かめてほしい。

## ロケールと文字コード

POSIX の sed の挙動はロケールで決まる。UTF-8 のロケールでなければ、日本語の 1 文字は複数のバイトとして扱われる（[「日本語と文字コードの注意」](../regex/multibyte.md)）。

## `N` が最後の行で出力するかどうか

GNU sed は最後の行の `N` で、パターン空間を出力して終わる。POSIX は出力しないと定めている。`POSIXLY_CORRECT` か `--posix` で、POSIX の挙動になる。

## ラベルの終わり

GNU sed は `:a;N;$!ba` のように、`;` でラベル名を終えられる。POSIX の sed では `:`、`b`、`t` のあとに `;` でほかのコマンドを続けられず、BSD の sed は行末までをラベル名として読む。そのため、`-e` で分けるか、改行で区切る。
