# `-.` / `-L` / `-d` / `--max-filesize`: たどる範囲を調整する

ディレクトリのたどり方を決めるオプションは、無視ファイルや glob と独立している。

## `-.`: 隠しファイルを検索する

`-.`（`--hidden`）は、隠しファイルと隠しディレクトリを検索の対象にする。`.github` の中を検索するときに使う。

```console
$ rg --hidden checkout
.git/hooks/push-to-checkout.sample
37:# essentially the same as git switch or git checkout that switches
42:# for the default behaviour for git's push-to-checkout hook defined in

.git/hooks/sendemail-validate.sample
53:	git worktree add -fd --checkout "$worktree" "refs/remotes/$remote/$ref" &&

.github/workflows/ci.yml
7:      - uses: actions/checkout@v4
```

`.git` の中の見本のファイルまで出力に混ざった。`.git` を外すには、`-g '!.git'` を足す。

```console
$ rg --hidden checkout -g '!.git'
.github/workflows/ci.yml
7:      - uses: actions/checkout@v4
```

`--hidden` は、隠しファイルの絞り込みだけを外す。`.gitignore` に載っているファイルは隠しファイルでも外れたままである。これも外すには `-uu` か `--no-ignore` を足す（[「`-u`: 絞り込みを段階的に外す」](unrestricted.md)）。

## `-L`: シンボリックリンクをたどる

初期設定ではシンボリックリンクの先をたどらない。`acme/shared` は隣の `acme-shared` へのリンクで、中の `common.py` は検索されない。`-L`（`--follow`）を付けると、リンクの先も検索する。

```console
$ rg TODO shared
shared/common.py
2:    # TODO: move this helper into acme.utils
$ rg -L TODO shared
shared/common.py
2:    # TODO: move this helper into acme.utils
$ rg -L --files | rg shared
shared/common.py
```

1 つ目のコマンドは `shared` を名前で渡したので、リンクの先が検索された。ディレクトリをたどる途中で見つけたリンクは、`-L` がなければたどらない。

リンクが親のディレクトリを指していて、たどると同じ場所に戻る場合は、`rg` が検出してエラーのメッセージを出す。

```console
$ ln -s . loop
$ rg -L TODO > /dev/null
rg: File system loop found: ./loop points to an ancestor ./
```

## `-d`: たどる深さを限る

`-d`（`--max-depth`）は、ディレクトリを何階層まで下るかを決める。`-d 1` は、検索を始めたディレクトリの直下のファイルだけを対象にする。

```console
$ rg --files -d 1
Makefile
README.md
acme.toml
```

`-d 0` は、何も検索しない。

## `--max-filesize`: 大きなファイルを除く

`--max-filesize` は、指定したバイト数より大きいファイルを検索しない。数のあとに `K`、`M`、`G` を付けられる。`data/big.txt` は 640,000 バイトある。

```console
$ rg --files --max-filesize 100K | rg big; echo "exit=$?"
exit=1
$ rg -c acme --max-filesize 1M data/big.txt
40000
```

## `--one-file-system`: 別のファイルシステムに入らない

`--one-file-system` は、検索を始めたディレクトリとは別のファイルシステムに、入らないようにする。マウントされているディレクトリをたどりたくないときに使う。
