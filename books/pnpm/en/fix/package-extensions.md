# `packageExtensions`: fill in a dependency's `package.json`

`legacy-fmt` is a small package that returns a warning string colored yellow, and it loads `picocolors` internally. Its `package.json`, however, does not list `picocolors` in `dependencies`. In npm's flat `node_modules`, this is an omission that happens to work whenever another dependency has brought in `picocolors`. With pnpm, it does not work.

```console
$ node warn.mjs
node:internal/modules/package_json_reader:331
  throw new ERR_MODULE_NOT_FOUND(packageName, fileURLToPath(base), null);
        ^

Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'picocolors' imported from /home/alice/work/hello/node_modules/.pnpm/legacy-fmt@file+..+legacy-fmt/node_modules/legacy-fmt/index.js
    at Object.getPackageJSONURL (node:internal/modules/package_json_reader:331:9)
    at packageResolve (node:internal/modules/esm/resolve:784:25)
    at moduleResolve (node:internal/modules/esm/resolve:873:18)
    at defaultResolve (node:internal/modules/esm/resolve:1006:11)
    at #cachedDefaultResolve (node:internal/modules/esm/loader:705:20)
    at #resolveAndMaybeBlockOnLoaderThread (node:internal/modules/esm/loader:725:38)
    at ModuleLoader.resolveSync (node:internal/modules/esm/loader:763:56)
    at #resolve (node:internal/modules/esm/loader:687:17)
    at ModuleLoader.getOrCreateModuleJob (node:internal/modules/esm/loader:607:35)
    at ModuleJob.syncLink (node:internal/modules/esm/module_job:276:33) {
  code: 'ERR_MODULE_NOT_FOUND'
}

Node.js v24.22.2
```

The `imported from` in the error shows that what tried to load `picocolors` was not the project's code but `legacy-fmt` inside the virtual store. Since `picocolors` is nowhere in the project, it was not found even through the escape hatch on the dependency side (`.pnpm/node_modules`).

Adding `picocolors` to the project's `package.json` does not make it visible to `legacy-fmt`. It has to be added as a dependency of `legacy-fmt`. `packageExtensions` makes pnpm resolve dependencies as if the fields had been added to the dependency's `package.json`.

```console
$ cat pnpm-workspace.yaml
packageExtensions:
  legacy-fmt:
    dependencies:
      picocolors: ^1.1.1
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 62ms ago)
Packages: +2
++
Progress: resolved 2, reused 10, downloaded 0, added 2, done
Done in 17ms using pnpm v12.23.0
$ node warn.mjs
warning: disk is almost full
$ pnpm why picocolors
picocolors@1.1.1
└─┬ legacy-fmt
  └── hello@1.0.0 (dependencies)

Found 1 version of picocolors
```

`pnpm why` shows that `picocolors` is installed as a dependency of `legacy-fmt`.

## Syntax

The key is a name or `<name>@<range>`. With a range, the fields are added only to those versions. The fields you can add are `dependencies`, `optionalDependencies`, `peerDependencies`, and `peerDependenciesMeta`.

```yaml
packageExtensions:
  legacy-fmt@1:
    dependencies:
      picocolors: ^1.1.1
  react-redux:
    peerDependencies:
      react-dom: "*"
```

You can add but you cannot delete. To remove a dependency or change the version it asks for, use `overrides` ([`overrides`: replace a dependency's version](overrides.md)).

The omission is a defect on the `legacy-fmt` side, so once you have worked around it, let upstream know as well. When upstream releases a fixed version and you move up to it, delete the `packageExtensions` entry.
