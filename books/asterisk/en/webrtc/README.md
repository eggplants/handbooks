# WebRTC

You want to make calls from a web browser instead of a phone. You want a "Call" button on an in-house screen. WebRTC is a mechanism that builds calling into the browser, and Asterisk can accept such a browser as a kind of SIP phone.

A browser cannot connect to Asterisk the way a UDP SIP phone does. So two paths are used.

| Path | Contents |
|---|---|
| Signaling | SIP carried over WebSocket (RFC 7118). A JavaScript SIP library in the browser (SIP.js, JsSIP, and others) assembles and sends REGISTER and INVITE |
| Audio | RTP encrypted with DTLS-SRTP, sent over a route found with ICE (STUN, TURN) |

Neither is part of the default PJSIP configuration. This chapter creates, on the Asterisk side, the WebSocket way in (HTTPS and a `wss` `transport`) and an endpoint for WebRTC, and verifies as far as SIP registration over WebSocket.

**The audio of browser calls was not run in the environment of this book.** Registration was verified with a Python WebSocket client. Audio calls from a browser (the flow of media using ICE and DTLS-SRTP) were not verified.
