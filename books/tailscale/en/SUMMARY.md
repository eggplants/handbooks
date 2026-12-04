# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What Tailscale is](intro/what-is-tailscale.md)
  - [Requirements](intro/requirements.md)
  - [Installing Tailscale](intro/install.md)
- [Basic usage](basics/README.md)
  - [`tailscale up`: join a tailnet](basics/up.md)
  - [`tailscale status` / `tailscale ip`: list peers and look up IP addresses](basics/status.md)
  - [`tailscale ping`: check the connection path](basics/ping.md)

## Part 2: Using the client

- [The relationship between `tailscaled` and `tailscale`](client/README.md)
  - [Login methods](client/login.md)
  - [`tailscale up` / `tailscale set`: change settings](client/up-set.md)
  - [MagicDNS: address nodes by name](client/dns.md)
  - [`tailscale file`: send files](client/file.md)
  - [`tailscale serve`: expose a port to the tailnet](client/serve.md)
  - [`tailscale nc` / `tailscale whois`: connect to a peer and identify it](client/nc-whois.md)
  - [Subnet routers: connect a LAN](client/subnet.md)
  - [Exit nodes: send all traffic through one node](client/exit-node.md)
  - [`tailscale ssh`: SSH without keys](client/ssh.md)
  - [`--tun=userspace-networking`: run without root](client/userspace.md)
  - [Troubleshooting](client/diagnose.md)
  - [Features that do not work with `headscale`](client/saas-only.md)

## Part 3: Access control

- [The policy controls the tailnet](acl/README.md)
  - [grants: allow traffic](acl/grants.md)
  - [Tags: give servers a role](acl/tags.md)
  - [`ssh` rules: who can log in as which user](acl/ssh-rules.md)
  - [`autoApprovers`: approve routes automatically](acl/auto-approvers.md)

## Part 4: headscale

- [What `headscale` is](headscale/README.md)
  - [Installing `headscale`](headscale/install.md)
  - [`config.yaml`: the configuration file](headscale/config.md)
  - [`headscale users` / `headscale nodes`: manage users and nodes](headscale/users-nodes.md)
  - [Registering nodes: web authentication and auth keys](headscale/register.md)
  - [Approving routes](headscale/routes.md)
  - [DNS settings](headscale/dns.md)
  - [DERP: relay servers](headscale/derp.md)
  - [Logging in with OIDC](headscale/oidc.md)
  - [Operations: backups, the API, and upgrades](headscale/operations.md)

## Part 5: Recipes

- [SSH into a home server from outside](recipes/ssh-home.md)
- [Show a web service only to specific people](recipes/web-limited.md)
- [Add a container to a tailnet](recipes/container.md)
- [Read `tailscale status --json` with `jq`](recipes/jq.md)

## Appendix

- [`tailscale` command reference](appendix/cli.md)
- [`tailscaled` flags and environment variables](appendix/tailscaled.md)
