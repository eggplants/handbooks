# グローバルパッケージ

どのディレクトリでも使いたいコマンドラインツールは、プロジェクトではなくグローバルに入れる。`pnpm add` に `-g`（`--global`）を付ける。

```console
$ pnpm add -g cowsay
.../global/v11/23c3a-18ed7af2390142ad-0  | Progress: resolved 0, reused 1, downloaded 0, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             .local/share/pnpm/store/v11/links
.../global/v11/23c3a-18ed7af2390142ad-0  | Progress: resolved 33, reused 33, downloaded 0, added 33, done

dependencies:
+ cowsay 1.6.0

Done in 31ms using pnpm v12.23.0
$ cowsay -f tux hi
 ____
< hi >
 ----
   \
    \
        .--.
       |o_o |
       |:_/ |
      //   \ \
     (|     | )
    /'\_   _/`\
    \___)=(___/

```

コマンドは `PNPM_HOME/bin` に置かれる。`pnpm setup`（[「`pnpm` の導入」](intro/install.md)）でこのディレクトリが PATH に入っていれば、すぐに使える。場所は `pnpm bin -g` で分かる。

```console
$ pnpm bin -g
/home/alice/.local/share/pnpm/bin
```

`sudo` を付けて実行しない。pnpm はグローバルパッケージを実行したユーザーのホームディレクトリに置くので、`sudo` で実行すると、グローバルを変えるコマンドはエラーになる。

## 一覧と削除

```console
$ pnpm list -g
Legend: production dependency, optional only, dev only

/home/alice/.local/share/pnpm/global/v11 (PRIVATE)
│
│   dependencies:
├── cowsay@1.6.0
├── node@24.22.3
└── pnpm@12.23.0
$ pnpm remove -g cowsay
Done in 2ms using pnpm v12.23.0
```

一覧の `pnpm` は `pnpm setup` や `pnpm self-update` で入れた pnpm 自身で、`node` は `pnpm runtime set node -g` で入れた Node.js である（[「`devEngines.runtime`: Node.js のバージョンを固定する」](versions/runtime.md)）。

| コマンド | 内容 |
|---|---|
| `pnpm add -g <pkg>` | グローバルに入れる |
| `pnpm remove -g <pkg>` | グローバルから外す |
| `pnpm update -g [<pkg>]` | グローバルのパッケージを新しくする |
| `pnpm outdated -g` | 新しいバージョンが出たグローバルのパッケージを探す |
| `pnpm list -g` | グローバルのパッケージを一覧する |
| `pnpm approve-builds -g` | グローバルのパッケージのビルドスクリプトを許可する |

## パッケージごとに分けて入れる

グローバルのパッケージは一つずつ別々のプロジェクトとして、`PNPM_HOME/global/v11` の下に入る。それぞれが自分の `package.json` とロックファイルを持つので、あるツールを入れたせいで、別のツールの依存のバージョンが変わることはない。

`pnpm add -g eslint prettier` のように空白で区切って並べても、別々に入る。peer 依存のプラグインとその本体のように、一つの `node_modules` にいっしょに入れたいものは、`,` でつないで渡す。

```console
$ pnpm add -g eslint,eslint-plugin-acme
```

`,` でつないで入れたものは一つの組になり、`pnpm remove -g` でどれか一つを外すと組ごと消える。

## ビルドスクリプトと安全のための設定

グローバルに入れるパッケージにも、ビルドスクリプトの許可と `minimumReleaseAge` が効く。グローバルの許可はプロジェクトの `pnpm-workspace.yaml` ではなく、グローバルの `config.yaml` の `globalPackagesConfig` に記録される。`pnpm add -g` に `--allow-build` を付けるか、あとで `pnpm approve-builds -g` を実行して許可する。

一度だけ使うツールなら、グローバルに入れずに `pnx` で実行する方法もある（[「`pnx`: 入れずに一度だけ実行する」](run/pnx.md)）。
