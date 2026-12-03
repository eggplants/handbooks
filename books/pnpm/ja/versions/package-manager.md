# `devEngines.packageManager`: `pnpm` のバージョンを固定する

`pnpm init` で作った `package.json` には、はじめから pnpm のバージョンが書かれている（[「`pnpm add`: 依存を足す」](../basics/add.md)）。

```json
  "devEngines": {
    "packageManager": {
      "name": "pnpm",
      "version": "12.23.0",
      "onFail": "download"
    }
  },
  "packageManager": "pnpm@12.23.0",
```

`devEngines.packageManager` が pnpm の読む固定で、`version` には範囲も書ける（`">=12.0.0 <13.0.0"`）。`packageManager` は Corepack が読む欄で、バージョンそのものしか書けない。pnpm は両方を書き、両方を読む。

`onFail: "download"` は、実行した pnpm のバージョンが固定と合わないときに、固定したバージョンをダウンロードして、そちらにコマンドを任せるという意味である。

## 固定したバージョンに切り替わる

固定を 12.22.0 に書き換えたプロジェクトで、12.23.0 の pnpm を実行する。

```console
$ grep -A6 devEngines package.json
  "devEngines": {
    "packageManager": {
      "name": "pnpm",
      "version": "12.22.0",
      "onFail": "download"
    }
  },
$ pnpm --version
12.22.0
$ pnpm install
Already up to date
Done in 4ms using pnpm v12.22.0
```

`pnpm --version` の時点で、pnpm は 12.22.0 をダウンロードして切り替わっている。切り替わったことを知らせる表示はないので、どのバージョンが動いたかは `Done in ... using pnpm v12.22.0` の行や `pnpm --version` で確かめる。選ばれたバージョンは、ロックファイルの前の文書（`packageManagerDependencies`）に記録される（[「`pnpm-lock.yaml` を読む」](../deps/lockfile.md)）。

固定を無視して、いま実行している pnpm を 1 回だけ使いたいときは、`pnpm with current` を前に付ける。`pnpm with <バージョン>` なら、そのバージョンで 1 回だけ実行する。

```console
$ pnpm with current --version
12.23.0
```

## 固定を上げる

プロジェクトの中で `pnpm self-update` を実行すると、pnpm を新しくするだけでなく、`package.json` の固定も書き換える。ワークスペースでは、ルートの `package.json` が書き換わる。

```console
$ pnpm self-update
$ pnpm self-update 12.23.0
```

バージョンを付けなければ、`latest` タグのバージョンに上げる。ただし公開から `minimumReleaseAge` の日数がたっていないバージョンは選ばない。本書の実行例の環境（7 日）で試すと、`latest` の 12.25.1 ではなく、7 日を満たす 12.23.0 に上がった。

`pnpm update` と `pnpm outdated` も固定した pnpm を依存の一つとして扱う。`pnpm outdated` には `pnpm (dev)` として出る（[「`pnpm outdated`: 新しいバージョンが出た依存を探す」](../inspect/outdated.md)）。

## 合わないときの扱いを変える

`onFail` の値で、バージョンが合わないときの扱いが決まる。`package.json` を書き換えずに変えるなら、`pmOnFail` の設定か、`--pm-on-fail` を使う。

| 値 | バージョンが合わないとき |
|---|---|
| `download` | 固定したバージョンをダウンロードして使う（既定） |
| `error` | エラーで止まる |
| `warn` | 警告を出して、実行中の pnpm で続ける |
| `ignore` | 確かめない |

mise や Volta のように、pnpm のバージョンをほかのツールで管理しているなら、グローバルの設定で `pmOnFail: ignore` にする。

```console
$ pnpm config set --global pm-on-fail ignore
```

## ほかのパッケージマネージャーを固定する

pnpm 12 は npm、Yarn、Bun も同じ仕組みで扱う。`pnpm add yarn@4` は Yarn のパッケージを依存に足すのではなく、プロジェクトのパッケージマネージャーを Yarn 4 として `package.json` に記録する。npm のパッケージとしての `yarn` を依存にしたいなら、`pnpm add yarn@npm:yarn@1.22.22` のように `npm:` を付ける。
