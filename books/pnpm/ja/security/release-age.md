# `minimumReleaseAge`: 公開直後のバージョンを避ける

乗っ取られたパッケージの悪いバージョンは、多くの場合、公開から数時間のうちに見つかって消される。それなら、公開されたばかりのバージョンをしばらく使わなければ、その数時間を避けられる。`minimumReleaseAge` は、公開から何分たったバージョンをインストールの候補にするかを決める。既定は 1440 分（1 日）である。

![公開からの日数が足りないバージョンは候補から外れ、範囲の中で日数を満たす最新のバージョンが選ばれる](../images/release-age.svg)

本書の実行例の環境ではグローバルの設定でこれを 10080 分（7 日）にしている。

```console
$ pnpm config get minimumReleaseAge
10080
```

## 範囲で指定したとき

`@types/node` の最新は 6 日前に出た 26.6.11 である。名前だけで足すと、pnpm は 7 日を満たさない 26.6.11 を飛ばし、その前の 26.6.10 を選ぶ。

```console
$ pnpm add -D @types/node
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 5, downloaded 0, added 2, done

devDependencies:
+ @types/node 26.6.10

Done in 27ms using pnpm v12.23.0
```

`pnpm update` や `pnpm outdated` も同じように、日数を満たさないバージョンを候補にしない。

## バージョンを一つに決めて指定したとき

日数を満たさないバージョンを名指しすると、ほかに選べるものがないので、エラーになる。

```console
$ pnpm add -D @types/node@26.6.11
✓ Lockfile passes supply-chain policies (verified 7m ago)
Error: ERR_PNPM_NO_MATURE_MATCHING_VERSION

  × adding a new package
  ╰─▶ 1 version does not meet the minimumReleaseAge constraint:
        @types/node@26.6.11 was published at 2026-11-26T00:49:59.710Z, within the minimumReleaseAge cutoff (2026-11-25T15:45:37.685Z)
  help: Run the install interactively to approve these picks, add them to minimumReleaseAgeExclude in pnpm-workspace.yaml, or wait for the packages to mature (move referenceTime forward if it is set).
```

`help:` にあるとおり、端末で実行していれば、その場で許可するかを尋ねられる。

## ロックファイルに入った新しすぎるバージョン

`--minimum-release-age 0` を付ければ、その 1 回だけ制限を外して入れられる。ただし、ロックファイルに記録されたバージョンも、次の `pnpm install` で確かめ直される。

```console
$ pnpm add -D @types/node@26.6.11 --minimum-release-age 0
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 4, downloaded 1, added 2, done

devDependencies:
+ @types/node 26.6.11

Done in 112ms using pnpm v12.23.0
$ rm -rf node_modules && pnpm install
? Verifying lockfile against supply-chain policies (0/11 entries)...
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
✗ Lockfile failed supply-chain policy check (11/11 entries in 78ms)
Lockfile is up to date, resolution step is skipped
Error: ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION

  × installing dependencies
  ╰─▶ 1 lockfile entries failed verification:
        @types/node@26.6.11 was published at 2026-11-26T00:49:59.710Z, within the minimumReleaseAge cutoff (2026-11-25T15:45:44.051Z)
  help: The lockfile contains entries that the active policies reject. This can mean the lockfile is stale, or that someone committed a lockfile that bypassed the policy locally — inspect recent changes to pnpm-lock.yaml before trusting it. If the changes look expected, run "pnpm clean --lockfile" and then "pnpm install" to rebuild from a fresh resolution. If the fresh resolution still fails and you trust the affected packages, relax the policy that flagged them.
```

**`--minimum-release-age 0` で入れたバージョンは、ロックファイルをコミットすると、ほかの人の `pnpm install` を止める。** ほかの人や CI が同じ設定で確かめ直すからである。同じことは設定をゆるめた誰かがロックファイルをコミットしたときにも起きる。このエラーは、ロックファイルに思わぬ変更が紛れ込んでいないかを確かめるきっかけになる。

## 決まったパッケージだけを除外する

脆弱性の修正版のように、公開直後でもすぐに入れたいバージョンは、`minimumReleaseAgeExclude` に書いて除外する。名前だけを書けばそのパッケージのすべてのバージョンが、`@` でバージョンを付ければそのバージョンだけが除外される。

```console
$ cat pnpm-workspace.yaml
minimumReleaseAgeExclude:
  - "@types/node@26.6.11"
$ pnpm install
? Verifying lockfile against supply-chain policies (0/11 entries)...
✓ Lockfile passes supply-chain policies (11/11 entries in 66ms)
Lockfile is up to date, resolution step is skipped
Packages: +11
+++++++++++
Progress: resolved 11, reused 11, downloaded 0, added 11, done

dependencies:
+ chalk 4.1.0
+ debug 4.4.3

devDependencies:
+ @types/node 26.6.11
+ prettier 3.10.1

Done in 79ms using pnpm v12.23.0
```

`pnpm audit --fix` は、直ったバージョンが日数を満たしていなければ、このリストに自動で書き足す。

## 日数を変える

日数はプロジェクトの `pnpm-workspace.yaml` にも、マシンのグローバルの設定にも書ける。プロジェクトに書けば、そのプロジェクトを扱う全員と CI に効く。

```yaml
# pnpm-workspace.yaml
minimumReleaseAge: 10080
```

`0` にすると制限がなくなる。1 回のコマンドだけ変えるなら、`pnpm install`、`pnpm add`、`pnpm update`、`pnx` に `--minimum-release-age <分>` を付ける。

**`pnpm self-update` だけはプロジェクトの `pnpm-workspace.yaml` の日数を見ない。** pnpm 自身の更新は既定の 1 日か、グローバルの設定か、環境変数か、コマンドラインの値に従う。リポジトリの設定で、pnpm の更新の制限をゆるめたり、逆に古い pnpm に留めたりできないようにするためである。
