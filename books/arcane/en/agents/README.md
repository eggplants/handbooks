# Manage other hosts

In Arcane on docker01, you also want to see the containers on a second host, docker02. You could install Arcane on docker02 as well and switch between separate screens, but putting everything on one screen makes later work easier. On docker02 you place a small program called an "agent".

## The agent connects by itself

The agent runs with access to docker02's Docker socket and connects, by itself, to the manager on docker01. You do not need to open a port for incoming connections on docker02. Operations from the manager's screen travel through this connection to docker02's Docker.

![The manager issues an enrollment token that contains its URL, a person hands it to the agent on docker02, and the agent connects by itself to that URL](../images/agents-enroll.svg)

To register an agent, you use an "enrollment token" issued by the manager. The token contains the manager's URL. The agent is given only the token and connects to that URL.

## Create an enrollment token

Open "Agents" in the sidebar and press "Add Agent" at the upper right. Enter a name (here, `docker02`).

![The screen for creating a new agent. docker02 is entered in the name field](../images/screen-agent-add.png)

Press "Generate Agent Configuration", and the token, a `docker run` command, and a Compose file appear.

![The screen after the agent was created successfully. The enrollment token and templates for docker run and Compose appear](../images/screen-agent-config.png)

The screen says "This single-use token is bound to this agent. Save it now. It won't be shown again." Copy the Compose file and save it as `~/agent/compose.yaml` on docker02. The same content was also kept on docker01 as `~/agent-compose.yaml` (a later example uses it to inspect the token). In this book, the `latest` in the image that the screen produced was changed to `v3.2.1`, to match the versions, in the same way that the manager is pinned to `v3.2.1`. One more line, `ARCANE_ANALYTICS_ENABLED=false`, was added. The agent, like the manager, sends usage statistics (analytics), and this line stops that ([Connections Arcane makes on its own](../ops/privacy.md)).

```yaml
services:
  arcane-agent:
    image: ghcr.io/getarcaneapp/agent:v3.2.1
    container_name: arcane-agent
    restart: unless-stopped
    environment:
      - ARCANE_AGENT=true
      - ARCANE_AGENT_TRANSPORT=auto
      - ARCANE_ANALYTICS_ENABLED=false
      - ARCANE_AGENT_TOKEN=arc_etkn_(token shown on screen)
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - arcane-data:/app/data

volumes:
  arcane-data:
```

The part of the token between `arc_etkn_` and `.` is the manager's URL in base64. You can see where the token points by decoding it.

```console
$ t=$(grep -o 'arc_etkn_[^.]*' ~/agent-compose.yaml | cut -d_ -f3); echo "$t==" | base64 -d 2>&1
http://localhost:3552
```

The manager's `ARCANE_APP_URL` had been left at `http://localhost:3552`, so this token's destination is also `localhost`.

## Start the agent and fix the connection URL

On docker02, start the saved Compose file.

```console
$ cd ~/agent
$ docker compose up -d
 Volume agent_arcane-data Creating
 Network agent_default Creating
 Volume agent_arcane-data Created
 Network agent_default Created
 Container arcane-agent Creating
 Container arcane-agent Created
 Container arcane-agent Starting
 Container arcane-agent Started
$ docker logs arcane-agent 2>&1 | grep -m1 'enrollment failed'
Dec 09 23:46:33.088 WRN Agent enrollment failed; retrying error="enrollment request failed: Post \"http://localhost:3552/api/agents/enroll\": dial tcp [::1]:3552: connect: connection refused" retryIn=4.483191053s
```

The agent tries to connect to the URL in the token, which means it calls `localhost:3552` of the agent's own container. Nothing is there, so the connection is refused, and the agent retries every few seconds. The manager's container runs on docker01, and `localhost` as seen from the agent points to the agent itself, not to docker01.

To fix this, set the manager's `ARCANE_APP_URL` to a URL that docker02 can reach. Here it is docker01's address.

```console
$ cd ~/arcane
$ sed -i 's|ARCANE_APP_URL=.*|ARCANE_APP_URL=http://10.89.77.2:3552|' compose.yaml
$ docker compose up -d
 Container arcane Recreate
 Container arcane Recreated
 Container arcane Starting
 Container arcane Started
```

A token that was already issued still contains the old URL. Issue a new token. On screen, press "Generate Enrollment Token" in the agent's details. This invalidates the agent's unused tokens. When the agent registers with this token, a new API key is issued. According to the source, a connected agent is disconnected. At the time of this experiment no agent was connected, so this was not tested.

```console
$ t=$(grep -o 'arc_etkn_[^.]*' ~/agent-compose.yaml | cut -d_ -f3); echo "$t==" | base64 -d
http://10.89.77.2:3552
```

The token's destination is now a URL that docker02 can reach. Rewrite `ARCANE_AGENT_TOKEN` in docker02's `~/agent/compose.yaml` with the new token and recreate the agent. From here on, the operations are on docker02.

```console
$ docker compose up -d
 Container arcane-agent Recreate
 Container arcane-agent Recreated
 Container arcane-agent Starting
 Container arcane-agent Started
$ docker logs arcane-agent 2>&1 | grep -m1 'tunnel connected'
Dec 09 23:46:50.921 INF Agent tunnel connected to manager transport=grpc managerAddr=10.89.77.2:3552 environmentId=955bd902-65f3-4ec5-b656-42a7f790e624 sessionId=171508c6-4098-42b4-ad8a-552c15eac53e
$ arcane-cli agents list

┌──────────────────────────────────────┬──────────┬────────────────────────┬────────┬─────────┐
│ ID                                   │ NAME     │ API URL                │ STATUS │ ENABLED │
├──────────────────────────────────────┼──────────┼────────────────────────┼────────┼─────────┤
│ 0                                    │ docker01 │ http://10.89.77.2:3552 │ online │ true    │
│ 955bd902-65f3-4ec5-b656-42a7f790e624 │ docker02 │ agent://docker02       │ online │ true    │
└──────────────────────────────────────┴──────────┴────────────────────────┴────────┴─────────┘

  Showing: 2/2 agents
```

`transport=grpc` in the log is the connection method. `ARCANE_AGENT_TRANSPORT=auto` connects over gRPC and switches to WebSocket if that does not get through (see the appendix). In this environment gRPC connected, so the switch was not tested.

![The list of agents. docker01 is Local and docker02 is gRPC; both are Online and v3.2.1](../images/screen-agents.png)

## The "Agent" column appears in the lists

Once you add a host, the lists of containers, images, volumes, and projects gain an "Agent" column. The column shows which host each row belongs to. The "Agent" filter above the table narrows the list by host.

![The Containers list. The containers of docker01 and docker02 are in one table, and the Agent column shows which host each belongs to](../images/screen-containers-agents.png)

To point at a specific host in the CLI, pass the agent's ID to `--agent`. docker01 is `0`, and the other hosts are the UUIDs shown by `arcane-cli agents list`. You cannot specify one by name.

## Use one token for many hosts

The first token you created can be used only once. When you have many hosts, create a token with a usage limit in the "Enrollment Tokens" tab of the "Agents" screen.

![The Enrollment Tokens tab. The token for docker02 shows usage 1/1 and has been used up](../images/screen-agent-tokens.png)

A token created with "Create Enrollment Token", where you set a name and a usage count, can be used by the agents of several hosts. On its first connection, an agent registers itself with the manager as a new agent. The name becomes the host's hostname. If you omit the usage count, there is no limit. Two hosts with the same hostname are still registered as separate agents, and their names overlap. This section was confirmed with the screen's items and the source. It was not tested with several hosts.
