# Routing

Calls between extensions connect as soon as you dial a number. Calls to and from the outside telephone network need two more decisions: who receives a call that arrives from outside, and which line an outgoing call leaves through.

![An incoming call from an outside line is directed by an incoming route, and an outgoing call to an outside line gets its provider from an outgoing route](../images/routing-flow.svg)

MikoPBX does not connect directly to the outside telephone network. Between them sits a "telephony provider", which means the SIP connection point offered by a telephone company or an IP telephony service. When you register a provider, a path for calls (a trunk) is created between MikoPBX and the provider.

How calls passing through a trunk are handled is decided by separate rules for each direction.

| Direction | Rule | What it decides |
|---|---|---|
| From outside to inside | Incoming route | Which extension receives a call that arrives from which provider, for which number |
| From inside to outside | Outgoing route | Which provider a dialed number is sent out through, and how it is converted |

Incoming calls are also subject to "Off-work times" rules. A call that arrives outside business hours can be switched to a voice announcement or to another number before it reaches the destination of the incoming route.

**A new MikoPBX comes with sample off-work times rules, and they are enabled from the start.** A call on an outside line that arrives at any time other than 9:00 to 18:00 on weekdays is answered with the sample audio, even if you have configured an incoming route. Before you connect an outside line, read [Off-work times: switch incoming calls at night and on holidays](off-work-times.md) and change the sample rules to match your own business hours.

In this book's examples, a second MikoPBX running locally stands in for the provider, and its address is written as `sip.example.com`. With a real provider, use the server, user name, and password you are given when you sign the contract.
