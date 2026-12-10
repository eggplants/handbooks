# Extensions and notifications

Each time a finding is registered, the agent that writes the report wakes up on its own. When a worker calls `report_finding`, a new session starts, reads the evidence, and writes a Markdown report. If you open "Agents" on the screen, you can see this mechanism as a single trigger setting.

Most of ARTEX's behavior is made of settings that you can change from the screen: the agents' prompts, the tools they can use, the conditions for starting them, and where results are sent. This chapter looks in order at where you can make changes and what changes when you do.

1. [Agents: tune prompts and tools](agents.md): the settings of the eight agents, prompt versions, wrap-up, and triggers.
2. [Skills, MCP, and Tools: add tools](skills-mcp-tools.md): skills that are written procedures, external MCP servers, and custom tools.
3. [Notifications: tell the outside world about results](notify.md): send findings to webhooks and chats.

The roles of the agents themselves were explained in [Agents: LLMs split by role](../how/agents.md).
