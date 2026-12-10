# LLM

During the verification, two profiles were lined up on the LLM page. One returned 402 to every call. The other answered according to a fixed script. When rotation (off by default; [Pool, retries, and rate limits](pool.md)) was turned on and a task was run in this state, ARTEX removed the side that did not answer and switched to the scripted side. The task ran to the end as it was.

ARTEX has no model of its own. The planner, the workers, and the reporter all call an external model through the connections that you register. Such a connection is a "profile", and however many you register, all the agents use them together. The steps to register the first one are in [LLM: register a model connection](../basics/llm.md). This chapter is about what comes after that.

1. [LLM profiles: a connection per model](profiles.md): the remaining fields of the registration screen, the status shown on a card, the connection test and the profile API, and assigning profiles per task or per agent.
2. [Pool, retries, and rate limits](pool.md): what happens when the model does not answer. Five layers of retries, and switching between profiles.

The contents of the calls can be read in [Tool runs and LLM records: investigate what happened afterwards](../results/audit.md).
