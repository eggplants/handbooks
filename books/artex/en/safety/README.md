# Safeguards against risky operations

A worker tried to run `curl http://acme-shop:8080/`. The command did not run. All that came back to the model was the sentence `Blocked by hook: 【ARTEX 平台管控·非目标防御】此调用被平台拦截。…此操作被禁止。` Right before execution, a deny rule that had been added stopped the call.

ARTEX has mechanisms that bind the agents' behavior in four layers. What each layer can stop, and what it cannot, differs.

| Layer | Where it takes effect | Does it technically stop? |
|---|---|---|
| Task constraints | The agents' prompts | No. Whether the model follows them is up to the model's judgment ([Creating a task: goals, scope, constraints](../tasks/create.md)) |
| Asset check (Asset blocking) | Assets that agents register with `insert_assets`, and plans tied to assets | It stops only registration and planning. It does not stop traffic ([Asset blocking: exclude targets you must not touch](../assets/blocking.md)) |
| Tool interception (Intercept rules) | Right before a tool runs | Yes, but only for the tools in the scope you set, and only for calls made by workers and conversation agents (calls by the planner and the Main agent do not go through interception; from reading the source) |
| A closed route | The network | Yes ([Build a closed lab with `docker network create --internal`](../recipes/isolated-lab.md)) |

This chapter covers the third layer. It has a part decided mechanically by rules, a part that a person answers, and a part left to the model.

1. [Intercept rules: stop a tool run and check it](intercept-rules.md): the interception scope, how to write rules, the twenty rules that come built in, and judgment by a model.
2. [Approvals: answer a request that waits for approval](approvals.md): how to answer the requests that "wait for approval" rules create, and how to read the history of decisions.

None of the layers guarantees safety outside ARTEX. Only the innermost one, the closed route, stops traffic regardless of holes in the rules you wrote.
