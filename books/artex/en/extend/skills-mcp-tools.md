# Skills, MCP, and Tools: add tools

A trial run of a custom tool was given `acme-shop; id` as an argument. The value was meant to slip a second command, `id`, into the command line, but the output was the single line `host=acme-shop; id`, and `id` did not run. ARTEX wraps an argument's value in single quotes before it embeds the value in the command.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"command","exec":{"command":"printf \"host=%s\\n\" {host}","timeout_ms":5000},"params":{"host":"acme-shop; id"}}'
{"is_error":false,"output":"host=acme-shop; id\n"}
```

There are three ways to give an agent a new tool: Tools, MCP servers, and skills. All three can be added from the screen, and for each one you choose which agents see it.

## Three places to put them

| Place | What it hands over | Good for |
|---|---|---|
| Tools | The tools ARTEX has, and custom tools that you make yourself | Having a local command or an HTTP API called as one tool |
| MCP | Tools that an external MCP server has | Using a service that is already offered over MCP |
| Skills | Written procedures (`SKILL.md` and attached files) | Having the agent read a long procedure, or know-how about when to use what, only when it is needed |

What each agent sees is decided per agent. In the "MCP", "Skill", and "Tools" tabs of [Agents: tune prompts and tools](agents.md), you choose an agent and decide what to show to it. On the pages described here, you choose a tool and decide which agents to show it to. Both edit the same binding, from opposite sides.

## Tools: look at the built-in tools

The sidebar's "Tools" has two tabs. "System tools" holds the tools that ARTEX has, and there are 51 of them. "Custom tools" holds the ones you added yourself, and it is empty at first.

![The Tools page. In the System tools tab, cards such as add_company_scope, add_hint, and add_intent line up, and each shows a System badge, the number of calls, a Chinese description, and the names of the agents it is tied to](../images/screen-tools.png)

A card shows the tool's name, the number of calls, the beginning of the description, and the agents the tool is tied to. The description is the sentence handed to the model, so it is in Chinese. Press a card, and the editing sheet opens.

| Field | Meaning |
|---|---|
| Tool description | The description handed to the model. It can be rewritten |
| Parameters | The list of arguments. The name, the type, and whether it is required are read-only, and only the description and the default value can be rewritten |
| Agent binding | The agents to hand this tool to. Only the ones you check receive it |
| Enabled | If turned off, the tool is not handed over even when it is tied to an agent |

Press "Restore default", and the description and the default values return to the values in the code. For a tool that relies on traffic recording, the sheet shows a notice. You cannot tie such a tool to an agent and enable it until you turn on traffic recording in "System settings".

## Create a custom tool

You create one with "Create custom tool" at the top right of the "Custom tools" tab. There are four kinds.

| Kind | Contents | Good for |
|---|---|---|
| `shell` | A declaration of the bash environment. You write only a name and a description | Telling the model that tools it already knows how to use, such as nmap, sqlmap, and ffuf, can be called from bash |
| `command` | A template of a shell command. Values go in at the places marked `{argument_name}` | Running a fixed command repeatedly, changing only the arguments |
| `script` | The body of a Python program. Arguments arrive as JSON on standard input, or in an environment variable named `TOOL_ARGUMENT_NAME` | Processing that is hard to write as a command |
| `http` | An HTTP request. `{argument_name}` can be written anywhere in the URL, the headers, and the body | Calling an in-house API |

A `shell` tool only adds its name and description to the description of the Bash tool, and it has no body to execute. An `http` tool requires a JSON schema for its arguments, and it is refused unless `properties` contains at least one argument. A `script` tool runs on the Python interpreter that you set in [System settings: global defaults](../system/settings.md). Its arguments arrive in both ways: as JSON on standard input, and in an environment variable made of `TOOL_` followed by the argument name in uppercase (`TOOL_HOST` for `host`).

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"script","exec":{"code":"import json,sys,os\nargs=json.load(sys.stdin)\nprint(\"host=\"+args.get(\"host\",\"\"), os.environ.get(\"TOOL_HOST\"))","timeout_ms":5000},"params":{"host":"acme-shop"}}'
{"is_error":false,"output":"host=acme-shop acme-shop\n"}
```

The common fields are the key (an identifier such as `nmap_scan`; it starts with a lowercase letter and uses only lowercase letters, digits, and underscores), the description, the agents to tie it to, whether it is enabled, the schema of the arguments, and `deferred`. Turn `deferred` on only when there are many tools that are rarely used. The schema is then kept out of the prompt, and the agent searches for it when it needs it. "Run test" in the sheet runs the current contents of the form once, without saving.

### An argument is quoted before it is embedded

