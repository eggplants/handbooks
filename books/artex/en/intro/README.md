# Overview

Running ARTEX takes four things: the ARTEX server, PostgreSQL to store its state, an LLM API to make the decisions, and a target to probe. The server is a single Go binary. The screen you open in a browser, the agents that run the tools, and the proxy that records traffic are all inside this binary.

![You connect from a browser to port 8787 of ARTEX. ARTEX records to PostgreSQL, queries the LLM API, and probes a target you prepared yourself](../images/architecture.svg)

Of the four, only the target cannot be prepared during installation. Before you start, check how far you may go in [Permitted use](authorized-use.md).
