# Incoming routes: route calls that arrive on outside lines

Connecting a provider does not by itself decide where calls from outside go. Incoming routes decide the distribution: calls to the main number go to a voice menu, calls to the support number go to the support queue, and so on.

## The rule list and the default destination

Open "Incoming routes" in the menu. The list of rules is at the top, and "Default incoming route" is below it.

![The incoming routes screen. The top is the list of rules; the bottom is the destination for calls that match no rule](../images/screen-incoming-routes.png)

When a call arrives, MikoPBX checks the rules in the list from the top and hands the call to the destination of the first rule whose conditions match. If no rule matches, it follows the "Default incoming route" setting.

**In a new MikoPBX, the destination of the default incoming route is the sample employee (extension 201).** If you connect an outside line as it is, every incoming call that matches no rule goes to an extension that nobody uses. Before you connect an outside line, change it to a main employee or a voice menu. For "If none of the rules match", you can choose "Play media file", which plays audio, as well as "Transfer call".

## Create a rule

Press "Add new rule" and the rule form opens.

| Item | Contents |
|---|---|
| Provider | Which provider's incoming calls the rule applies to |
| Additional number (DID) | The called number. If empty, the rule applies to all numbers of that provider |
| Voice greeting | A sound file played before the call is handed to the destination |
| Call will be redirected to | The destination. Besides numbers such as those of employees, queues, and IVR menus, you can choose actions such as "Voicemail", "End call", and "Route to extension (match by DID)" |
| Time in seconds after which call will be routed to next priority rule | The number of seconds before the call moves on to the next rule when the destination does not answer |

When one contract has several phone numbers, create a rule for each number and enter that number in "Additional number (DID)".

## Check the flow of an incoming call

A rule was created that hands incoming calls from the provider "Example Telecom" to IVR menu 2020. When someone calls the main number from outside and presses 2 at the voice prompt, Carol's (206) phone rings. In the call history it looks like this.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/cdr?limit=1&src_num=501&disposition=ANSWERED' \
    | jq -c '.data.records[0] | {src_num, dst_num, did, disposition}, (.records[] | {dst_num, disposition, duration, from_account})'
{"src_num":"501","dst_num":"500","did":"500","disposition":"ANSWERED"}
{"dst_num":"2020","disposition":"NOANSWER","duration":9,"from_account":"SIP-TRUNK-FDB13588"}
{"dst_num":"206","disposition":"ANSWERED","duration":11,"from_account":"SIP-TRUNK-FDB13588"}
```

`src_num` is the caller's number, and `did` is the called number. The provider in this example uses three-digit numbers, so they appear as `501` and `500`, but on a real line a telephone number goes there. `from_account` tells you which provider the call came through.

## Order of the rules

Rules higher in the list are checked first. You can reorder them with the handle at the left edge, so put detailed rules that specify a number at the top and rules that take everything from a provider at the bottom.

If the destination does not answer and the seconds run out, the call moves on to the next rule. If nothing answers through the last rule, the call goes to the default incoming route.
