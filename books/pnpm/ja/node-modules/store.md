# ストアとハードリンク

同じバージョンの `ms` を使うプロジェクトが三つあっても、`ms` の `index.js` はディスクに一つしかない。ストアの場所は `pnpm store path` で分かる。

```console
$ pnpm store path
/home/alice/.local/share/pnpm/store/v11
```

ストアはパッケージのファイルを中身のハッシュで名前を付けて置くディレクトリである。中身で場所が決まるので、同じ中身のファイルはどのパッケージのどのバージョンから来ても一つになる。パッケージのバージョンが上がっても、変わったファイルだけが新しく増える。

`hello` と `other` の二つのプロジェクトで、`ms` の `index.js` を `stat` で調べると、i ノード番号（2 列目）が同じである。1 列目はハードリンクの数で、ストアのファイルと、プロジェクトの `node_modules` の中のファイルを合わせた数になる（例のマシンには、同じ `ms` を使うプロジェクトがもう一つあるので 4 になった）。

```console
$ stat -c "%h %i %n" node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js ../other/node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
4 13606 node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
4 13606 ../other/node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
```

ハードリンクは同じファイルにもう一つの名前を付けるだけなので、プロジェクトを増やしてもディスクはほとんど増えない。ダウンロードもストアにないファイルの分だけで済むので、二つ目からのインストールは速い。

ストアの場所は、環境変数 `PNPM_HOME` があれば `$PNPM_HOME/store`、なければ Linux では `~/.local/share/pnpm/store`（`XDG_DATA_HOME` があれば `$XDG_DATA_HOME/pnpm/store`）、macOS では `~/Library/pnpm/store`、Windows では `~/AppData/Local/pnpm/store` が既定である。`storeDir` の設定で変えられる。

## ハードリンクを張れないとき

ハードリンクは同じファイルシステムの中でしか張れない。プロジェクトがストアと別のディスクにあると、pnpm はファイルをコピーする。どう取り込むかは `packageImportMethod` で決まり、既定の `auto` は Linux と Windows ではハードリンク、クローン（コピーオンライト）、コピーの順に試す。macOS ではクローンを先に試す。

| 値 | 取り込み方 |
|---|---|
| `auto` | 試せる方法を順に試す（既定） |
| `hardlink` | ハードリンク |
| `clone` | クローン。btrfs や APFS のようなコピーオンライトのファイルシステムで使える |
| `clone-or-copy` | クローンを試し、できなければコピー |
| `copy` | コピー |

## `node_modules` の中のファイルを書き換えない

**ハードリンクなので、`node_modules` の中のファイルを書き換えると、ストアのファイルも、同じファイルを使うほかのプロジェクトも書き換わる。** デバッグのつもりで `hello` の `node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js` の末尾に `// edited` という行を足すと、`other` プロジェクトの `ms` にも同じ行が現れる。書き換えたかどうかは `pnpm store status` で確かめられる。

```console
$ tail -n 1 ../other/node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
// edited
$ pnpm store status
Error: ERR_PNPM_MODIFIED_DEPENDENCY

  × Packages in the store have been mutated
  │ These packages are modified:
  │ ms@2.1.3
```

`pnpm install --force` を実行すると、pnpm はパッケージを取り込み直し、壊れたファイルに元の中身を書き戻す。同じファイルに書き戻すので、`hello` で実行しただけで、`other` の `ms` も元に戻る。

```console
$ pnpm install --force
✓ Lockfile passes supply-chain policies (verified 5m ago)
Lockfile is up to date, resolution step is skipped
Packages: +3
+++
Progress: resolved 3, reused 2, downloaded 1, added 3, done
Done in 80ms using pnpm v12.23.0
$ pnpm store status
Packages in the store are untouched
$ tail -n 1 ../other/node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
}
```

依存のコードを直したいなら、`node_modules` を直接いじらずに `pnpm patch` を使う（[「`pnpm patch`: 依存にパッチを当てる」](../fix/patch.md)）。

## `pnpm store prune`: 使われていないパッケージを消す

pnpm はストアからパッケージを自動では消さない。依存を更新したり、プロジェクトを消したりすると、どのプロジェクトからも使われないパッケージがストアに残る。`pnpm store prune` はそれを消す。

```console
$ pnpm store prune
Removed all cached metadata files
Removed 18 files (11591296 bytes)
Removed 4 packages
```

どのプロジェクトが使っているかを、pnpm はストアの中の `projects` ディレクトリに置いたリンクで覚えている。消したパッケージがあとで必要になっても、pnpm がもう一度ダウンロードするだけなので、`prune` を実行してプロジェクトが壊れることはない。ただし、ブランチを切り替えて古い依存に戻るたびにダウンロードし直すことになるので、頻繁に実行するほどのものでもない。
