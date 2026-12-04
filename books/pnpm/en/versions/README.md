# Pinning the versions of `pnpm` and Node.js

Even with the same lockfile, a different version of pnpm can change how the lockfile is written and the details of how installation behaves. A different version of Node.js can change the results of scripts. You want everyone on the team and CI to use the same versions.

pnpm 12 pins both in `package.json`, and it downloads and uses the versions written there by itself. You do not need another tool such as Corepack or nvm.

![pnpm reads the version pinned in package.json, and if it differs from the one on your machine, downloads that version and hands the command over to it](../images/pm-switch.svg)

| What to pin | Field in `package.json` | Effect of pinning |
|---|---|---|
| pnpm | `devEngines.packageManager` (and `packageManager`) | Even if a different version of pnpm runs, it switches to the pinned version |
| Node.js | `devEngines.runtime` | Scripts and `pnpm exec` run on the pinned version of Node.js |

For both, the chosen version and its hash are recorded in the lockfile. What pnpm downloads goes into the store, so from the second time on it is ready immediately.
