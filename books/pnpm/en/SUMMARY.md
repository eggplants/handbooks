# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What `pnpm` is](intro/what.md)
  - [System requirements](intro/requirements.md)
  - [Installing `pnpm`](intro/install.md)
- [Basic usage](basics/README.md)
  - [`pnpm add`: add a dependency](basics/add.md)
  - [`pnpm install`: install from the lockfile](basics/install.md)
  - [`pnpm run`: run a script](basics/run.md)

## Part 2: Using pnpm

- [The shape of `node_modules`](node-modules/README.md)
  - [The store and hard links](node-modules/store.md)
  - [Undeclared dependencies cannot be imported](node-modules/strict.md)
  - [`nodeLinker`: use the same flat layout as `npm`](node-modules/hoisted.md)
- [Adding, updating, and removing dependencies](deps/README.md)
  - [Version specifiers and package sources](deps/specs.md)
  - [`pnpm update`: update dependencies](deps/update.md)
  - [`pnpm remove`: remove a dependency](deps/remove.md)
  - [Reading `pnpm-lock.yaml`](deps/lockfile.md)
- [Inspecting dependencies](inspect/README.md)
  - [`pnpm list` / `pnpm why`: see what is installed and why](inspect/list.md)
  - [`pnpm outdated`: find dependencies with newer versions](inspect/outdated.md)
  - [`pnpm audit`: find vulnerable dependencies](inspect/audit.md)
- [Running scripts and commands](run/README.md)
  - [`pnpm exec`: run a dependency's command](run/exec.md)
  - [`pnx`: run a package once without installing it](run/pnx.md)
  - [Lifecycle scripts](run/lifecycle.md)
- [Protecting yourself from dependencies](security/README.md)
  - [`allowBuilds`: allow a dependency's build scripts](security/builds.md)
  - [`minimumReleaseAge`: avoid freshly published versions](security/release-age.md)
  - [`trustPolicy`: reject versions whose trust has dropped](security/trust.md)
- [Pinning the versions of `pnpm` and Node.js](versions/README.md)
  - [`devEngines.packageManager`: pin the `pnpm` version](versions/package-manager.md)
  - [`devEngines.runtime`: pin the Node.js version](versions/runtime.md)
- [Workspaces](workspace/README.md)
  - [`workspace:`: depend on a workspace package](workspace/protocol.md)
  - [`--filter` / `-r`: select the target projects](workspace/filter.md)
  - [`catalog:`: set versions in one place](workspace/catalogs.md)
  - [`pnpm deploy`: extract a single project](workspace/deploy.md)
- [Where settings live](config/README.md)
  - [`pnpm config`: read and write settings](config/command.md)
  - [`.npmrc`: registries and authentication](config/npmrc.md)
- [Fixing dependencies](fix/README.md)
  - [`overrides`: replace a dependency's version](fix/overrides.md)
  - [`pnpm patch`: patch a dependency](fix/patch.md)
  - [`packageExtensions`: fill in a dependency's `package.json`](fix/package-extensions.md)
- [Global packages](global.md)

## Part 3: Recipes

- [Moving from `npm`](recipes/from-npm.md)
- [Using `pnpm` in GitHub Actions](recipes/github-actions.md)
- [Building a Docker image](recipes/docker.md)

## Appendix

- [Settings reference](appendix/settings.md)
- [Environment variables reference](appendix/env.md)
