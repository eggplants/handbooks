# Assets: list what was found

During the verification, the API showed sixteen task numbers tied to the `acme-shop` row. The tasks had been re-created many times, yet the asset row stayed single. Assets are not owned by each task. They go into a list shared across all of ARTEX, and "Assets" in the sidebar is that list.

## Seven tabs

Below the heading are tabs for each kind. The number to the right of a tab is the count for that kind, and to the right of the heading is the overall count (shown as "7 total"). "Refresh" rereads the data.

| Tab | Main columns |
|---|---|
| Company | Company, Asset count, Asset scope |
| Root domain | Domain, ICP registration, Owning company |
| IP | IP, C segment, Bound domains, Open ports |
| Subdomain | Domain, Root domain, Record type, Record value |
| Application | Application name, Bundle ID, Category, ICP registration |
| Service | Service, Domain, IP, Port, Status code, Title, Fingerprint, Auth |
| Endpoint | Method, Full URL, Parameters |

The rows in the tabs other than Company have a checkbox on the left and a trash icon on the right. What is listed are the assets that workers registered with `insert_assets` and the assets that were added through the API, plus rows that ARTEX adds by itself. These are the target registered when a task is created and the rows for the parent domain or IPs that are added automatically alongside a registered asset. Assets imported with "Asset sync" are also listed according to the source, but this was not run ([Two graphs: the exploration record and the asset map](../how/graphs.md)). When another task finds the same asset, no row is added, and that task's number is added to `task_ids` in the API.

## Narrow down with an expression

The tabs other than Company have a search field. It narrows, with an expression, only within the kind of the tab that is open now.

![The Root domain tab of Assets. When domain=example is entered in the search field, three rows appear, and the Owning company column shows Acme Corp, Example Inc, and Unassigned](../images/screen-assets-search.png)

An expression lines up a `field name`, an `operator`, and a `value`, and joins them with `AND`, `OR`, and parentheses. If you write only a value, it is a full-text search.

| How to write it | Meaning | Example |
|---|---|---|
| `field=value` | Partial match | `domain=example` |
| `field==value` | Exact match | `domain==example.com` |
| `field!=value` | Exclude | `domain!=blocked.example.com` |
| `>`, `>=`, `<`, `<=` | Numeric comparison (`port`, `status_code`) | `port>=8000` |
| `AND`, `OR`, `( )` | Combination | `(port==8080 OR port==443) AND domain=acme` |
| A value alone | Full-text search | `acme` |

The fields you can use are `domain`, `ip`, `url`, `root_domain`, `page_title` (`title` also works), `icp`, `service_name`, `app_name`, `bundle_id`, `category`, `app_icp`, `method`, `service_type` (`http` or `other`), `record_type`, `technology` (`tech` also works), `port`, `status_code`, `company_id`, and `task_id`. With the API, you pass `type` (`root_domain`, `ip`, `subdomain`, `app`, `service`, `endpoint`) and `dsl` to `GET /api/assets`.

```console
$ curl -s -G -H "Authorization: Bearer $TOKEN" \
    --data-urlencode 'type=root_domain' --data-urlencode 'dsl=domain=example AND domain!=blocked.example.com' \
    http://127.0.0.1:8787/api/assets | jq -c '[.total, (.assets | map(.domain))]'
[2,["example.com","ok.example.com"]]
```

The next three are easy to miss after you have written an expression.

- If you write a field name that does not exist, you do not get an error. `name=value` is searched for as plain text. For example, `id=1` matches a row whose URL contains `?id=1`. If no row matches, you get 0 results.
- If you write a non-number for a numeric field, a Chinese error comes back, such as `字段 port 需要整数值: abc`.
- A partial match such as `ip=198.51.100` also works on Subdomain rows, because those rows contain the IP that the name resolved to.

## Companies and scope

When you want to group assets by owner, create a company. Press "Add company" at the top right of the "Company" tab.

![The Add company dialog. After you enter the company name and the scope, one item per line, the kinds that were detected appear below as Domain 1, IP 1, CIDR 1, and Keyword 1, and invalid lines are shown in red](../images/screen-company-dialog.png)

