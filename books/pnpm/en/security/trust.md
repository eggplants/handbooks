# `trustPolicy`: reject versions whose trust has dropped

The npm registry has mechanisms that show where and how a package was built and published. One is Trusted Publishing, which publishes from CI without a token. The other is provenance, which attaches a signed record of how the package was built. If a package that has always been published with such evidence suddenly has a new version without it, the maintainer's account may have been hijacked and the version published from someone's own machine.

With `trustPolicy: no-downgrade`, pnpm rejects a version whose trust evidence is weaker than that of an earlier version. It is disabled by default, so enable it by writing it in `pnpm-workspace.yaml`.

`chokidar` published 4.0.0 and 4.0.1 with provenance, but 4.0.2 and 4.0.3 do not have it. If you enable `trustPolicy` and try to add 4.0.3, it is rejected.

```console
$ cat pnpm-workspace.yaml
trustPolicy: no-downgrade
$ pnpm add chokidar@4.0.3
✓ Lockfile passes supply-chain policies (verified 31ms ago)
Error:   × adding a new package
  ╰─▶ Failed to resolve dependency tree: Failed to resolve dependency: High-risk trust downgrade for "chokidar@4.0.3" (possible package takeover)

      Failed to resolve chokidar@4.0.3
```

Weaker evidence does not necessarily mean that the package was hijacked. The maintainers may simply have changed their publishing procedure. If you check the release notes and the repository and conclude that there is no problem, exclude the version by writing it in `trustPolicyExclude`.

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

The comparison follows the order of publication dates, not the order of version numbers. If any one version published before a given version has stronger evidence, that version is rejected.

| Setting | Default | Description |
|---|---|---|
| `trustPolicy` | `off` | `no-downgrade` rejects versions whose trust has dropped |
| `trustPolicyExclude` | none | Packages and versions that are not checked (`chokidar@4.0.3`, for example) |
| `trustPolicyIgnoreAfter` | none | Versions published more than this many minutes ago are not checked |

`trustPolicyIgnoreAfter` saves you from excluding, one by one, old versions that were published before the evidence mechanisms existed. The reasoning is that an old version has been in use for a long time, so the worry about a hijack is smaller.

Like `minimumReleaseAge`, `trustPolicy` is checked again when you install from the lockfile. The pnpm version pinned in `package.json` is also subject to the check.
