# Settings reference

This page collects the settings covered in this book. All of them can be written in the project's `pnpm-workspace.yaml`. Those marked "Yes" in the "Global" column can also be written in the global `config.yaml` (`~/.config/pnpm/config.yaml` on Linux). [Where settings live](../config/README.md) explains where they go and in what order they take precedence.

## Dependency safety

| Key | Default | Global | Description |
|---|---|---|---|
| `minimumReleaseAge` | `1440` | Yes | Only versions that have been published for at least this many minutes are candidates ([`minimumReleaseAge`: avoid freshly published versions](../security/release-age.md)) |
| `minimumReleaseAgeExclude` | none | Yes | Packages and versions to which `minimumReleaseAge` does not apply |
| `trustPolicy` | `off` | Yes | `no-downgrade` rejects versions whose trust evidence has weakened ([`trustPolicy`: reject versions whose trust has dropped](../security/trust.md)) |
| `trustPolicyExclude` | none | Yes | Packages and versions to which `trustPolicy` does not apply |
| `trustPolicyIgnoreAfter` | none | Yes | Does not check the trust of versions published more than this many minutes ago |
| `blockExoticSubdeps` | `true` | Yes | Forbids transitive dependencies from using Git or URLs ([Version specifiers and package sources](../deps/specs.md)) |
| `allowBuilds` | none | No | Whether to allow (`true`) or refuse (`false`) the build scripts of each dependency ([`allowBuilds`: allow a dependency's build scripts](../security/builds.md)) |
| `strictDepBuilds` | `true` | Yes | Fails the installation if there is a build script that is neither allowed nor refused |
| `dangerouslyAllowAllBuilds` | `false` | Yes | Runs the build scripts of all dependencies except those you refused |
| `ignoreScripts` | `false` | Yes | Runs no scripts, including the project's own |
| `audit.level` | `low` | No | The lowest severity that `pnpm audit` reports ([`pnpm audit`: find vulnerable dependencies](../inspect/audit.md)) |
| `audit.ignore` | none | No | IDs of advisories that `pnpm audit` ignores |

## Resolving and writing dependencies

| Key | Default | Global | Description |
|---|---|---|---|
| `saveExact` | `false` | Yes | Writes the version without `^` in `pnpm add` |
| `savePrefix` | `^` | Yes | The symbol put before the version in `pnpm add` (`^`, `~`, or empty) |
| `overrides` | none | No | Replaces the versions of dependencies ([`overrides`: replace a dependency's version](../fix/overrides.md)) |
| `packageExtensions` | none | No | Adds dependency declarations to a dependency's `package.json` ([`packageExtensions`: fill in a dependency's `package.json`](../fix/package-extensions.md)) |
| `patchedDependencies` | none | No | Patches applied to dependencies. Written by `pnpm patch-commit` ([`pnpm patch`: patch a dependency](../fix/patch.md)) |
| `catalog`, `catalogs` | none | No | Version ranges referred to with `catalog:` ([`catalog:`: set versions in one place](../workspace/catalogs.md)) |
| `registries` | none | Partly | Routing for each registry ([`.npmrc`: registries and authentication](../config/npmrc.md)) |

## `node_modules` and the store

| Key | Default | Global | Description |
|---|---|---|---|
| `nodeLinker` | `isolated` | No | The shape of `node_modules`. `hoisted` gives the same flat layout as npm ([`nodeLinker`: use the same flat layout as `npm`](../node-modules/hoisted.md)) |
| `hoistPattern` | `["*"]` | No | Packages placed in `node_modules/.pnpm/node_modules` ([Undeclared dependencies cannot be imported](../node-modules/strict.md)) |
| `publicHoistPattern` | `[]` | No | Packages hoisted to the top level of `node_modules` |
| `shamefullyHoist` | `false` | No | If `true`, hoists all packages to the top level of `node_modules` |
| `packageImportMethod` | `auto` | Yes | How files are imported from the store ([The store and hard links](../node-modules/store.md)) |
| `storeDir` | A location that depends on the OS | Yes | The location of the store |

## Workspaces

| Key | Default | Global | Description |
|---|---|---|---|
| `packages` | none | No | Patterns for the directories of the workspace's projects ([Workspaces](../workspace/README.md)) |
| `linkWorkspacePackages` | `false` | No | Links a dependency without `workspace:` to a workspace package if it satisfies the range |
| `saveWorkspaceProtocol` | `rolling` | No | How workspace packages are written when they are added |

## Running scripts and managing versions

| Key | Default | Global | Description |
|---|---|---|---|
| `enablePrePostScripts` | `true` | No | Runs scripts with the prefix `pre` or `post` before and after ([Lifecycle scripts](../run/lifecycle.md)) |
| `verifyDepsBeforeRun` | `install` | Yes | What to do before `pnpm run` if `node_modules` is out of date ([`pnpm run`: run a script](../basics/run.md)) |
| `dlxCacheMaxAge` | `1440` | Yes | The number of minutes for which what `pnx` installed is reused ([`pnx`: run a package once without installing it](../run/pnx.md)) |
| `pmOnFail` | `download` | Yes | What to do when the pinned pnpm version does not match ([`devEngines.packageManager`: pin the `pnpm` version](../versions/package-manager.md)) |
| `globalShims` | Enabled for `node`, `deno`, and `bun` | Yes | Whether the global `node` and others follow the project's pin ([`devEngines.runtime`: pin the Node.js version](../versions/runtime.md)) |
| `updateNotifier` | `true` | Yes | Tells you when a newer pnpm is out |
