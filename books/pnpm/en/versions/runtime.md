# `devEngines.runtime`: pin the Node.js version

The Node.js on your machine is 24, but you want this project to run on Node.js 22, the same as in production. `pnpm runtime set` pins the Node.js version in the project and downloads that version.

```console
$ pnpm runtime set node 22
✓ Lockfile passes supply-chain policies (verified 23s ago)
Downloading node@runtime:22.23.5: 0.00 B/56.85 MB
Downloading node@runtime:22.23.5: 56.85 MB/56.85 MB, done
Packages: +1
+
Progress: resolved 1, reused 3, downloaded 1, added 1, done

devDependencies:
+ node 22.23.5

To make the bare "node" command project-aware, run "pnpm shim add node".
Done in 2.2s using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..2f3bcb6 100644
--- a/package.json
+++ b/package.json
@@ -18,0 +19,5 @@
+    },
+    "runtime": {
+      "name": "node",
+      "version": "22.23.5",
+      "onFail": "download"
```

If you pass `22`, the newest 22.x is chosen and that version is written to `devEngines.runtime`. The version and hash of the downloaded Node.js are also recorded in the lockfile. To pin to a range, rewrite `version` in `package.json` to something like `"^22.0.0"` and then run `pnpm install`.

## Where the pin takes effect

The pinned Node.js is used for whatever you run through pnpm. If you type `node` directly in the shell, the Node.js on your PATH runs, as before.

```console
$ node --version
v24.22.2
$ pnpm exec node --version
v22.23.5
$ pnpm start
$ node src/index.js
hello from v22.23.5
```

Scripts, `pnpm exec`, and the build scripts of dependencies run on the pinned Node.js. This is enough to make everyone on the team and CI use the same Node.js.

## Making the shell's `node` follow the project too

Sometimes you want the `node` that you type in the shell to switch according to the project as well. When you install Node.js globally with pnpm, the `node` placed in `PNPM_HOME/bin` looks at the project's pin to choose which version to run.

```console
$ pnpm runtime set node 24.22.3 -g
.../global/v11/21a55-18ed7a822bd0b252-0  | Progress: resolved 1, reused 0, downloaded 0, added 0
Downloading node@runtime:24.22.3: 0.00 B/58.33 MB
Downloading node@runtime:24.22.3: 58.33 MB/58.33 MB, done
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             .local/share/pnpm/store/v11/links
.../global/v11/21a55-18ed7a822bd0b252-0  | Progress: resolved 1, reused 0, downloaded 1, added 1, done

dependencies:
+ node 24.22.3

Done in 2.1s using pnpm v12.23.0
$ which node
/home/alice/.local/share/pnpm/bin/node
$ node --version
v24.22.3
```

If you run this `node` inside a project that pins Node.js 22, version 22 runs. With the environment variable `PNPM_SHIM_BYPASS=1`, the project's pin is ignored and the globally installed 24 runs.

```console
$ cd ~/work/hello
$ node --version
v22.23.5
$ PNPM_SHIM_BYPASS=1 node --version
v24.22.3
```

You do not need to write a hook into your shell configuration file. Each time the `node` in `PNPM_HOME/bin` runs, it looks for a project upward from the current directory and reads the pin. The pins it reads are `devEngines.runtime` and `engines.runtime`, and for `node` it also reads `.node-version` and `.nvmrc`. To turn this switching off, set `globalShims: false` in the global settings.

**The Node.js installed with `pnpm runtime set node` does not come with `npm`, `npx`, or `corepack`.** If you need npm, install it separately with `pnpm add -g npm`.

| Command | Description |
|---|---|
| `pnpm runtime set node <version>` | Pins it in the project's `devEngines.runtime` |
| `pnpm runtime set node <version> -g` | Installs it globally |
| `pnpm runtime set node lts -g` | Installs the newest LTS globally |

For `<version>` you can pass `22`, `22.23.5`, `lts`, `latest`, and also the code name of an LTS release (`jod`, for example). Deno (`deno`) and Bun (`bun`) are handled the same way.
