# Inspect and connect networks and ports

You tried to run a new container with `-p 8081:80` and were refused with "port is already allocated". Which container is using port 8081? With two hosts, you type `docker ps` on each one in turn. Arcane's Networks has a screen that shows the ports and networks of all hosts in one place.

## Ports: the list of published ports

Open "Ports" under Networks in the sidebar, and the ports published by the containers on all hosts are in one table.

![The Ports list. The host port, container port, container name, and status are listed](../images/screen-ports.png)

Sort by the "Host Port" column, and you can see right away which container holds port 8081. On this screen it is `shop-web-1` (docker01). Here is how to read the table.

- "Agent": the host where the container runs. Because the hosts differ, the same number can appear twice, as with port 8200, which `notes-web-1` on docker01 and on docker02 each use separately
- "Host IP": the IP address it listens on. `0.0.0.0` (IPv4) and `::` (IPv6) are separate rows. That is why one port appears in two rows
- "Status": whether the port is "Published" on the host or only "Exposed" inside the container. A port for which `compose.yaml` has only `expose` shows "Not published" on the host side and counts as exposed. Port 6379 of `shop-cache-1` is an example

## Topology: see the connections as a diagram

"Topology" draws the connections between networks and containers as a diagram. The blue nodes on the left are networks, and the green nodes on the right are the containers connected to those networks. A container's node shows its status and IP address.

![The network topology. For each network, the connected containers are listed](../images/screen-topology.png)

"Default networks" at the upper right switches the display of `bridge`, `host`, and `none`. The diagram shows two `notes_default` networks because it captures the middle of the Part 3 experiments, when docker01 and docker02 each had a network with that name. Click a node to see its details.

## Create a network and connect containers

Connect two containers, `na` and `nb`, started with `docker run`, through a dedicated network, `backnet`. You choose the host with the CLI's `--agent`.

```console
$ docker exec na ping -c 1 -W 2 nb
ping: bad address 'nb'
$ arcane-cli networks create --name backnet --agent 0

  ✓ Network backnet created successfully
  ID                 142f1999de87c0e3c7651e27e5b99a02e3ea7bbdbfd908cb3c638613b38c1fe6
$ arcane-cli networks connect backnet na --agent 0

  ✓ Container na connected to network backnet
$ arcane-cli networks connect backnet nb --agent 0

  ✓ Container nb connected to network backnet
$ docker exec na ping -c 1 -W 2 nb
PING nb (172.21.0.3): 56 data bytes
64 bytes from 172.21.0.3: seq=0 ttl=64 time=0.053 ms

--- nb ping statistics ---
1 packets transmitted, 1 packets received, 0% packet loss
round-trip min/avg/max = 0.053/0.053/0.053 ms
```

Before connecting, the name `nb` could not be resolved. Docker's default `bridge` has no mechanism to resolve container names. After you connect the containers to `backnet`, the names work. If you disconnect a container from the network, resolution fails again.

```console
$ arcane-cli networks disconnect backnet nb --agent 0

  ✓ Container nb disconnected from network backnet
$ docker exec na ping -c 1 -W 2 nb
ping: bad address 'nb'
$ arcane-cli networks get backnet --agent 0

  Network Details
  ID                 142f1999de87c0e3c7651e27e5b99a02e3ea7bbdbfd908cb3c638613b38c1fe6
  Name               backnet
  Driver             bridge
  Scope              local
  Created            2026-12-09 23:48
  Internal           false
  Attachable         false
  Ingress            false
  Containers         1
```

After the disconnect, `networks get` shows `Containers` as 1, and the only container still connected to `backnet` is `na`.

`networks create` takes the flags `--driver`, `--subnet`, `--gateway`, `--ip-range`, `--internal` (a network with no outside connection), `--ipv6`, `--attachable`, `--label`, and `--opt`. Only `--name` was run here. The steps for creating one on screen were not tested.

The networks of a project's containers are set by `networks` in `compose.yaml`. The operations here are for containers outside Compose, such as containers started with `docker run`.
