# Network firewall: allow traffic subnet by subnet

The firewall of a new MikoPBX contains just one rule. It is named "Internet", and it allows every service to every source (`0.0.0.0/0`). As it stands, nothing is restricted. Before you start operating, change it so that the internal network is allowed broadly and everything else is allowed only what it needs.

## How to read the rules

Open "Network firewall" in the menu and a table appears, with a row for each subnet and a column for each service.

![The firewall screen. Rows are subnets and columns are services; allowed is shown as a green check mark and denied as a red ×](../images/screen-firewall-list.png)

| Column | What it covers | Default ports |
|---|---|---|
| SIP & RTP | Connections of phones and providers, and audio | 5060, 5061, 10000 to 10800 |
| IAX | Provider connections over IAX2 | 4569 |
| WEB | The web interface and the REST API | 80, 443 |
| SSH | Connections to the console | 22 |
| AMI | Asterisk Manager Interface | 5038 |
| AJAM,WebRTC,ARI | Asterisk's HTTP interfaces | 8088, 8089 |
| ICMP | Replies to ping | |

When a connection arrives, MikoPBX looks for the rule of the subnet that contains the source address and follows the settings of that row. For a source that matches no rule, the "Internet" row is used.

If you turn off the switch at the top, "Firewall and intrusion protection enabled", both the firewall and the intrusion protection stop. Use this only temporarily, to isolate a cause.

## Add a subnet

Press "Add new subnet" and choose the subnet and the services it may use.

![The firewall rule form. A switch for each service toggles allow and deny](../images/screen-firewall-form.png)

"Additional parameters" has two switches.

| Switch | Meaning |
|---|---|
| This is VPN or local network, … | Treats this subnet as an internal network. Phones in it are told the internal address, not the outside address behind NAT |
| Never block addresses from this network, … | Excludes authentication failures from this subnet from intrusion protection |

It is a good idea to turn on the second switch in the rule for the internal network. Even if a phone with wrong settings keeps restarting, the internal address will not be blocked.

## Minimal configuration

A small office can start with the following two rows.

| Subnet | What to allow |
|---|---|
| The internal network (example: `192.168.1.0/24`) | Everything |
| Internet (`0.0.0.0/0`) | SIP & RTP only. If you have no phones or providers outside the company, deny this too |

If you know the address of the provider's server, the narrowest setup is to create a rule for that address alone that allows SIP & RTP, and to deny everything in the "Internet" row.

**Before you deny WEB in the "Internet" row, confirm that your own source is allowed by another rule.** If you save without checking, you can no longer get into the web interface.

## Check that it works

As an example, a rule was created for the address of one phone (`172.17.0.3`) alone, denying SIP & RTP. When you save, the address goes into the deny list that Asterisk reads.

```console
$ docker exec mikopbx grep deny /etc/asterisk/network_filters_deny_acl.conf
; NetworkFilters deny rules - DO NOT EDIT MANUALLY
deny=172.17.0.3/32
```

When that phone tries to register, a record of the rejection is left in the Asterisk log.

```console
$ docker exec mikopbx grep 'ACL' /storage/usbdisk1/mikopbx/log/asterisk/messages | tail -2
[2026-12-03 22:17:06] NOTICE[166779] acl.c: SIP ACL: Rejecting '172.17.0.3' due to a failure to pass ACL 'acl_fail2ban'
[2026-12-03 22:17:06] WARNING[166779] res_pjsip_acl.c: Incoming SIP message from 172.17.0.3:54024 did not pass ACL test
```

A phone that had already registered stays in the list until its registration expires. The denial takes effect from the next time the phone tries to renew its registration.

## Differences when running under Docker

MikoPBX installed on a physical or virtual machine implements the firewall with Linux iptables. Inside a Docker container, MikoPBX does not operate iptables. Instead, it hands deny lists to Asterisk and Nginx and has each of them refuse connections. The example above runs in this way.

Because of this difference, Docker has the following constraints.

- MikoPBX can control only four: SIP & RTP, IAX, WEB, and AMI. In the form, the switches for SSH, AJAM,WebRTC,ARI, and ICMP appear as inoperable. To close those ports, use the host's firewall or do not publish the ports.
- On a bridge network, every connection to the web interface appears to come from the Docker gateway, so the WEB restriction and the intrusion protection do not work for the web interface ([Network and Firewall](README.md)).

If you press "Check my IP visibility" in the warning, you can find out how your own source address looks to MikoPBX. You can do the same with the API.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    http://127.0.0.1:8080/pbxcore/api/v3/system:checkClientIpVisibility | jq -c .data
{"remote_addr":"172.17.0.1","x_forwarded_for":null,"x_real_ip":null,"container_mode":"bridge","is_docker":true,"verdict":"ip_not_visible"}
```

If `verdict` is `ip_not_visible`, the source is not visible. `remote_addr` is the Docker gateway.
