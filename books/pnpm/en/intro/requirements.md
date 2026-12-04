# System requirements

pnpm 12 is distributed as executables built for each combination of OS and CPU. The official releases include the following combinations.

| OS | CPU |
|---|---|
| Linux (glibc) | x64, arm64, riscv64, ppc64le, s390x, loong64 |
| Linux (musl) | x64, arm64 |
| macOS | arm64, x64 |
| Windows | x64, arm64 |
| FreeBSD | x64 |
| NetBSD | x64 |
| Android | arm64, x64 |

The musl builds are for distributions that do not have glibc, such as Alpine Linux. pnpm 12 does not run on a combination that is not in this table. In that case, use pnpm 11, which is written in JavaScript.

## Node.js

pnpm 12 itself runs without Node.js. However, a project's `scripts` and the build scripts of its dependencies often run on `node`, so you usually need Node.js to install and use packages.

You can install Node.js yourself or let pnpm install it. pnpm can download and use the version of Node.js that the project specifies ([`devEngines.runtime`: pin the Node.js version](../versions/runtime.md)).

If you install pnpm as an npm package, you need Node.js only at install time: Node.js 18 or later for `npm install -g pnpm`, and Node.js 22.13 or later for `npx get-pnpm`. Once installed, pnpm runs without Node.js.

## Git

When a dependency is a Git repository, pnpm downloads the archive that a host such as GitHub provides if it can, and clones with `git` if it cannot. Cloning requires `git` to be on your PATH. If you use only packages from the npm registry, you do not need `git`.
