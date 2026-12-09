# Security

A PBX is a machine that runs up charges on outside lines. When it is taken over, the damage does not stop at leaked data. A stranger keeps using your outside line to call premium-rate numbers abroad, and the bill arrives the following month. This is called toll fraud, and it is one of the most common motives for breaking into a PBX.

There are two places to protect a PBX. One is how far it accepts the requests that arrive from outside (SIP authentication, restrictions on where connections come from, the ports it listens on). The other is how far the dialplan lets an accepted call go (the paths that reach outside calls, the handling of values that were entered). Even if the first is breached, the damage can be contained if the second is built solidly.

This chapter adds the container `mallory` (192.168.50.66), in the role of the attacker, to the test environment, and looks at how to close the holes while confirming how they are actually breached.

- [Narrowing the ways in for an attack](hardening.md): how requests from unknown parties are handled. The `anonymous` endpoint, ACLs, fail2ban, and open ports
- [Dialplan pitfalls](dialplan.md): the paths to outside calls, injection into `System()`, and validating the digits entered

**Do not try the procedures written here on anyone who is not under your own control.** `mallory` is a practice opponent that exists only inside the test environment of this book.
