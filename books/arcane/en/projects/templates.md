# Start from a template

Every time you try a new service, writing `compose.yaml` from scratch is a chore. Copying an example from some README means hunting separately for the list of environment variables. An Arcane "template" is a `compose.yaml` and a `.env` bundled as a set with a name, and it is a starting point for a new project.

## Create a local template

Turn a setup that your team uses repeatedly into a local template. Press "Create Template" in Templates under Projects, or use `arcane-cli templates create` in the CLI. The following example prepares `tpl.yaml` and `tpl.env` and registers them (the last line of the `cat` output is `tpl.env`).

```console
$ cat tpl.yaml tpl.env
services:
  web:
    image: nginx:alpine
    ports:
      - "${WEB_PORT:-8080}:80"
WEB_PORT=8080
$ arcane-cli templates create --name "Web Basic" --description "A tiny nginx site" --file tpl.yaml --env-file tpl.env

  ✓ Template created successfully
  ID                 28e8264a-7275-4fef-800f-55724573aaf3
  Name               Web Basic
```

A local template goes into Arcane's database, not into a directory on the host. The `templates/` directory in the manager's data directory contains only `.compose.template` and `.env.template`. These two files are the nginx example that is already in the new-project screen, and you can rewrite them with "Edit Default" at the upper right of Templates.

## Add a registry

You can also import templates from a registry. A registry is the URL of a `registry.json` that lists templates. At first no registry is registered. In the "Manage Registries" tab of Templates, press "Add Registry" and enter a URL. The official documentation gives `https://registry.getarcane.app/registry.json` as the community registry.

![The Manage Registries tab. The Community registry is enabled, with its URL and description](../images/screen-registries.png)

After registering, 135 templates from the community registry were added (as of December 2026). For each registry, a switch turns it on and off, and "Remove" unregisters it.

The format for writing and serving your own `registry.json` is in the official documentation under "Template Registries". But when a registry built in this format was served from another container on the same machine, Arcane did not load it. The log had the following warning.

```text
failed to fetch templates from registry registry="Acme Templates" url=http://template-registry/registry.json error="create request: Remote URL is not allowed: blocked IP address 172.19.0.3"
```

Arcane refuses to fetch when the registry's URL resolves to a loopback address, a private address, a link-local address, `100.64.0.0/10` (the range Tailscale uses), and so on. No setting that lifts this restriction was found. A template registry for internal use, like `acme`, served from a host with a private address, could not be loaded. Because of this, this book did not test how a self-made registry works.

## Create a project from a template

On the new-project screen, press `▼` to the right of "Create Project" at the upper right and choose "Use Template".

![The dialog for choosing a template. There are Community and Local groups, and Web Basic in Local has a Use Now button](../images/screen-template-choose.png)

In the dialog, templates are grouped by registry, and you can search and sort them. Press "Use Now", and the template's `compose.yaml` and `.env` are loaded into the new-project screen. For the project name, the spaces in the template name become `-` and the uppercase letters become lowercase (`Web Basic` became `web-basic`). The name after creation was not checked.

![The new project screen with Web Basic loaded. The name is web-basic, and compose.yaml and .env are present](../images/screen-template-loaded.png)

At this point the project has not been created yet. Check the content, fix it if needed, and press "Create Project". Some community templates set the image tag to `latest`. Check the `image` line before you create the project.

A template from a registry also has a "Download" button on its card in the list. Press it, and the template is copied locally and can be used even when the registry is unreachable.

The CLI's `arcane-cli templates download <ID>` imports a registry template locally, and with `-o compose.yaml` it also writes that `compose.yaml` to a file (confirmed in the source). Running it on a template that is already local is refused with "Template is already local" (this one was tested).
