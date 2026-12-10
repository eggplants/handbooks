# Findings and evidence

In the list of findings, more than 10 rows with the same name were lined up. All of them were `Server header discloses the implementation and its version`, and the target was the same `acme-shop`. It was the result of the same problem being recorded as a finding of a new task each time the task was re-created. This version of ARTEX does not merge the same problem found by different tasks into one. Which one was found first? Which one still has its evidence? Which one has already been fixed? The names do not answer these questions.

What answers them is the evidence. The LLM wrote the text of a finding, and however convincing the text is, if the evidence field does not support it, the finding has not been confirmed. If the evidence is insufficient, you collect it again, and when you hear that it was fixed, you check again. Around a finding, there are tools for exactly that.

Four pages explain them, in order of closeness to the findings.

1. [Findings: organize the findings](findings.md): filtering and exporting the list, retesting whether a problem was fixed, deep-diving into a problem that was found, and the lineage of a finding.
2. [Reports: a report per finding](reports.md): the agent that writes a detailed report for each finding, and how to read a task's report.
3. [Traffic: record traffic as evidence](traffic.md): recording the agents' HTTP traffic and tying it to findings.
4. [Tool runs and LLM records: investigate what happened afterwards](audit.md): the records of tool runs and of exchanges with the LLM.

Both the traffic records and the LLM records are off by default. Until you turn them on, neither the traffic records nor the bodies of the LLM requests and responses are kept. The records of tool runs are always kept. The token usage ledger (`llm_usage`) is also always written.
