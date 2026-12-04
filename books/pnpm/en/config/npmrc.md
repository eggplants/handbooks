# `.npmrc`: registries and authentication

You want to install your company's internal packages from a registry other than the npm registry. To fetch only the packages in the `@acme` scope from `https://npm.example.com/`, write the following in `.npmrc`. This line is written the same way as in npm, and pnpm 12 also reads it from the project's `.npmrc`.

```ini
@acme:registry=https://npm.example.com/
```

To replace the default registry entirely, write `registry=https://npm.example.com/`.

## Keep tokens outside the repository

Do not write registry tokens in the project's `.npmrc`. Even if you write one in the project's `.npmrc` using an environment variable, pnpm does not expand it; it prints a warning and ignores the line.

```console
$ pnpm install
[WARN] Ignored project-level auth setting "//npm.example.com/:_authToken": environment variables are not expanded in repository-controlled registry credentials. See https://pnpm.io/npmrc
```

A project's `.npmrc` is distributed together with the repository, so a malicious repository could write the URL of its own registry in `.npmrc` and get CI's token sent to it. To prevent that, pnpm does not expand environment variables in authentication settings that come from a repository.

Put the token in one of the following.

| Where | How to write it |
|---|---|
| `pnpm login` | Logs in interactively and saves the token in `~/.config/pnpm/auth.ini` |
| `~/.npmrc` | `//npm.example.com/:_authToken=${NPM_TOKEN}`. It is the user's file, so environment variables are expanded |
| `pnpm config set` | Writes to `auth.ini` with `pnpm config set //npm.example.com/:_authToken "$NPM_TOKEN"` |
| Environment variable | `env "pnpm_config_//npm.example.com/:_authToken=$NPM_TOKEN" pnpm install` |

Authentication settings are looked up in the order of the project's `.npmrc`, `~/.config/pnpm/auth.ini`, and `~/.npmrc`, and the earlier one wins. A token you wrote in `~/.npmrc` for npm can be used by pnpm as it is.

## In GitHub Actions

If you pass `registry-url` to `actions/setup-node` in GitHub Actions, it writes the user's `.npmrc` and uses the value of `NODE_AUTH_TOKEN` as the token. pnpm reads that file, so it works with the same configuration as npm.

```yaml
- uses: actions/setup-node@v7
  with:
    node-version: 24
    registry-url: https://npm.example.com/
- run: pnpm install --frozen-lockfile
  env:
    NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

## `registries` in `pnpm-workspace.yaml`

In pnpm 12, you can also write the routing to registries in `registries` in `pnpm-workspace.yaml`. Here the URL is the key, and you list the scopes to route to that registry.

```yaml
registries:
  https://npm.example.com/:
    scopes: ["@acme"]
```

`pnpm-workspace.yaml` is a file you commit, so you cannot write a token in `registries`. Trying to do so causes an error.
