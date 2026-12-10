# Summary

- [Introduction](README.md)

## Part 1: Getting ready

- [What Arcane is](intro/README.md)
  - [System requirements](intro/requirements.md)
  - [Installing Arcane](intro/install.md)
  - [First login and the administrator password](intro/first-login.md)

## Part 2: Basic usage

- [A tour of the interface](basics/README.md)
  - [Run your first project](basics/first-project.md)

## Part 3: Working with projects

- [The project list and daily operations](projects/README.md)
  - [Edit files and apply the changes](projects/edit.md)
  - [Environment variables and variable files](projects/variables.md)
  - [Adopt an existing Compose directory](projects/existing.md)
  - [Start from a template](projects/templates.md)
  - [Convert `docker run` to Compose](projects/convert.md)
  - [Move a project to another host, or export it](projects/transfer.md)

## Part 4: Managing several hosts

- [Manage other hosts](agents/README.md)

## Part 5: Managing Docker resources

- [Operate containers](containers/README.md)
- [Pull and build images](images/README.md)
  - [Remove unused items](images/prune.md)
- [Inspect and protect volume contents](volumes/README.md)
- [Inspect and connect networks and ports](networks/README.md)

## Part 6: Updates, sync, and backups

- [Detect image updates and apply them](updates/README.md)
- [Sync with a Git repository](gitops/README.md)
- [Backup destinations and the recovery key](backups/README.md)
  - [Back up on a schedule](backups/schedules.md)
  - [Restore projects and Arcane itself](backups/restore.md)

## Part 7: Monitoring and notifications

- [Find out what happened](events/README.md)
- [Receive notifications](notify/README.md)
  - [Trigger Arcane from outside with webhooks](notify/webhooks.md)

## Part 8: Letting other people use Arcane

- [Users and permissions](access/README.md)
  - [Automate with API keys](access/api-keys.md)
  - [Single sign-on with OIDC](access/oidc.md)
  - [When you forget the administrator password](access/recovery.md)

## Part 9: Operations

- [Put Arcane behind a reverse proxy](ops/README.md)
- [Connections Arcane makes on its own](ops/privacy.md)
- [Scan for vulnerabilities](ops/vulnerability.md)
- [Upgrade Arcane](ops/upgrade.md)

## Part 10: CLI and API

- [Operate with the CLI](cli/README.md)
- [Call the API directly](api/README.md)

## Appendix

- [Environment variable reference](appendix/env.md)
