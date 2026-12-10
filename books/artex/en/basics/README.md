# Basic usage

When you open a freshly started ARTEX in a browser, you get the password setup screen instead of the dashboard. From there to reading your first finding takes four steps.

![The four steps: first-time setup, registering an LLM, running a task in Tasks, and reading the Findings](../images/basics-flow.svg)

1. [First-time setup: set the administrator password](setup.md): use the setup token shown in the server log to set the password.
2. [LLM: register a model connection](llm.md): on the screen, register the LLM API that you leave the agents' decisions to.
3. [Tasks: run your first investigation](first-task.md): write a goal, create a task, and watch what the agents do.
4. [Findings: read the findings and the report](read-results.md): check the evidence for a finding, and have a report written.

The examples in this chapter use the ARTEX started in Part 1 (`http://127.0.0.1:8787`) and `acme-shop`, a target written for these examples. The LLM is a stub that answers according to a fixed script. If you connect a real model, the screens and steps are the same; only the text the agents write and what they find change.
