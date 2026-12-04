# Overview

You want to get into your home server from a laptop while you are out. Opening a port on the router would let you in, but connections from all over the world can then reach the exposed port. You could set up a dedicated VPN server, but you would have to take on distributing keys, assigning addresses, and keeping the configuration in sync.

Tailscale takes this work on. You run a daemon called `tailscaled` on each device and join the devices to the same tailnet (a virtual private network). Each device gets its own IP address and name, and the devices connect to each other over encrypted traffic. The address stays the same whether the device is at home or on a coffee-shop network.

![Devices that have joined the tailnet can reach each other at the same addresses, whatever network they are on](../images/tailnet-overview.svg)

This chapter explains how it works in outline ([What Tailscale is](what-is-tailscale.md)), where it runs ([Requirements](requirements.md)), and how to install it ([Installing Tailscale](install.md)), in that order. In the next chapter, [Basic usage](../basics/README.md), you connect two devices.
