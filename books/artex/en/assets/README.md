# Assets

In the stub's script, a worker was made to register five assets at once: four domains and one IP address. Only one of them was registered. The other four were turned down by rules. The reason for each refusal was returned to the agent.

ARTEX puts the targets it finds into an asset graph, separate from the exploration record. The asset graph is shared by all tasks. That is why the asset side needs two kinds of care. One is to read what was found and group it by company. The other is to decide in advance which targets must not be registered even if they are found.

Two pages explain this.

1. [Assets: list what was found](assets.md): how to read the list, the search expressions, companies and scope, and deletion.
2. [Asset blocking: exclude targets you must not touch](blocking.md): the rules that refuse registration and planning, rules for a single task, and where the rules do not take effect.

Asset blocking is not a network block. It takes effect only when an agent registers an asset with `insert_assets` and when it creates a plan tied to an asset. It does not apply to the target that ARTEX registers when a task is created. If you really do not want traffic to leave, close the route itself, as in [Build a closed lab with `docker network create --internal`](../recipes/isolated-lab.md).
