# Creating a task: goals, scope, constraints

How a task turns out is decided almost entirely by its first two sentences. The LLM reads from the text it is given what to investigate, how far it may go, and what it must not do. If you give it a vague description, the agents fill in that vagueness in whatever direction suits them.

## Description and goal

The required inputs are "Description" and "Goal".

- Description: the target and its background. ARTEX extracts the target's URL, IP address, and domain from this text and the goal text and makes them the first asset. If there are several, it prefers URLs, then IP addresses, then domains, and uses the first one.
- Goal: what you want to achieve. The LLM splits it into several goals that can each be verified independently (shown as Goal on the screen).

The planner shows evidence (a fact or a finding) that satisfies a goal and sets that goal to `Met`. When all goals are `Met`, the task becomes `Done`. If you write a goal in a form that evidence can confirm, the judgment of when it is finished is less likely to waver.

## Scope and constraints

Besides goals, a task has a scope and constraints. The agent that splits goals (Goal Decomposition) reads them from the description and goals and fills them in right after the task is created. You can view and edit them under "Overview" in the task detail.

- Test scope: the list of targets you may investigate. The kinds are Company, Root domain, Subdomain, IP, Range (CIDR), ICP, and Keyword. The marks `Auto`, `Agent`, and `Manual` show who added each entry. The scope is also the denominator of "Asset test coverage".
- Action constraints: sentences that state the actions you must not take and the actions you may take. You can choose `Deny` and `Allow`. You write them as sentences, for example "Investigate only the current port and do not scan other ports".

![The task's Overview. Goals, constraints, scope, asset rules, and coverage line up vertically](../images/screen-task-overview.png)

The constraints and scope on this screen were created by the book's stub script. Two `Deny` entries, "Do not contact any host other than acme-shop:8080." and "Send read-only GET or HEAD requests only.", and the scope of `acme-shop` are entered as they are. With a real model, the content would differ depending on the description and goals.

**Constraints are sentences added to the agents' prompts, not a technical block.** The "Behavior Constraint Injection" setting in "System settings" is on by default for both the planner and the workers, and it adds the constraints to their instructions. Whether the LLM obeys them is up to the model's judgment. ARTEX has no mechanism that stops traffic on the basis of a constraint itself. To stop traffic, use [Intercept rules: stop a tool run and check it](../safety/intercept-rules.md).

## Optional input fields

The "New task" sheet has other fields as well. All of them can be left out.

| Field | Meaning |
|---|---|
| Task template | Copies a previously saved description, goal, category, and per-task rules. When you choose one, the description and goal you have already entered are overwritten. After copying, no link to the template remains. You can save what you are entering with "Save as template" and edit templates with "Manage templates" |
| Name | A name for telling tasks apart in the list |
| Task category | A classification used for filtering the list and for archiving. You can attach only one, and it does not affect what the agents do |
| Upload files | If you choose files, their absolute paths are added to the end of the description, and workers can open them with `Read` and `Bash` |
| Linked tasks | Links up to 8 earlier tasks. The new task takes over their records, asset scope, and related traffic as read-only, and writes only to its own records |
| Linked company asset scope | If you choose a registered company, the assets that company owns are added to "Test assets", and its domains, IP addresses, CIDRs, ICP entries, and keywords are passed to the agents as context for the scope. It does not create intents automatically |
| Per-task asset block / allow rules | Asset rules for this task only. An asset that matches a block rule (including the global ones) is not registered, and no intent tied to it is created. Traffic itself is not stopped ([Asset blocking: exclude targets you must not touch](../assets/blocking.md)). If it matches none, it must match one of the allow rules, but only when this task has an enabled allow rule. If there is no enabled allow rule, the allow list is not used |
| LLM profile chain | Lines up the models this task uses, in order. The first is the current model, and ARTEX moves to the next one only when the quota is used up |
| Task timeout | Specified in minutes. If empty, there is no limit. When the time comes, each agent records its results, and the planner makes a final judgment on whether the goals are met. If they are met, the task ends as `Done`, and if not, as `Timed out` |
| Planner heartbeat | The planning interval (minutes). The default is 10, and the minimum is also 10 |
| Dispatch the first intent immediately | If turned on, right after creation ARTEX issues the "description and goal" as one intent, and a worker starts without waiting for the first plan. It suits situations such as CTFs, where a single piece of work often solves the problem |
| Asset coverage feature | On by default. It calculates and shows the proportion examined. If turned off, no proportion is calculated, and the tools for the scope are not given to the agents |

The on or off setting of "Asset coverage feature" is decided only when you create the task.

## Change it after creating

In "Overview" you can change the following.

- Add, edit, and delete goals. Adding or editing a goal notifies the planner, and the task resumes. Deleting a goal also notifies the planner, but the task does not resume.
- Add, edit, and delete constraints. A change takes effect from the next planning round.
- Add and delete scope entries.
- Add, edit, and delete the per-task asset rules (`Intercept` and `Allow`), and switch each rule on or off.
