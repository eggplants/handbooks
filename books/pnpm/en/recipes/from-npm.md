# Moving from `npm`

You want to move `legacy-app`, which you have grown with npm, to pnpm. You want it to use the same dependency versions as the current `package-lock.json`.

```json
{
  "name": "legacy-app",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "start": "node index.js",
    "lint": "npm run format:check",
    "format:check": "prettier --check index.js"
  },
  "dependencies": {
    "chalk": "^4.1.0",
    "debug": "^4.3.0"
  },
  "devDependencies": {
    "prettier": "^3.0.0"
  }
}
```

## Importing the lockfile

`pnpm import` reads `package-lock.json` (or `yarn.lock` or `npm-shrinkwrap.json`) and creates `pnpm-lock.yaml`, using the versions recorded there wherever possible.

```console
$ pnpm import
Done in 8ms using pnpm v12.23.0
$ grep -A2 -E "^      (chalk|debug|prettier):" pnpm-lock.yaml
      chalk:
        specifier: ^4.1.0
        version: 4.1.2
      debug:
        specifier: ^4.3.0
        version: 4.4.3(supports-color@7.2.0)
--
      prettier:
        specifier: ^3.0.0
        version: 3.10.1
```

The `chalk` 4.1.2 that was in `package-lock.json` was recorded as it is. Delete npm's `node_modules` and `package-lock.json` and install again with pnpm.

```console
$ rm -rf node_modules package-lock.json
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 32ms ago)
Lockfile is up to date, resolution step is skipped
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +9
+++++++++
Progress: resolved 9, reused 9, downloaded 0, added 9, done

dependencies:
+ chalk 4.1.2
+ debug 4.4.3

devDependencies:
+ prettier 3.10.1

Done in 13ms using pnpm v12.23.0
```

## Fixing what stopped working

The first problem you are likely to meet after moving is code that was loading a dependency it had not declared. The `index.js` of `legacy-app` was calling `require` on `ms`, which is not listed in `package.json`. In npm's flat `node_modules`, the `ms` that `debug` had brought in could be loaded.

```js
const chalk = require("chalk");
const ms = require("ms");

console.log(chalk.green(`timeout: ${ms(90000)}`));
```

```console
$ pnpm start
$ node index.js
node:internal/modules/cjs/loader:1568
  throw err;
  ^

Error: Cannot find module 'ms'
Require stack:
- /home/alice/legacy-app/index.js
    at Module._resolveFilename (node:internal/modules/cjs/loader:1564:15)
    at wrapResolveFilename (node:internal/modules/cjs/loader:1118:27)
    at defaultResolveImplForCJSLoading (node:internal/modules/cjs/loader:1142:10)
    at resolveForCJSWithHooks (node:internal/modules/cjs/loader:1169:12)
    at Module._load (node:internal/modules/cjs/loader:1341:5)
    at wrapModuleLoad (node:internal/modules/cjs/loader:261:19)
    at Module.require (node:internal/modules/cjs/loader:1674:12)
    at require (node:internal/modules/helpers:157:16)
    at Object.<anonymous> (/home/alice/legacy-app/index.js:2:12)
    at Module._compile (node:internal/modules/cjs/loader:1929:14) {
  code: 'MODULE_NOT_FOUND',
  requireStack: [
    '/home/alice/legacy-app/index.js'
  ]
}

Node.js v24.22.2
[ELIFECYCLE] Command failed with exit code 1.
```

Listing the dependency you use in `package.json` fixes it.

```console
$ pnpm add ms
? Verifying lockfile against supply-chain policies (0/9 entries)...
✓ Lockfile passes supply-chain policies (9/9 entries in 68ms)
Lockfile is up to date, resolution step is skipped
Already up to date

dependencies:
+ ms 2.1.3

Done in 83ms using pnpm v12.23.0
$ pnpm start
$ node index.js
timeout: 2m
```

If the failure comes not from your own code but from a dependency package that loads a dependency it has not declared, fill it in with `packageExtensions` ([`packageExtensions`: fill in a dependency's `package.json`](../fix/package-extensions.md)). If a tool looks for its plugins at the top level of `node_modules`, hoist them with `publicHoistPattern` ([Undeclared dependencies cannot be imported](../node-modules/strict.md)).

You will also meet build scripts of dependencies. Scripts that npm ran silently make the installation stop in pnpm to ask for permission. Check what they do, and allow only the ones you need with `pnpm approve-builds` ([`allowBuilds`: allow a dependency's build scripts](../security/builds.md)).

## Pinning the `pnpm` version

`pnpm import` does not write the pnpm version to `package.json`. If you add `packageManager` to `package.json` and run `pnpm install`, the version is recorded in the lockfile as well.

```console
$ pnpm install
Already up to date
Done in 3ms using pnpm v12.23.0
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
$ git diff package.json
diff --git a/package.json b/package.json
index 26581c5..f4f31b8 100644
--- a/package.json
+++ b/package.json
@@ -9,9 +9,11 @@
   },
   "dependencies": {
     "chalk": "^4.1.0",
-    "debug": "^4.3.0"
+    "debug": "^4.3.0",
+    "ms": "^2.1.3"
   },
   "devDependencies": {
     "prettier": "^3.0.0"
-  }
+  },
+  "packageManager": "pnpm@12.23.0"
 }
```

**`pnpm add pnpm@12.23.0` does not pin the version.** Unlike `yarn` and `npm`, passing the name `pnpm` adds the npm package `pnpm` to `dependencies`.

## `npm run` inside scripts

The `npm run format:check` in `scripts` works as long as npm is installed. If you want an environment without npm, rewrite it as `pnpm format:check`. A CI or shell that set npm's `npm_config_*` environment variables should be changed to `pnpm_config_*` ([Where settings live](../config/README.md)).

## Moving a workspace

In an npm workspace whose root `package.json` has a `workspaces` field, the first `pnpm install` creates `pnpm-workspace.yaml`.

```console
$ pnpm install
[WARN] Created "pnpm-workspace.yaml" from the "workspaces" field in package.json.
Scope: all 3 workspace projects
Error: ERR_PNPM_FETCH_404

  × installing dependencies
  ╰─▶ Failed to resolve dependency tree: GET https://registry.npmjs.org/@acme%2Fa: Not Found - 404

      Failed to resolve @acme/a@*
  help: @acme/a is not in the npm registry, or you have no permission to fetch it.

        No authorization header was set for the request.
```

**In an npm workspace, a dependency such as `"@acme/a": "*"` is linked to the neighboring package, but pnpm goes looking on the registry by default.** Rewrite dependencies on workspace packages as `"@acme/a": "workspace:*"` ([`workspace:`: depend on a workspace package](../workspace/protocol.md)). If you want to put the rewriting off, write `linkWorkspacePackages: true` in `pnpm-workspace.yaml`, and workspace packages that satisfy the range are linked.

## Preventing installs with `npm`

To keep someone on the team from accidentally running `npm install` and recreating `package-lock.json`, put `only-allow` in the `preinstall` script. Trying to install with npm or Yarn then stops with an error. When this line is exactly `npx only-allow pnpm`, pnpm skips running it, so `pnpm install` does not get slower.

```json
  "scripts": {
    "preinstall": "npx only-allow pnpm"
  }
```