In "Asset scope", write one item per line for the scope that the company owns. The kind is decided automatically from the string you write.

| Kind | Example | How it ties to assets |
|---|---|---|
| Domain | `example.com` | The Root domain with the same name and its Subdomains are tied to the company |
| IP | `203.0.113.10` | The asset with that IP is tied |
| CIDR | `198.51.100.0/24` | Assets whose IP falls in the range are tied. For IPv4, from `/16` to `/32`, and for IPv6, from `/32` to `/128` (according to the screen's validation) |
| ICP | A registration number | Assets with the same registration number are tied (according to the screen's explanation) |
| Keyword | A company name, for example | Not tied to assets. It only serves as a clue to the agents |

A line in the wrong form appears in red with its line number, as in "Line 5: Enter a valid domain or URL". "Save" stays unavailable until you fix it.

You can also create a company with the API. You pass the scope as an array of objects that have `value`.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/companies \
    -d '{"name":"Acme Corp","scope":[{"value":"ok.example.com"},{"value":"198.51.100.0/24"},{"value":"Acme Corp"}]}'
{"created":true,"id":3,"scope_added":3,"scope_invalid":0,"scope_skipped":0}
```

Tying happens when assets are registered. After this company was created, `ok.example.com` and `shop.ok.example.com` (whose A record is `198.51.100.7`) were registered, and the result was as follows.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8787/api/companies \
    | jq -c '.[] | {name, asset_count, scope: [.scope[] | .kind]}'
{"name":"Acme Corp","asset_count":3,"scope":["domain","cidr","keyword"]}
```

The three that were tied are the Root domain `ok.example.com`, the Subdomain `shop.ok.example.com`, and the IP `198.51.100.7`, which was added automatically from the A record. The IP was tied because it falls in the CIDR of the scope. Registering the Subdomain also added its parent domain `example.com` to the Root domains automatically, but it fell in no company's scope and stayed "Unassigned".

A Root domain row was tied only when it had the same name as a domain in the scope. Even after a company with `example.com` in its scope was created, the row for `blocked.example.com`, which had been registered earlier as a Root domain, was not tied (and calling the reattribution API, `POST /api/companies/reattribute`, did not change that).

To the right of a company row are "Edit", "Append", and the trash. "Edit" replaces the whole scope. "Append" adds to the current scope.

When you delete a company, the confirmation dialog shows a checkbox, "Also delete all assets belonging to this company". If you delete with it unchecked, the assets remain and only their tie to the company is removed. However, remaining assets that fall in the scope of another company are tied to that company again. In the verification, when a company whose scope was `example.com` was deleted, `shop.example.com` moved to another company whose scope contained the IP of its A record. If you delete with the box checked, the assets tied to that company are deleted along with it (the count is returned as `assets_deleted`).

```console
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/companies/3 -d '{"delete_assets":true}'
{"assets_deleted":3,"deleted":1}
```

How to choose this company when you create a task is described under "Linked company asset scope" in [Creating a task: goals, scope, constraints](../tasks/create.md).

## Delete

You can delete an asset row with the trash icon, or by ticking checkboxes and using "Delete selected (N)", which appears to the right of the heading. If you press the checkbox in the table header, you select the rows on the current page (50 by default). Rows on other pages are not selected. The confirmation dialog says "This permanently deletes N asset records. This action cannot be undone." With the API, you pass `{"ids":[…]}` to `DELETE /api/assets`.

```console
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/assets -d '{"ids":[50,53]}'
{"deleted":2}
```

How assets are treated when a whole task is deleted is described in [Pause, resume, delete, and archive](../tasks/control.md).

## Import external data

The sidebar also has "Asset sync". It connects to an external ScopeSentry MCP server (a destination such as `http://your-host:8082/mcp`, and an API key), you choose a project or a task, and it imports subdomains, services, apps, and IPs. If you tick "Create a company per project and record it in the asset scope", it also creates a company for each project.

This book's test environment has nothing to connect to, so this screen was not run. The description covers only what can be learned from the screen's wording and the source. Decide the destination to connect to, and the range of assets to import, yourself, in light of [Permitted use](../intro/authorized-use.md).
