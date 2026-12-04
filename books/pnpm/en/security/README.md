# Protecting yourself from dependencies

Packages on the npm registry are sometimes hijacked. A maintainer's account is stolen, and a version with malware planted in it is published. In most cases that version is discovered and removed within a few hours, but a machine that runs `npm install` during those hours executes the code planted in `postinstall`.

By default, pnpm puts three gates at the places where such incidents are likely to happen.

![In the flow of an installation, pnpm checks the time since publication, the publisher's trust, and the sources of transitive dependencies when it chooses a version, and after fetching, it runs only the build scripts that have been allowed](../images/guards.svg)

| Gate | What it stops | Setting | Default |
|---|---|---|---|
| Time since publication | Versions that were just published | `minimumReleaseAge` | 1440 minutes (1 day) |
| Build scripts of dependencies | `postinstall` and the like of packages you have not allowed | `allowBuilds`, `strictDepBuilds` | Only the packages you allow |
| Sources of transitive dependencies | Transitive dependencies that use Git or URLs | `blockExoticSubdeps` | Enabled |

In addition, there is `trustPolicy`, which rejects a version whose publisher trust is lower than that of an earlier version. It is disabled by default, and you enable it yourself.

The gates apply when `pnpm add` or `pnpm update` chooses a new version, and also when you install from the lockfile. The `✓ Lockfile passes supply-chain policies` line at the start of an installation is the result of re-checking the versions recorded in the lockfile against your current settings. Even if someone else commits a lockfile that they created with looser settings, your own `pnpm install` finds the problem and stops.

The result of the check is recorded in a cache (`~/.cache/pnpm/lockfile-verified.jsonl`), and when the same lockfile is checked again in a row, pnpm reuses the earlier result, as in `verified 2m ago`.
