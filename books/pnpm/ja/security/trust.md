# `trustPolicy`: 信頼の下がったバージョンを断る

npm レジストリには、パッケージがどこでどうビルドされて公開されたかを示す仕組みがある。CI からトークンを使わずに公開する Trusted Publishing や、ビルドの来歴を署名付きで添える provenance（来歴の証明）である。こうした証拠を付けて公開してきたパッケージの新しいバージョンに、急に証拠が付いていなかったら、メンテナーのアカウントが乗っ取られ、手元から公開された疑いがある。

`trustPolicy: no-downgrade` を設定すると、pnpm は、以前のバージョンより信頼の証拠が弱いバージョンを断る。既定では無効なので、`pnpm-workspace.yaml` に書いて有効にする。

`chokidar` は、4.0.0 と 4.0.1 を provenance 付きで公開したが、4.0.2 と 4.0.3 には付いていない。`trustPolicy` を有効にして 4.0.3 を足そうとすると、断られる。

```console
$ cat pnpm-workspace.yaml
trustPolicy: no-downgrade
$ pnpm add chokidar@4.0.3
✓ Lockfile passes supply-chain policies (verified 31ms ago)
Error:   × adding a new package
  ╰─▶ Failed to resolve dependency tree: Failed to resolve dependency: High-risk trust downgrade for "chokidar@4.0.3" (possible package takeover)

      Failed to resolve chokidar@4.0.3
```

証拠が弱くなったからといって、必ず乗っ取られたわけではない。公開の手順を変えただけのこともある。リリースノートやリポジトリを確かめて問題がないと判断したら、`trustPolicyExclude` にバージョンを書いて除外する。

```console
$ cat pnpm-workspace.yaml
trustPolicy: no-downgrade
trustPolicyExclude:
  - chokidar@4.0.3
$ pnpm add chokidar@4.0.3
✓ Lockfile passes supply-chain policies (verified 31ms ago)
Packages: +2
++
Progress: resolved 2, reused 3, downloaded 2, added 2, done

dependencies:
+ chokidar 4.0.3 (6.0.0 is available)

Done in 180ms using pnpm v12.23.0
```

比べるのは公開の日付の順で、バージョン番号の順ではない。あるバージョンより前に公開されたどれか一つにでも強い証拠があれば、そのバージョンは断られる。

| 設定 | 既定 | 内容 |
|---|---|---|
| `trustPolicy` | `off` | `no-downgrade` で、信頼の下がったバージョンを断る |
| `trustPolicyExclude` | なし | 確かめないパッケージやバージョン（`chokidar@4.0.3` など） |
| `trustPolicyIgnoreAfter` | なし | 公開からこの分数より古いバージョンは確かめない |

`trustPolicyIgnoreAfter` は、証拠の仕組みができる前に公開された古いバージョンを、いちいち除外しなくて済むようにする設定である。古いバージョンは長く使われてきたぶん、乗っ取りの心配が小さいと考える。

`trustPolicy` も、`minimumReleaseAge` と同じく、ロックファイルからインストールするときに確かめ直される。`package.json` で固定した pnpm 自身のバージョンも確かめる対象になる。
