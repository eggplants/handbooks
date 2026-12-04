# Follow SIP exchanges with `sngrep`

A phone cannot register. Nothing happens when you place a call. When the logs give no clue, the quickest way is to look at the SIP messages themselves. The MikoPBX container includes `sngrep`, which displays SIP exchanges grouped by call.

## View it on the screen

`sngrep` uses the whole terminal screen, so start it with `-it` added to `docker exec`.

```console
$ docker exec -it mikopbx sngrep
```

When it starts, the SIP exchanges passing through are listed one per line. Each line corresponds to a call or a registration, showing the source, destination, number of messages, and state. The controls are as follows.

| Key | Action |
|---|---|
| Up and down arrows | Select a line |
| Enter | Shows the selected exchange as an arrow diagram (a ladder diagram) |
| F7 | Narrows down the display by conditions |
| Esc, q | Return to the previous screen. In the list, they exit |

In the ladder diagram, messages go back and forth between the devices arranged left and right, as arrows in time order. If you select an arrow, the full text of that message appears on the right. Here you can see where things stop and who replied with what.

To see only calls, add `-c`. Registrations and keep-alive exchanges are removed, and only those that begin with `INVITE` remain.

## Record to a file

For problems that happen while you are not watching the screen, record to a file and examine it later. `-N` suppresses the screen, and `-O` specifies the destination.

```console
$ docker exec mikopbx timeout 10 sngrep -N -c -d any -O /tmp/call.pcap
```

This example records calls that start during 10 seconds to `/tmp/call.pcap`. You can load the recorded file onto the screen with `sngrep -I`, and also display it line by line with `tcpdump`.

```console
$ docker exec mikopbx sh -c 'tcpdump -nr /tmp/call.pcap 2>/dev/null | cut -c1-120 | head -12'
22:41:55.715868 IP 172.17.0.4.33290 > 172.17.0.2.5060: SIP: INVITE sip:205@172.17.0.2 SIP/2.0
22:41:55.720447 IP 172.17.0.2.5060 > 172.17.0.4.33290: SIP: SIP/2.0 401 Unauthorized
22:41:55.720852 IP 172.17.0.4.33290 > 172.17.0.2.5060: SIP: ACK sip:205@172.17.0.2 SIP/2.0
22:41:55.720949 IP 172.17.0.4.33290 > 172.17.0.2.5060: SIP: INVITE sip:205@172.17.0.2 SIP/2.0
22:41:55.722880 IP 172.17.0.2.5060 > 172.17.0.4.33290: SIP: SIP/2.0 100 Trying
22:41:55.982449 IP 172.17.0.2.5060 > 172.17.0.5.58947: SIP: INVITE sip:205-0x5d810acfc8f0@172.17.0.5:58947 SIP/2.0
22:41:55.982910 IP 172.17.0.5.58947 > 172.17.0.2.5060: SIP: SIP/2.0 180 Ringing
22:41:55.986599 IP 172.17.0.2.5060 > 172.17.0.4.33290: SIP: SIP/2.0 183 Session Progress
22:41:55.992883 IP 172.17.0.5.58947 > 172.17.0.2.5060: SIP: SIP/2.0 200 Answering
22:41:55.993864 IP 172.17.0.2.5060 > 172.17.0.5.58947: SIP: ACK sip:205-0x5d810acfc8f0@172.17.0.5:58947 SIP/2.0
22:41:56.125977 IP 172.17.0.2.5060 > 172.17.0.4.33290: SIP: SIP/2.0 200 OK
22:41:56.126409 IP 172.17.0.4.33290 > 172.17.0.2.5060: SIP: ACK sip:172.17.0.2:5060 SIP/2.0
```

## Read the exchange

The record above runs from Alice (204, `172.17.0.4`) calling Bob (205, `172.17.0.5`) until Bob answers. MikoPBX is `172.17.0.2`, and the exchange divides into two legs.

1. Alice's phone sends `INVITE` to MikoPBX. MikoPBX returns `401 Unauthorized` to ask for authentication, and the phone sends `INVITE` again with a value computed from the password. The first 401 is not a failure but the normal procedure.
2. MikoPBX returns `100 Trying` to Alice and sends a separate `INVITE` to Bob's phone.
3. Bob's phone returns `180 Ringing` and rings, and returns `200` when he answers.
4. MikoPBX returns `200 OK` to Alice, Alice's phone returns `ACK`, and the call starts.

When there is a problem, some part of this flow is missing. Here are common patterns.

| What you see | Possible cause |
|---|---|
| No `INVITE` or `REGISTER` from the phone is visible | The address configured on the phone is wrong. Something in between, such as a firewall, is blocking it |
| `401` or `403` comes back again after the resend that followed `401` | The password is wrong |
| There is no reply to the `INVITE` that MikoPBX sent to the other side | It is not reaching the other phone. The registration is stale |
| The exchange proceeds as far as `200 OK` but you hear nothing | It is not SIP but the audio (RTP) that is not arriving. Check the NAT settings ([Network interfaces: set addresses and NAT](../network/interfaces.md)) |

The traffic capture feature in "System logs" of the web interface can also give you a file with the same content ([System logs: find the cause of a problem](../maintenance/system-logs.md)).
