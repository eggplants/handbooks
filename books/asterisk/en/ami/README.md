# Call files and AMI

You want an outside program to make Asterisk place a call. You want to know what is happening to calls in real time. Asterisk has several interfaces through which the PBX can be operated from outside. This chapter covers the two easiest ones: call files and AMI (the Asterisk Manager Interface).

![An outside program communicating with Asterisk through AMI, AGI, ARI, and call files](../images/interfaces-overview.svg)

| Interface | Direction | When to use it |
|---|---|---|
| Call files | Outside program → Asterisk | Request a call just by placing one file |
| AMI | Both ways (TCP) | Send commands (Actions) and receive the events of calls (Events). Monitoring, originating calls, getting state |
| AGI | Asterisk → outside program | Partway through the dialplan, hand the control of the call to an outside program ([AGI](../agi/README.md)) |
| ARI | Both ways (HTTP and WebSocket) | An outside application controls the whole call ([ARI](../ari/README.md)) |

The `LICENSE` of Asterisk states the view of the project that outside applications which manage and control Asterisk through AMI, AGI, and ARI do not have to be under the GPL or a license compatible with it ([What Asterisk is](../intro/what-is-asterisk.md)).

**Every one of these interfaces can operate the PBX from outside.** If you expose one without authentication and without restricting where connections come from, strangers can make the PBX call outside lines or eavesdrop on calls ([Security](../security/README.md)).
