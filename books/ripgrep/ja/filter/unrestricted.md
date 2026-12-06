# `-u`: 絞り込みを段階的に外す

探している行が見つからないとき、検索の対象から外れていることが原因かもしれない。`-u`（`--unrestricted`）は、自動の絞り込みを、使った回数だけ外す。

| 指定 | 外す絞り込み | 同じ意味のオプション |
|---|---|---|
| `-u` | 無視ファイル | `--no-ignore` |
| `-uu` | さらに隠しファイル | `--no-ignore --hidden` |
| `-uuu` | さらにバイナリの判定 | `--no-ignore --hidden --binary` |

`.env` には `SECRET` を含む行があるが、`.gitignore` に載っていて、しかも隠しファイルでもある。

```console
$ rg SECRET; echo "exit=$?"
exit=1
$ rg -u SECRET; echo "exit=$?"
exit=1
$ rg -uu SECRET
.env
1:SECRET_KEY=not-a-real-secret
```

`-u` は無視ファイルを外すだけなので、`.env` は隠しファイルとして外れたままで、見つからない。`-uu` で隠しファイルも対象になり、見つかった。

## `-uu` は `.git` の中も検索する

隠しファイルを対象にすると、`.git` ディレクトリの中も検索される。`.git/hooks/` の見本のファイルまで結果に混ざる。

```console
$ rg -uu -c TODO
.git/hooks/sendemail-validate.sample:4
README.md:1
src/acme/config.py:1
src/acme/server.py:1
bin/acme-deploy:1
web/app.js:1
```

`.git` だけを外したいときは、`-g '!.git'` を足す（[「`-g` / `-G` / `--iglob`: glob で絞る」](glob.md)）。

## `-uuu` でバイナリも検索する

`-uuu` は `--binary` を含む。`--binary` はバイナリファイルを検索するが、一致した行は表示しない（[「`--binary` / `-a`: バイナリファイルを扱う」](../encoding/binary.md)）。

```console
$ rg -uuu -c alpha assets
assets/blob.dat:1
```

`-u` を付けた検索で結果が増えたなら、増えた分が自動で外れていたことになる。どの絞り込みで外れたのかを調べるには、`--debug` を使う（[「`--debug`: 外れた理由を調べる」](debug.md)）。
