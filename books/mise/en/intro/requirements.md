# Requirements

mise is a single executable and needs no runtime. Depending on what you ask it to do, however, other commands are required.

## OS and CPU

The official releases include executables for the following combinations.

| OS | CPU |
|---|---|
| Linux | x64, arm64, armv7 |
| macOS | x64, arm64 |
| Windows | x64, arm64 |

For Linux there are two kinds: one dynamically linked against glibc and one statically linked against musl. The glibc build requires glibc 2.18 or later; on musl-based systems such as Alpine Linux, or on systems with an older glibc, use the musl build.

The examples in this book were run on Linux (x64). The same commands work on macOS. Windows differs in where config files and data live and in how you integrate mise with the shell.

## Shells

Shell integration (`mise activate`) supports bash, zsh, fish, PowerShell, Nushell, Xonsh, and Elvish. Integration is optional: `mise exec` and `mise run` work from any shell. The examples in this book were run in bash.

## Other commands you need

| What you do | What you need | Why |
|---|---|---|
| Install with the install script | `curl` or `wget`, `tar`, and `sha256sum` or `shasum` | It downloads the executable, verifies its checksum, and extracts it |
| Run a tool installed with `npm:` | Node.js | The installer built into mise does the installation, but running the installed tool requires Node.js. A Node.js installed by mise is fine |
| Install a tool with `cargo:` | Rust | It builds the tool from source |
| Track or share dotfiles history | Git | The history is stored as a Git repository, and changes are exchanged with the remote through Git too |
| Clone repositories with `[bootstrap.repos]` | Git | It calls `git clone` |
| Install packages with `[bootstrap.packages]` | A package manager such as `apt` or Homebrew, and in most cases `sudo` | mise builds the package manager's command and runs it |

Language runtimes such as `node` and `python` are usually installed by downloading and extracting a prebuilt executable. You do not need to set up a compiler.
