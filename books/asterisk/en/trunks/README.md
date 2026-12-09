# Connecting to outside lines

Calls between extensions work. Next you want to call phone numbers outside, and to receive calls from outside too. An outside line connects over SIP to a provider that lends you phone numbers (an ITSP, an internet telephony service provider). Seen from Asterisk, this connection to the provider is called a trunk.

![The two directions in which the PBX connects to the provider. Outbound calls go to the provider with Dial(), and inbound calls come from the provider into the from-itsp context](../images/trunk-overview.svg)

In `pjsip.conf`, a trunk is represented by an `endpoint`, the same as a phone. It differs from the `endpoint` of a phone in that the other party is the provider's server, and in the direction of registration and the method of authentication. There are two broad ways to connect.

- Registration: the PBX registers (REGISTER) with the provider's server on its own initiative. The provider sends incoming calls to the registered location. This is common in environments without a fixed IP address, such as a home or a small office.
- IP authentication: the provider and the PBX know each other's IP addresses and send calls to each other without registration. This is used in environments that have a fixed IP address and handle a large number of calls.

In the outbound direction, the dialplan of the extensions passes the number to `Dial(PJSIP/number@provider)`. In the inbound direction, the `endpoint` receives the call from the provider, and the dialplan named by its `context` decides which extension to connect it to.

The examples in this book were run with a second Asterisk (`itsp`, `192.168.50.20`) in place of a provider. What differs between connecting to a real provider and this environment is the details of each provider's settings (the numbers used and the authentication method). The thinking behind `pjsip.conf` is the same.
