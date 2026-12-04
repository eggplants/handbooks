# Intrusion protection: block brute-force attempts

Someone who tries passwords one by one can show up even from within the range your firewall allows. If you have opened SIP for phones outside the company, anyone can try that entrance. "Intrusion protection" is a mechanism that finds addresses that keep failing authentication and refuses all their connections for a set time; Fail2Ban runs inside it.

The "Intrusion protection" menu has three tabs.

## Choose the protection level

On the "Security settings" tab, you choose the "Attack protection level" from four steps. When you move the level, the four values below switch.

![The "Security settings" tab of "Intrusion protection". The values for each level are shown below](../images/screen-fail2ban-settings.png)

| Level | Failed attempts before ban | Attempts counting window | Ban duration | Max SIP packets/sec per source IP |
|---|---|---|---|---|
| Weak | 20 | 10 minutes | 10 minutes | 500 |
| Normal | 10 | 1 hour | 1 day | 300 |
| Enhanced | 5 | 6 hours | 7 days | 150 |
| Paranoid | 3 | 24 hours | 30 days | 100 |

An address that fails authentication as many times as "Failed attempts before ban" within the "Attempts counting window" is blocked for the "Ban duration". "Max SIP packets/sec per source IP" is the upper limit on the number of SIP packets accepted per second from a single address.

In a new MikoPBX the screen points to "Weak". **However, the actual ban duration is 3 hours, not the 10 minutes shown on the screen.** You can check the stored values with the API.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" http://127.0.0.1:8080/pbxcore/api/v3/fail2ban \
    | jq -c '.data | {maxretry, findtime, bantime}'
{"maxretry":20,"findtime":600,"bantime":10800}
```

`bantime` is in seconds, and 10800 seconds is 3 hours. If you choose a level again and save, the values become those in the table. If you open SIP to the Internet, set the level to "Normal" or higher.

## See the blocked addresses

If a phone with a wrong password keeps trying to register, its address is blocked after the 20th failure. The "Blocked addresses" tab lists the reason and the expiry of each block.

![The "Blocked addresses" tab. An address that kept failing SIP authentication is blocked for 3 hours](../images/screen-fail2ban-banned.png)

The "Reason" column shows which service the failures occurred on. If you press "Unblock" at the right of a row, the block is lifted without waiting for its expiry.

You can also retrieve the list of blocks with the API.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    http://127.0.0.1:8080/pbxcore/api/v3/firewall:getBannedIps | jq -c '.data.items | keys'
["172.17.0.8"]
```

## Register addresses you do not want blocked

An address registered on the "Trusted addresses" tab is never blocked, however many times it fails authentication. Register the fixed IP address of your office and any server used for monitoring.

To exempt the whole internal network, it is better to use "Never block addresses from this network" in the firewall rule, since the setting then stays in one place ([Network firewall: allow traffic subnet by subnet](firewall.md)).

## When you get blocked

If you enter the wrong web interface password a few times, your own address can get blocked. If you can reach the web interface from another address, lift the block on the "Blocked addresses" tab. If you cannot, have Fail2Ban lift it from inside the container.

```console
$ docker exec mikopbx fail2ban-client unban 192.0.2.15
0
```

The number shown is the number of blocks that were lifted. The address in this example was not blocked, so it shows 0.

When you run under a Docker bridge network, every connection to the web interface appears to come from the Docker gateway. In that case, brute-force attempts on the web interface password are not blocked, and conversely, if someone keeps failing, the gateway address ends up blocked. If you expose the web interface to the Internet, use the configuration that attaches the container to the host network ([Network and Firewall](README.md)).
