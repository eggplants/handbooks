# Introduction

Five JavaScript projects mean five `node_modules` directories. npm downloads and unpacks dependencies separately for each project, so the same version of `debug` or `typescript` sits on your disk once per project. The `node_modules` that npm creates is also flat: a package you never listed in `package.json` can still be loaded with `import` if another dependency brought it in. A dependency you forgot to declare works on your machine and breaks the day a transitive dependency changes.

![Left: dependencies copied into every project by npm. Right: dependencies linked from a single store by pnpm.](images/before-after.svg)

pnpm is a package manager that changes both. It keeps the files of each package in one place on the machine and fills each project's `node_modules` with hard links to them. The only packages visible directly under `node_modules` are the ones you listed in `package.json`, and packages you did not list cannot be imported. The commands feel almost the same as npm's: `npm install` becomes `pnpm install`, and `npm run build` can be written as `pnpm build`.

## Audience

This book is for developers who have worked on JavaScript or TypeScript projects with npm. It does not explain what `dependencies` or `scripts` in `package.json` are.

## Version

The explanations and examples in this book are based on pnpm 12.23.0, released on November 22, 2026. Check your version with `pnpm --version`.

pnpm 12 reads the same lockfile and configuration files as pnpm 11. pnpm 10 and earlier keep settings in very different places, so read [Where settings live](config/README.md) before you copy settings from an older article.

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`, and they run on Node.js 24.

```console
$ pnpm --version
12.23.0
```

When pnpm writes to a terminal, it redraws its progress on a single line. The examples in this book show what pnpm prints when its output goes to a file, so every progress update stays on a line of its own.

To keep versions that are less than 7 days old out of the examples, the environment sets `minimumReleaseAge` to 10080 minutes in the global settings ([`minimumReleaseAge`: avoid freshly published versions](security/release-age.md)). If you try the examples yourself, the "latest" version of a dependency may differ from the one shown here.

## Reading this book

For everyday work, the [Basic usage](basics/README.md) chapter in Part 1 is all you need. Part 2 covers the shape of `node_modules`, adding and updating dependencies, inspecting dependencies, running scripts, the settings that protect you from your dependencies, pinning the pnpm and Node.js versions, workspaces, where settings live, fixing dependencies, and global packages, in that order. You can go straight to the chapter you need. Part 3 collects how to move from npm and how to use pnpm in GitHub Actions and Docker.
