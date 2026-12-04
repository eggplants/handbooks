# Shims: use tools from editors and scripts

Have you ever had an editor extension fail to find `node`? It works in the terminal, but only the linter launched from the editor says "there is no `node`". The editor does not read your shell's config files, so it does not know about the `PATH` that activation added.

Shims are the mechanism for this situation.

## What a shim is

Each time mise installs a tool, it creates files in `~/.local/share/mise/shims` that have the same names as the commands the tool provides.

```console
$ ls ~/.local/share/mise/shims
corepack
jq
just
node
npm
npx
prettier
rg
$ readlink ~/.local/share/mise/shims/node
/home/alice/.local/bin/mise
```

Every shim is a symbolic link to the `mise` executable. When `mise` is called under the name `node`, it reads the config of the current directory, decides which version to use, sets the variables from `[env]`, and then runs the real `node`.

Shims are created per command, not per version. Which version runs is decided each time the shim is called.

## Putting the shim directory on `PATH`

To use shims, put this directory near the front of `PATH`. If you add `--shims` to `mise activate`, it prints the line to do that.

```console
$ mise activate bash --shims
export PATH="/home/alice/.local/share/mise/shims:$PATH"
```

With this added to `PATH`, call `node` as you move between directories. Activation is not on.

```console
$ cd ~/src/hello && node --version
v24.22.3
$ cd ~/src/api && node --version
v22.23.5
$ cd ~ && node --version
v26.13.1
```

Even without a prompt hook, the version that matches the config of the place where the shim was called is the one that runs.

## Where to write it

Editors and GUI applications usually inherit their environment from the login shell's config (`~/.bash_profile`, `~/.zprofile`). A common combination, therefore, is to write the shims in the login shell's config and the activation in the interactive shell's config.

```sh
# write this in ~/.bash_profile
eval "$(mise activate bash --shims)"
```

```sh
# write this in ~/.bashrc
eval "$(mise activate bash)"
```

For zsh, write the same lines in `~/.zprofile` and `~/.zshrc`. `[bootstrap.mise_shell_activate]`, covered in [`mise bootstrap`: declare and apply](../bootstrap/apply.md), writes both of them for you.

After you change the login shell's config, restart the editor. Depending on the desktop environment, you may need to log in again.

## How shims differ from activation

A shim cannot do everything that activation does.

**A shim does not change the shell's own environment variables.** The variables from `[env]` are passed to the program that the shim launches, but you cannot see them by running `echo` in the shell.

```console
$ cd ~/src/hello
$ echo "NODE_ENV=[$NODE_ENV]"
NODE_ENV=[]
$ node -p process.env.NODE_ENV
development
```

**`which` returns the path of the shim.** To find the location of the real executable, use `mise which`.

```console
$ which node
/home/alice/.local/share/mise/shims/node
$ mise which node
/home/alice/.local/share/mise/installs/node/24/bin/node
```

Also, each time a shim is called, mise reads the config before it starts the real executable. In an activated shell, the real executable is started directly. It works best to divide the roles: use activation in interactive shells, and set up shims for programs that do not read your shell config.

## Rebuilding shims

mise updates the shims each time a tool is installed or uninstalled. An executable that appeared without going through mise, such as a command installed with `npm install -g`, has no shim. In that case, run `mise reshim`, and the shims are rebuilt to match the executables that the installed tools have.
