# Queues

You have published a support phone number. There are three agents. What happens when two calls overlap? What happens to a caller when everyone is busy? Which agent is rung first?

A queue (ACD, automatic call distribution) is the mechanism that accepts more incoming calls than there are agents and hands them out in order. Callers line up in the queue and listen to music on hold, and the phone of a free agent (a member) rings.

![Callers line up in the queue, and the queue rings the phones of free members according to its strategy](../images/queue-flow.svg)

Queues are defined in `queues.conf` and used from `Queue()` in the dialplan. Members are either static, written in `queues.conf`, or dynamic, added and removed from the CLI or the dialplan. Records of the calls are kept in `queue_log` and can be used for statistics.

This chapter covers the first queue, managing members, tuning such as the ringing order and waiting times, and how to read `queue_log`.