At a place where a `command` template has `{host}`, the value goes in wrapped in single quotes. A `'` inside the value is rewritten to `'\''`. As in the example at the beginning, a value that contains `;` or `$(…)` is not interpreted as a command either. This is a safeguard so that an argument the model made cannot become a command separator as it is.

The safeguard works only when you do not write quotation marks on the template side. The example shown with the "Command template" heading on the screen, `nmap -p '{ports}' '{target}'`, surrounds the placeholders with quotation marks, but with the same form the quotation marks cancel out the ones ARTEX adds, and the value comes out of the quotation marks. The `{host}` in the command at the beginning was changed to `'{host}'`, and the same kind of argument was tried.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"command","exec":{"command":"printf \"host=%s\\n\" '"'"'{host}'"'"'","timeout_ms":5000},"params":{"host":"acme-shop; echo INJECTED"}}'
{"is_error":false,"output":"host=acme-shop\nINJECTED\n"}
```

`; echo INJECTED` ran as a command, and `INJECTED` appeared. If the template has no quotation marks, the same argument stays a one-line string, `host=acme-shop; echo INJECTED`. For a tool whose arguments the model builds, write the placeholders bare.

### Create, test, delete

With the API, you create a tool with `POST /api/tools/custom`. In `agents`, list the keys of the agents to hand it to.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom \
    -d '{"key":"lab_head","description":"Fetch the response headers of one URL in the lab network.","schema":{"type":"object","properties":{"url":{"type":"string","description":"URL to request with HEAD"}},"required":["url"]},"agents":["worker"],"enabled":true,"kind":"command","exec":{"command":"curl -sI --max-time 10 {url}","timeout_ms":15000}}'
{"key":"lab_head"}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/tools \
    | jq -c '.tools[] | select(.key=="lab_head") | {key,system,kind,enabled,agents,calls}'
{"key":"lab_head","system":false,"kind":"command","enabled":true,"agents":["worker"],"calls":0}
```

If you pass `kind`, `exec`, and `params` to `POST /api/tools/custom/test`, you can run a definition that has not been saved, just once. The response is the output and whether it is an error.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"command","exec":{"command":"curl -sI --max-time 10 {url}","timeout_ms":15000},"params":{"url":"http://acme-shop:8080/"}}' \
    | jq -c '{is_error, output:(.output|split("\n")[0:2])}'
{"is_error":false,"output":["HTTP/1.0 200 OK\r","Server: BaseHTTP/0.6 Python/3.12.16\r"]}
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/tools/custom/lab_head
{"deleted":"lab_head"}
```

A trial run executes inside the container that runs ARTEX. The working directory was `/app/data`, and the user it ran as was `root` (confirmed by trying `pwd; id -un`).

Input mistakes are refused at save time.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom \
    -d '{"key":"Bad-Key","description":"x","kind":"command","exec":{"command":"id"}}'
{"error":"key must start with a lowercase letter and may contain only lowercase letters, digits, and underscores"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom \
    -d '{"key":"add_hint","description":"x","kind":"command","exec":{"command":"id"}}'
{"error":"This key already exists (built-in or custom tool)"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom \
    -d '{"key":"lab_api","description":"x","kind":"http","exec":{"method":"GET","url":"http://acme-shop:8080/"}}'
{"error":"The http tool requires a parameter JSON Schema (it cannot be empty)"}
```

A key identical to a built-in tool's cannot be used.

The agent side has tools for making tools, too. `auto` has six tied to it: `create_custom_tool`, `update_custom_tool`, `create_mcp`, `update_mcp`, `create_skill`, and `update_skill_file`.

## MCP: connect an external server

The sidebar's "MCP" lists the registered MCP servers as cards. Two come built in from the start. Both are disabled.

![The MCP page. At the left end is the Add MCP card, and to its right are the ScopeSentry (HTTP) and browser (STDIO) cards, each with an enable switch, a delete button, and a row of Exposure scope checkboxes](../images/screen-mcp.png)

