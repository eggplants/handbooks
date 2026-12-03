# `allowBuilds`: 依存のビルドスクリプトを許可する

依存のパッケージの `package.json` にはインストールのときに実行するスクリプト（`preinstall`、`install`、`postinstall`）を書ける。ネイティブのアドオンをビルドしたり、OS に合った実行ファイルを用意したりするための仕組みだが、乗っ取られたパッケージがマルウェアを動かす入口にもなってきた。npm はこれを既定で実行する。pnpm は許可したパッケージのものしか実行しない。

## 許可していないビルドスクリプトに出会ったとき

ビルドスクリプトを持つ `esbuild` を足すと、`pnpm add` は依存を入れたうえで、エラーで終わる。

```console
$ pnpm add -D esbuild
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 3, downloaded 2, added 2, done

devDependencies:
+ esbuild 0.28.2

Error: ERR_PNPM_IGNORED_BUILDS

  × adding a new package
  ╰─▶ Ignored build scripts: esbuild@0.28.2
  help: Run "pnpm approve-builds" to pick which dependencies should be allowed to run scripts.
$ git status --short
 M package.json
 M pnpm-lock.yaml
```

**エラーで終わっても、`package.json` とロックファイルは書き換わっている。** `esbuild` は入っていて、ビルドスクリプトだけが実行されていない。許可が決まるまで、`pnpm install` も同じエラーで終わる。どのパッケージのスクリプトを止めたかは、`pnpm ignored-builds` で確かめられる。

```console
$ pnpm ignored-builds
Automatically ignored builds during installation:
  esbuild
hint: To allow the execution of build scripts for a package, add its name to "allowBuilds" and set to "true", then run "pnpm rebuild".
hint: For example:
hint: allowBuilds:
hint:   esbuild: true
hint: If you don't want to build a package, set it to "false" instead.
```

## 許可する・断る

`pnpm approve-builds` にパッケージ名を渡すと、許可を `pnpm-workspace.yaml` の `allowBuilds` に書き、そのパッケージのビルドスクリプトを実行する。

```console
$ pnpm approve-builds esbuild
✓ Lockfile passes supply-chain policies (verified 48ms ago)
Already up to date
.../esbuild@0.28.2/node_modules/esbuild postinstall$ node install.js
.../esbuild@0.28.2/node_modules/esbuild postinstall: Done
$ cat pnpm-workspace.yaml
allowBuilds:
  esbuild: true
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 156ms ago)
Lockfile is up to date, resolution step is skipped
Done in 9ms using pnpm v12.23.0
```

`pnpm-workspace.yaml` はコミットする。許可はプロジェクトの設定なので、ほかのマシンや CI でも同じパッケージのスクリプトだけが動く。

ビルドスクリプトを実行しなくても動くパッケージなら、名前の前に `!` を付けて断る。断ったことも `allowBuilds` に `false` として記録され、エラーにはならなくなる。

```console
$ pnpm approve-builds '!esbuild'
$ cat pnpm-workspace.yaml
allowBuilds:
  esbuild: false
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 51ms ago)
Lockfile is up to date, resolution step is skipped
Already up to date
Done in 17ms using pnpm v12.23.0
```

名前を付けずに端末で `pnpm approve-builds` を実行すると、許可を待っているパッケージが一覧になり、許可するものを選べる。選ばなかったものは断ったことになる。

## 足すときに許可する

足すパッケージにビルドスクリプトがあると分かっているなら、`pnpm add` に `--allow-build` を付ける。許可を書いてからインストールするので、エラーにならない。

```console
$ pnpm add -D esbuild --allow-build=esbuild
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 5, downloaded 0, added 2, done

devDependencies:
+ esbuild 0.28.2

Done in 46ms using pnpm v12.23.0
$ cat pnpm-workspace.yaml
allowBuilds:
  esbuild: true
```

## `allowBuilds` の書き方

`allowBuilds` のキーには名前のほか、バージョンを付けた名前も書ける。バージョンを付けると、許可したバージョンから上げたときに、もう一度確かめることになる。

```yaml
allowBuilds:
  esbuild: true
  core-js: false
  sharp@0.34.5: true
```

Git のリポジトリから入れたパッケージは、名前だけでは許可できない。`<名前>@<リポジトリの URL>` をキーにする。

許可したあとでビルドをやり直したいときは、`pnpm rebuild <名前>` を実行する。

```console
$ pnpm rebuild esbuild
✓ Lockfile passes supply-chain policies (verified 10s ago)
Already up to date
.../esbuild@0.28.2/node_modules/esbuild postinstall$ node install.js
.../esbuild@0.28.2/node_modules/esbuild postinstall: Done
Done in 89ms using pnpm v12.23.0
```

## エラーにせず警告にする

`strictDepBuilds: false` にすると、許可していないビルドスクリプトがあっても、インストールは成功する。止めたことは最後に表示される。

```console
$ pnpm add -D esbuild
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 5, downloaded 0, added 2, done

devDependencies:
+ esbuild 0.28.2

Packages awaiting approval:
  esbuild  build

Run "pnpm approve" to review the packages awaiting approval.
Done in 43ms using pnpm v12.23.0
```

許可を待っているパッケージは `pnpm permissions list` でも確かめられる。`pnpm approve` は `pnpm approve-builds` と同じく許可を決めるコマンドである。

```console
$ pnpm permissions list
Awaiting approval:
  esbuild  build

Run "pnpm approve" to review the packages awaiting approval.
```

すべての依存のビルドスクリプトを許可する `dangerouslyAllowAllBuilds: true` という設定もある。名前のとおり危険で、いま入っている依存だけでなく、これから入る依存や、乗っ取られた依存のスクリプトもすべて実行することになる。

| 設定 | 既定 | 内容 |
|---|---|---|
| `allowBuilds` | なし | パッケージごとの許可（`true`）と拒否（`false`） |
| `strictDepBuilds` | `true` | 許可も拒否もしていないビルドスクリプトがあれば、インストールを失敗させる |
| `dangerouslyAllowAllBuilds` | `false` | 拒否したもの以外のすべてのビルドスクリプトを実行する |
| `ignoreScripts` | `false` | プロジェクト自身のものも含め、スクリプトを一切実行しない |
