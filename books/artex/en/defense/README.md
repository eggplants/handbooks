# Finding ARTEX's traces

Packets were being watched in front of the verification target `acme-shop`. An ARTEX worker read the top page twice: once with `WebFetch`, and once with `curl` in Bash. When the headers that had arrived at the target were extracted, the `User-Agent` values were `norma/0.4` and `curl/7.88.1`, and the name ARTEX appeared nowhere. The observation procedure is written in [What ARTEX leaves on a target](traces.md).

Traces remain in three places: the target's access logs, the traffic that leaves the host that ran ARTEX, and the host that ran ARTEX itself. The strength and the limits of the clues you can see differ by place.

![A figure that divides the places where traces remain into three. On the target's side remain the source address, the User-Agent values curl and norma/0.4, and the Proxy-Connection header; artex-enrich/1.0 did not arrive in this version. On the host that ran ARTEX remain the ports, the recording CA and index, marks in the conversation records, the environment variables of worker processes, and database tables. In the egress traffic remains the User-Agent artex-selfupdate. The Proxy-Connection header and the process environment variables are what appears while Traffic Capture is on](../images/defense-traces.svg)

The `Proxy-Connection` header in the figure and the process environment variables (the proxy and CA variables) are what appears when you investigate with "Traffic Capture" in System settings turned on. It is off by default, and while it is off, neither appears.

This chapter is written for those who investigate, in an environment they manage, whether ARTEX has run, or whether their environment has been read by ARTEX. The source materials are the repository's `docs/defense-en.md` (the defense guide) and the rules in `detections/`. This book divides their claims into those that could be confirmed on a real system and those that could not.

1. [What ARTEX leaves on a target](traces.md): the clues that remain on the target's side and in the egress traffic. It separates what was confirmed with packets from what could not be confirmed.
2. [Sigma and Suricata rules](rules.md): what the repository's rules look at, and how far they match. The conversion and validation runs are here too.
3. [The host triage script](triage.md): a read-only script that checks, on a suspect host, whether ARTEX has run.

Section 7 of the defense guide deals with Korean contact points and laws, so this book does not cover it. Follow the rules of your own country and organization for reports and notifications.

Every clue can be rewritten. Ports can be changed, file names can be changed, and the `User-Agent` can be changed too in a build made from modified source (there is no setting for it). Not finding clues is not evidence that ARTEX has not run.
