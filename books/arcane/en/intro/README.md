# What Arcane is

With one Docker host, `docker ps` tells you what is going on. Once there are two or three, the only way to learn which Compose file runs on which host and which images are stale is to connect to each host over SSH and look.

Arcane is a server that manages Docker containers, images, volumes, networks, and Compose projects from a web interface and an API. You set up one managing server (the manager) and connect the Docker hosts it manages. The author is Kyle Mendell, and it is developed at [getarcaneapp/arcane](https://github.com/getarcaneapp/arcane). The backend is written in Go and the interface in SvelteKit (Svelte 5), and the interface is built into the manager's executable. The license is BSD 3-Clause.

## Three components

Arcane has three components.

- **Manager**: the server that provides the interface and the API. The executable is named `arcane`, and the container image is `ghcr.io/getarcaneapp/manager`. It also connects to the Docker of its own host.
- **Agent**: a small process that runs on a Docker host other than the manager's. The executable is `arcane-agent`, and the image is `ghcr.io/getarcaneapp/agent`.
- **CLI**: a command-line client that calls the manager's API. The executable is named `arcane-cli`, and it is distributed separately from the manager.

![The browser and the CLI connect to the manager, which manages its own Docker host and another host that runs an agent](../images/architecture.svg)

In the interface, an "agent" stands for one managed Docker host. The host where the manager runs also counts as one of the agents, with the ID `0`. To add another host, run `arcane-agent` (the agent process) on it and connect it to the manager.

The connection goes from the agent to the manager. The agent connects to the manager's URL, so you do not need to open a port for incoming traffic on the host that runs the agent. [Manage other hosts](../agents/README.md) covers the details.

## The Docker socket and what Arcane supports

The manager creates containers through the Docker socket of its own host. On a remote host, the agent uses that host's Docker socket. Anyone who can reach the socket has the same power as an administrator of that host, so the manager's login and permission settings decide the safety of the whole Docker host. [Users and permissions](../access/README.md) explains users and roles.

Besides Docker, Arcane supports Podman and Docker Swarm. This book covers managing Docker containers and does not cover the Podman or Swarm screens.

The interface supports several languages, including Japanese, and picks the display language from the browser's language setting. In the Japanese display, some labels are translated into Japanese and others remain in English.
