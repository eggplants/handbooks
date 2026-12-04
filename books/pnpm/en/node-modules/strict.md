# Undeclared dependencies cannot be imported

In a project where you installed `debug`, the `ms` that `debug` uses is on the disk too. In a `node_modules` installed by npm, `ms` is placed at the top level as well, so `import ms from "ms"` works even if you did not list it in `package.json`. With pnpm, it does not work.

```console
$ cat src/days.js
import ms from "ms";

console.log(ms("2 days"));
$ node src/days.js
node:internal/modules/package_json_reader:331
  throw new ERR_MODULE_NOT_FOUND(packageName, fileURLToPath(base), null);
        ^

Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'ms' imported from /home/alice/work/hello/src/days.js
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

Node.js looks for `node_modules/ms` starting at the location of `src/days.js` and moving up through the parent directories, but the project's `node_modules` contains only `debug` and `prettier` at the top level.

```console
$ ls node_modules
debug
prettier
```

A dependency that can be loaded even though it is not listed in `package.json` is called a phantom dependency. With npm it works by chance, and then a project you never touched breaks on the day `debug` stops using `ms` or moves to a new major version of `ms`. With pnpm it fails from the start, so you notice the missing declaration right away. The fix is to list the dependency you use in `package.json`.

```console
$ pnpm add ms
✓ Lockfile passes supply-chain policies (verified 2m ago)
Lockfile is up to date, resolution step is skipped
Already up to date

dependencies:
+ ms 2.1.3

Done in 66ms using pnpm v12.23.0
$ node src/days.js
172800000
```

## Dependencies can import undeclared packages

The strictness applies only to your project's code. Inside the virtual store there is `node_modules/.pnpm/node_modules`, which holds links to every package.

```console
$ ls node_modules/.pnpm/node_modules
ms
```

![Project code sees only the dependencies it declared, while dependency code sees every package listed in .pnpm/node_modules](../images/strict.svg)

When a dependency's code walks up through `node_modules` directories, it reaches this `.pnpm/node_modules` right after the links to its own dependencies. A package that it forgot to list in its own `package.json` is found here. Some published packages import packages that they never declared, so pnpm leaves this escape hatch open by default. Your project's code lives outside `.pnpm`, so it never reaches this location.

`hoistPattern` decides which packages are placed here, and its default is `*` (all of them).

## Hoisting to the top level: `publicHoistPattern`

Some tools look for their plugins at the top level of the project's `node_modules`. To bring a package that the project has not declared up to the top level, write a name pattern in `publicHoistPattern` in `pnpm-workspace.yaml`.

```console
$ cat pnpm-workspace.yaml
publicHoistPattern:
  - ms
$ pnpm install
[WARN] The modules directory at "/home/alice/work/hello/node_modules" has to be recreated. This modules directory was created using a different public-hoist-pattern value.
✓ Lockfile passes supply-chain policies (verified 4m ago)
Lockfile is up to date, resolution step is skipped
Packages: +3
+++
Progress: resolved 3, reused 3, downloaded 0, added 3, done

dependencies:
+ debug 4.4.3

devDependencies:
+ prettier 3.10.1

Done in 13ms using pnpm v12.23.0
$ ls -l node_modules | tail -n +2
lrwxrwxrwx 1 alice alice 36 Dec  3 00:35 debug -> .pnpm/debug@4.4.3/node_modules/debug
lrwxrwxrwx 1 alice alice 30 Dec  3 00:35 ms -> .pnpm/ms@2.1.3/node_modules/ms
lrwxrwxrwx 1 alice alice 43 Dec  3 00:35 prettier -> .pnpm/prettier@3.10.1/node_modules/prettier
```

When you change a setting that affects the shape of `node_modules`, pnpm recreates `node_modules`. The warning on the first line of the output says so.

Patterns can use `*`, and a leading `!` excludes (`"*eslint*"`, `"!@types/react"`). `shamefullyHoist: true` is the same as setting `publicHoistPattern` to `*`: it hoists every package to the top level. Packages hoisted to the top level can be imported from your project's code too, so limit what you hoist to what you need.

| Setting | Default | Where it hoists to |
|---|---|---|
| `hoistPattern` | `["*"]` | `node_modules/.pnpm/node_modules` (visible only to dependencies) |
| `publicHoistPattern` | `[]` | `node_modules` (visible to the project too) |
| `shamefullyHoist` | `false` | If `true`, hoists everything to `node_modules` |
