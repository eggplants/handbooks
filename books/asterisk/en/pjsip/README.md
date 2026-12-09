# Connecting phones

You enter the address of Asterisk, a user name, and a password into the IP phone (SIP phone) on your desk. That alone makes the extension ring. The phone tells Asterisk where it currently is, and Asterisk connects calls to that location. This act of telling is called registration (REGISTER).

![The four stages from the phones of alice and bob registering with Asterisk to alice calling bob](../images/pjsip-flow.svg)

When alice's phone starts, it tells Asterisk that "alice is at `192.168.50.31`" (1 in the figure). In the same way, bob's phone registers (2 in the figure). Asterisk records these locations in a container called an AOR (Address of Record). When alice dials `200`, the call arrives at Asterisk (3 in the figure). Asterisk learns from the dialplan that the destination for `200` is `bob`, and connects the call to the location recorded in bob's AOR (4 in the figure). A phone does not need to know where the other party is. Asterisk holds the locations in the AORs.

The module with which Asterisk handles SIP is `chan_pjsip`. It leaves the SIP processing to a library called PJSIP, and its configuration file is `pjsip.conf`. The earlier SIP module, `chan_sip` (configuration file `sip.conf`), was removed in 21. The `sip.conf` settings in old tutorials found on the internet do not work in 24.
