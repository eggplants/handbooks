# Extensions: set up numbers and forwarding

A call that arrives while Bob is away from his desk keeps ringing and then drops. The caller can only try again or give up. Besides assigning an extension number, the employee settings let you decide where unanswered calls go.

The employee form is divided into three tabs. You used "General settings" in [Create extensions and make a call](../basics/first-call.md). This page covers the other two, "Routing settings" and "Monitoring", along with "Advanced settings".

## Set where calls go when nobody answers

The "Routing settings" tab lists three forwarding conditions.

![The "Routing settings" tab of an employee, set to forward to Alice if the call is not answered within 10 seconds](../images/screen-employee-routing.jpg)

| Condition | On the screen | Default |
|---|---|---|
| The phone rings but nobody answers | "Within seconds trying to get through to the main number, then redirect to" | 45 seconds. The destination is empty |
| The employee is on a call | "If the main number is busy, redirect the call to" | Empty |
| The phone is not registered | "If the main number is not available, redirect the call to" | Empty |

For the destination you can choose anything that has a number, such as an employee, a queue, or an IVR menu. If you leave it empty, the call is not forwarded.

Set Bob (205) to forward to Alice (204) if he does not answer within 10 seconds, and call 205 from Carol (206). Bob's phone rings for 10 seconds, and then Alice's phone rings. The call history records this call as two legs.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" 'http://127.0.0.1:8080/pbxcore/api/v3/cdr?limit=1' \
    | jq -c '.data.records[0].records[] | {src_num, dst_num, disposition, duration}'
{"src_num":"206","dst_num":"205","disposition":"NOANSWER","duration":10}
{"src_num":"206","dst_num":"204","disposition":"ANSWERED","duration":14}
```

`$API_KEY` holds an API key created in the web interface ([API keys: call the REST API](../system/api-keys.md)).

## Forward to a mobile phone

If you enter a number in "Mobile number" on the "General settings" tab, you can choose that number as a forwarding destination, just like an extension. Forwarding to a mobile phone is a call placed on an outside line, so a provider and an outgoing route must be configured ([Outgoing routes: route calls to outside lines](../routing/outbound-routes.md)).

## Advanced settings

Open "Advanced settings" below the "General settings" tab, and the items that relate to the connection with the phone appear.

| Item | Contents |
|---|---|
| Transport Protocol | The connection method the phone uses. Choose from `udp,tcp` (automatic choice between UDP and TCP; the default), `udp`, and `tcp`. TLS is deprecated and not offered. To connect over TLS, set the phone's username to "number-TLS", such as `204-TLS` |
| Network filter | Limits the sources from which this extension can register to the subnets defined in the firewall |
| Record all employee calls | Whether to record this employee's calls. It matters when recording is enabled in the global settings |
| Accept multiple simultaneous calls | Whether to ring for the next incoming call even during a call. With the default, off, a call that arrives during a call is treated as busy and goes to the destination for when the employee is busy |
| DTMF Mode | How digits pressed during a call are sent. Change it when the default `auto` causes problems |
| Additional PJSIP attributes | Adds arbitrary lines to this extension's definition in the generated `pjsip.conf` |

For an extension that is never meant to register from outside the company, limit it to the internal subnets with "Network filter". Then even if the password leaks, nobody can register that extension from outside ([Network firewall: allow traffic subnet by subnet](../network/firewall.md)).

## Check the registration state

The "Monitoring" tab shows the current state of the extension. "Active devices" shows the type and address of the registered phones, and "Connection history" shows the registration state over the past 24 hours. "Security" lists authentication failures for this extension, one row per source address. If failures keep coming from an address where you never set up a phone, someone is trying passwords.

## Register in bulk

From the arrow to the right of "Add new employee" in the list of employees, you can choose "Import from CSV", "Export to CSV", and "Download template". When there are many people, fill in the template and import it, or use the REST API ([Register employees in bulk with `curl` and `jq`](../recipes/bulk-employees.md)).
