# Basic usage

Three commands cover most of your day-to-day work with mise: `mise use` adds tools, `mise set` adds environment variables, and `mise run` runs tasks. All three read and write the project's `mise.toml`.

![mise use, mise set, and mise run read and write the three sections of mise.toml](../images/three-commands.svg)

In this chapter, you build a small Node.js project at `~/src/hello` and try the three commands in turn. At the end, you integrate `mise` with your shell so that tools and environment variables switch just by changing directories.

`mise use` and `mise set` are commands that rewrite a config file, and editing `mise.toml` directly in an editor gives the same result. Until you are used to it, use the commands and check what they wrote with `cat`. This chapter does the same.
