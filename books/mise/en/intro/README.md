# Overview

The number of features in mise can be bewildering at first. You hear that it is a version manager and start reading, and then environment variables come up, then a task runner, and finally dotfiles and package management.

These are not unrelated features bolted together. They all do the same thing: bring your machine into line with the state you wrote in a config file. mise installs the versions you wrote in `[tools]` and puts them on `PATH`, sets the variables you wrote in `[env]`, and runs the commands you wrote in `[tasks]` in that environment. `[dotfiles]` and `[bootstrap]` extend the target from a single project to the whole machine.

![What each of the five sections of mise.toml sets up, for the project and for the machine](../images/sections.svg)

You start running commands in the next chapter, [Basic usage](../basics/README.md). Before that, this chapter explains what kind of tool mise is and installs it on your machine.