| Name | Transport | Contents |
|---|---|---|
| `ScopeSentry` | HTTP | The MCP server of ScopeSentry (a platform for collecting assets). The URL is empty, and you enter it yourself before use |
| `browser` | STDIO | `npx @playwright/mcp --headless`. It turns browser operations into tools. While "Traffic Capture" is on, ARTEX adds `--proxy-server http://127.0.0.1:8788` and the environment variable `NODE_EXTRA_CA_CERTS` (so that the browser trusts the recording proxy's CA certificate), and removes them when it is off. The default is off |

The "Exposure scope" under a card is the choice of agents to show it to. The server's tools are handed to the agents that you check. In that list the agents' names appear as stored, in Chinese (`执行` for the worker, for example) and in Korean (`보고서 작성` for the reporter), not as the English names on the Agents page.

The image used for this book's verification has neither `node` nor `npx`. As written in [Installing ARTEX](../intro/install.md), that is because the build from source left out Node.js and Playwright. When `browser` was enabled and refreshed, this response came back.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/mcp/2/refresh -d '{}'
{"error":"도구 발견에 실패했습니다: exec: \"npx\": executable file not found in $PATH"}
```

The Korean opening phrase means "tool discovery failed". The stdio transport runs the command as it is, inside ARTEX's server, so put the commands you want to use into the image. The official `Dockerfile` installs Node.js and Playwright.

### Add a server

Press "Add MCP", and the "Add MCP server" sheet opens.

| Field | Meaning |
|---|---|
| Transport | One of `stdio` (a local process), `http` (remote Streamable HTTP), and `sse` (the old style) |
| Name | The server's name. It becomes part of the tools' names |
| Command, Arguments | Only for stdio. Write the arguments separated by spaces |
| Remote URL | Only for http and sse |
| Skip TLS certificate verification | For a server that uses a self-signed certificate |
| Request headers | `KEY=VALUE`, one per line, such as `Authorization=Bearer xxx`. This is the heading for http and sse; for stdio, the same field is called "Environment variables" |
| Environment variables | `KEY=VALUE`, one per line. This is the heading for stdio; in the API, both are stored in `env` |

For the verification, a Python program of about twenty lines that speaks JSON-RPC over standard input and output was written. It has exactly one tool, `echo`, which returns the string it is given unchanged.

```python
import sys, json
def send(o):
    sys.stdout.write(json.dumps(o) + "\n"); sys.stdout.flush()
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    m = json.loads(line); method = m.get("method"); i = m.get("id")
    if method == "initialize":
        send({"jsonrpc":"2.0","id":i,"result":{"protocolVersion":m["params"].get("protocolVersion","2024-11-05"),"capabilities":{"tools":{}},"serverInfo":{"name":"echo-lab","version":"0.0.1"}}})
    elif method == "tools/list":
        send({"jsonrpc":"2.0","id":i,"result":{"tools":[{"name":"echo","description":"Return the given text unchanged.","inputSchema":{"type":"object","properties":{"text":{"type":"string"}},"required":["text"]}}]}})
    elif method == "tools/call":
        send({"jsonrpc":"2.0","id":i,"result":{"content":[{"type":"text","text":m["params"]["arguments"].get("text","")}]}})
    elif i is not None:
        send({"jsonrpc":"2.0","id":i,"error":{"code":-32601,"message":"method not found"}})
```

This was put into ARTEX's container as `echo_mcp.py`. With the API, you pass `args` as an array to `POST /api/mcp`. If you add the server in the enabled state, ARTEX looks for its tools on the spot and remembers the list.

```console
$ docker cp echo_mcp.py artex:/tmp/echo_mcp.py
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/mcp \
    -d '{"name":"echo-lab","transport":"stdio","command":"python3","args":["/tmp/echo_mcp.py"],"env":{},"enabled":true}'
{"id":3}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/mcp/3/tools
{"tools":[{"name":"mcp__echo-lab__echo","description":"Return the given text unchanged."}]}
```

The tool's name becomes `mcp__<server name>__<tool name>`, here `mcp__echo-lab__echo`.

You change which agents see a server with the per-agent exposure API. Pass `mcp` (an array of server numbers) and `skill` (an array of skill names) to `PUT /api/agents/{key}/visibility`. **This call replaces both entirely.** If you omit `skill`, that agent's skills become empty.

```console
$ curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/agents/worker/visibility -d '{"mcp":[3],"skill":["api-recon"]}'
{"ok":true}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/agents | jq -c '.agents[] | select(.key=="worker") | {key,mcp_count,skill_count,tool_count}'
{"key":"worker","mcp_count":1,"skill_count":1,"tool_count":12}
```

In the response of the list, `env` comes back with its values not hidden. For a server that has an API key in its environment variables, the key can be seen by anyone who can read this API.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/mcp | jq -c '.servers[] | select(.name=="env-test") | {id,env}'
{"id":4,"env":{"API_KEY":"abc-secret-123"}}
```

### How it looks to the agent

According to the source, an MCP tool is not put into the agent's first prompt together with its schema. Only the name appears in a "deferred tools" section, and the agent looks up the contents with a search tool before calling the tool. When a server cannot be connected, ARTEX's log says `连接失败` (Chinese for "connection failed"), and the run continues without that server.

If a skill points to a server with `mcps`, that server's tools stay locked until the skill is loaded, and loading the skill unlocks them. When a server is both shown directly and tied to a skill, the skill side takes priority. This part comes only from reading the source. It was not run with a real model.

## Skills: hand over a written procedure

The sidebar's "Skills" is the place where skills are kept. Following the specification of "agentskills.io", one skill is a folder centered on `SKILL.md`.

![The Skills page. At the left are the New skill and Upload archive buttons and the folders api-recon, playwright-cli, and scopesentry, and at the right are four numbers and sections for the call ranking, the recent calls, and the unused skills](../images/screen-skills.png)

Three come built in from the start.

| Skill | Contents | Visible to |
|---|---|---|
| `api-recon` | A procedure for working out an API from the front end, and helper scripts | `worker`, `auto`, `pentest` |
| `playwright-cli` | A procedure for operating a browser with `playwright-cli` | None |
| `scopesentry` | How to use ScopeSentry's MCP server | None |

The "Visible to" column above is the result of checking with `GET /api/agents/{key}/visibility`. Only `worker`, `auto`, and `pentest` have `api-recon`, and the other agents have nothing.

The four numbers at the top of the screen are the total number of skills, the total number of calls, the number of skills that have never been used, and "Unmatched calls". The last one is the number of skills that an agent called by name but that are not in the store. It is a clue for finding a mistaken name or a skill that was deleted.

### How an agent reads a skill

An agent is handed one tool, `Skill`. Its description lists the names of the visible skills and their `description`, one per line. A description that is too long is cut short, and when there are many skills, only the names are shown. When the agent calls the tool with a `name`, the contents of that skill's `SKILL.md` come back, and the agent follows them. That is why a `description` should say both what the skill does and when to use it.

### Create a skill

Press "New skill", and a sheet with three tabs, "Basic info", "Linked MCP", and "Visibility", opens.

| Field | Meaning |
|---|---|
| Name | 1 to 64 characters. It starts with a lowercase letter and is written with lowercase letters, digits, and hyphens. It cannot end with a hyphen or contain two hyphens in a row. Letters of other scripts, such as Chinese, are also accepted |
| Description | What the skill does and when to use it. Required |
| License, Compatibility | Optional. In Compatibility, write what is needed, such as `Requires sqlmap, python3` |
| Body | The body of the procedure. If empty, a skeleton is created automatically |
| Linked MCP | The MCP servers that are unlocked when this skill is loaded |
| Visibility | The agents that can see the skill |

You can also hand one over as a zip. Choose a zip that contains `SKILL.md` in "Upload archive". If a skill with the same name exists, it asks whether to overwrite it.

With the API, pass `name`, `description`, and `instructions` to `POST /api/skills`.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/skills \
    -d '{"name":"lab-notes","description":"Notes on how to read the lab target. Use when asked about acme-shop.","instructions":"# Lab notes\n\nThe target answers plain GET and HEAD requests only."}'
{"name":"lab-notes"}
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/skills | jq -c '.skills[] | select(.name=="lab-notes")'
{"name":"lab-notes","description":"Notes on how to read the lab target. Use when asked about acme-shop.","files":["SKILL.md"],"calls":0,"tasks":0,"usage_agents":[]}
```

At the top of the `SKILL.md` that was made, the name and description are attached as YAML front matter.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/skills/lab-notes/files/SKILL.md | jq -r .content
---
name: lab-notes
description: Notes on how to read the lab target. Use when asked about acme-shop.
---
# Lab notes

The target answers plain GET and HEAD requests only.
```

Mistakes in the name are refused at save time.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/skills -d '{"name":"Bad Name","description":"x"}'
{"error":"skill name must be 1-64 lowercase alphanumeric/hyphen characters, not starting/ending/doubling hyphens"}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/skills -d '{"name":"lab-empty","description":""}'
{"error":"description is required"}
```

The skills' files are placed in `/app/skills` of ARTEX's container. A newly created skill, `lab-dir`, appeared in this directory alongside the three bundled ones. The directory is outside the data directory (`/app/data`), so in a setup where only the data is assigned to a volume, deleting and recreating the container also deletes the skills that were added from the screen. If you want to keep them, make `/app/skills` a volume too.

## What to know

- Tools, MCP servers, and skills all take effect from new sessions after you save. They are not reflected immediately in a session that is in progress.
- stdio MCP servers and the `command` and `script` custom tools run with the same privileges as ARTEX's server. Add only those whose contents you have checked yourself.
- The environment variables and headers of MCP servers remain in a visible form on both the screen and the API. In a shared environment, put in only keys with small privileges.
- The body of a skill is read by the agent. The instructions written in a procedure change the agent's behavior as they are.
