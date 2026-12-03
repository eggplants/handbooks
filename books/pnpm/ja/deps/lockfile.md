# `pnpm-lock.yaml` を読む

ロックファイルは pnpm が書くファイルで、手で編集するものではない。それでも、レビューでロックファイルの差分を見たり、脆弱性のスキャナーに読ませたりするときには、中身の形を知っておくと役に立つ。

## 二つの YAML 文書

pnpm 12 のロックファイルは `---` で区切った二つの YAML 文書からなることがある。例のプロジェクトのロックファイルも、1 行目が `---` で始まっている。

```console
$ head -n 12 pnpm-lock.yaml
---
lockfileVersion: '9.0'

importers:

  .:
    configDependencies: {}
    packageManagerDependencies:
      pnpm:
        specifier: 12.23.0
        version: 12.23.0
```

![pnpm-lock.yaml は、pnpm 自身のバージョンを記録する前の文書と、プロジェクトの依存を記録する後ろの文書に分かれる](../images/lockfile-docs.svg)

前の文書は pnpm 自身のバージョン（`packageManagerDependencies`）と設定の依存（`configDependencies`）を記録する。`package.json` で pnpm のバージョンを固定すると、そのバージョンの pnpm の実行ファイルの、すべての OS と CPU の分のハッシュがここに並ぶ。後ろの文書がプロジェクトの依存を記録する本体である。

**ロックファイルを読むツールを書くときは、文書が二つあることを前提にする。** YAML のライブラリで最初の文書だけを読むと、前の文書しか得られず、プロジェクトに依存が一つもないように見える。プロジェクトの依存がほしいなら、最後の文書を読む。

## 後ろの文書

後ろの文書は `importers`、`packages`、`snapshots` の三つの部分からなる。例のプロジェクトの後ろの文書から、`packages` と `snapshots` は `chalk` の項目だけを抜き出して示す。

```yaml
lockfileVersion: '9.0'

settings:
  autoInstallPeers: true
  excludeLinksFromLockfile: false

importers:

  .:
    dependencies:
      chalk:
        specifier: ^4.1.0
        version: 4.1.0
      debug:
        specifier: ^4.4.3
        version: 4.4.3(supports-color@7.2.0)
    devDependencies:
      prettier:
        specifier: ^3.10.1
        version: 3.10.1

packages:

  chalk@4.1.0:
    resolution: {integrity: sha512-qwx12AxXe2Q5xQ43Ac//I6v5aXTipYrSESdOgzrN+9XjgEpyjpKuvSGaN4qE93f7TQTlerQQ8S+EQ0EyDoVL1A==}
    engines: {node: '>=10'}

snapshots:

  chalk@4.1.0:
    dependencies:
      ansi-styles: 4.3.0
      supports-color: 7.2.0
```

| 部分 | 記録すること |
|---|---|
| `importers` | プロジェクトごとの直接の依存。`specifier` は `package.json` に書いた範囲、`version` は選んだバージョン |
| `packages` | パッケージごとの取得元と中身のハッシュ（`resolution`）、`engines` などのメタデータ |
| `snapshots` | パッケージごとの依存の解決結果 |

`importers` の `.` はプロジェクトのルートのことで、ワークスペースでは各プロジェクトのパスがここに並ぶ。`debug` のバージョンが `4.4.3(supports-color@7.2.0)` と括弧付きになっているのは、`debug` が任意の peer 依存として `supports-color` を求めていて、`chalk` が連れてきた `supports-color` 7.2.0 がそれに使われたからである。同じパッケージでも peer 依存の解決が違えば、別のものとして記録される。

## コミットとマージ

ロックファイルは `package.json` といっしょにコミットする。ブランチをマージしてロックファイルが衝突したら、手で直さずに `pnpm install` を実行する。衝突した両側がそれぞれ正しいロックファイルなら、pnpm が二つをマージする。

```console
$ git merge add-pify
Auto-merging package.json
Auto-merging pnpm-lock.yaml
CONFLICT (content): Merge conflict in pnpm-lock.yaml
Automatic merge failed; fix conflicts and then commit the result.
$ pnpm install
Merge conflict detected in pnpm-lock.yaml and successfully merged
? Verifying lockfile against supply-chain policies (0/11 entries)...
✓ Lockfile passes supply-chain policies (11/11 entries in 68ms)
Packages: +1
+
Progress: resolved 1, reused 4, downloaded 0, added 1, done

dependencies:
+ picocolors 1.1.1

Done in 79ms using pnpm v12.23.0
```

この例では、一方のブランチが `picocolors` を、もう一方が `pify` を足していた。`pnpm install` のあとのロックファイルには両方が入っているので、`git add pnpm-lock.yaml` してマージのコミットを作る。

ロックファイルだけを `package.json` に合わせたいとき（`node_modules` は触らずに）は、`pnpm install --lockfile-only` を使う。
