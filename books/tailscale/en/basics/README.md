# Basic usage

Three commands cover most day-to-day work: `tailscale up` joins a tailnet, `tailscale status` lists the other nodes, and `tailscale ping` checks whether you can reach a peer.

The examples in this chapter use two nodes: `laptop`, a laptop, and `server`, a server at home. Both run Linux and join the headscale (`http://hs:8080`) that the administrator has set up.

The text says which command ran on which node. An address such as `100.64.0.1`, which lies in the `100.64.0.0/10` range, is an IP address that Tailscale assigns to each node.
