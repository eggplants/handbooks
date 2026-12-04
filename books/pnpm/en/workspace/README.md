# Workspaces

If you develop a library and the apps that use it in one repository, publishing the library every time you fix it and then updating the apps becomes a chore. A workspace is a mechanism that installs several projects in one repository together, lets them depend on each other, and runs scripts across all of them.

This chapter uses the repository of an organization called `acme` as its example. It has two libraries under `packages` and two apps under `apps`.

```text
acme
├── package.json
├── pnpm-workspace.yaml
├── packages
│   ├── greet      @acme/greet
│   └── logger     @acme/logger
└── apps
    ├── cli        @acme/cli (uses @acme/greet and @acme/logger)
    └── web        @acme/web (uses @acme/greet)
```

Put `pnpm-workspace.yaml` at the root of the workspace and list the project directories as patterns under `packages`.

```yaml
packages:
  - packages/*
  - apps/*
```

![apps/cli and apps/web use packages/greet and packages/logger through symlinks, without going through the registry](../images/workspace.svg)

In a workspace, running `pnpm install` in the directory of any project installs the dependencies of all projects together. There is a single lockfile at the root, and the dependencies of every project are recorded there. External dependencies share the virtual store at the root's `node_modules/.pnpm`, and the packages inside the workspace are connected by symlinks.

```console
$ pnpm list -r --depth 0
Legend: production dependency, optional only, dev only

@acme/cli@1.0.0 /home/alice/acme/apps/cli
│
│   dependencies:
├── @acme/greet@link:../../packages/greet
├── @acme/logger@link:../../packages/logger
└── debug@4.4.3

@acme/web@1.0.0 /home/alice/acme/apps/web
│
│   dependencies:
├── @acme/greet@link:../../packages/greet
└── debug@4.4.3

5 packages in 5 projects
```

The root `package.json` also counts as one of the workspace's projects (the remaining one of the `5 projects`). The root often holds the development tools used across the whole repository and scripts that work on all projects. The root of the example `acme` has a script that builds every project.

```json
{
  "name": "acme",
  "private": true,
  "scripts": {
    "build": "pnpm -r build"
  }
}
```

pnpm settings are also written in the root `pnpm-workspace.yaml`, next to `packages`. When you move from an npm or Yarn workspace, if the root `package.json` has a `workspaces` field, the first `pnpm install` creates `pnpm-workspace.yaml` with the same patterns.
