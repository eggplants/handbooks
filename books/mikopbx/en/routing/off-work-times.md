# Off-work times: switch incoming calls at night and on holidays

There is no point in letting a call to the main number ring at 9 p.m. on the phones of an empty office. You want to announce "Business is closed for today", or forward the call to the mobile phone of whoever is on duty. An off-work times rule switches the destination of incoming calls from outside lines while conditions of date, day of the week, and time are met.

It applies to incoming calls from outside lines and does not affect calls between extensions.

## Clean up the sample rules

A new MikoPBX comes with five sample rules.

| Sample rule | Condition |
|---|---|
| Early morning on weekdays | 0:00 to 9:00, Monday to Friday |
| Evening on weekdays | 18:00 to 23:00, Monday to Friday |
| Weekend | 0:00 to 23:00 on Saturday and Sunday |
| Two holiday examples | Specific dates in 2019 |

Each of them plays the sample audio and then hangs up. **They are enabled from the start, so unless you delete or fix them, calls on outside lines at any time other than 9:00 to 18:00 on weekdays are answered with the sample audio.** If the phones do not ring even though you configured the incoming routes correctly, suspect these rules first.

In the call history, a call handled by an off-work times rule has `outworktimes` as its destination.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" 'http://127.0.0.1:8080/pbxcore/api/v3/cdr?limit=1' \
    | jq -c '.data.records[0].records[] | {src_num, dst_num, did, disposition}'
{"src_num":"501","dst_num":"outworktimes","did":"500","disposition":"NOANSWER"}
```

## Create a rule

Open "Off-work times" in the menu and press "Add time interval".

![The off-work times form. On weekdays from 18:00 to 23:59, the registered audio plays](../images/screen-off-work-form.png)

There are three conditions, "Period", "Weekdays", and "Time period", and only the ones you fill in count. If you fill in only the days of the week and the time, the rule repeats every week. If you fill in only the period, it specifies particular dates.

| Item | Contents |
|---|---|
| Type | With "Time frames", the three items below set the condition. You can also choose "CalDAV", which uses an external calendar |
| Period | The start and end dates. Use it for days off that are decided by date, such as a year-end and New Year closure |
| Weekdays | The start and end days of the week |
| Time period | The start and end times |
| Incoming call action | What happens while the condition matches: play audio, or forward to a number |

A time range that crosses midnight, such as "from 18:00 on weekdays until 9:00 the next morning", is written as two rules: 18:00 to 23:59 and 0:00 to 9:00. The sample rules also keep the evening and the early morning as separate rules.

## Choose the action

"Incoming call action" has two actions.

- "Play audio file" plays the chosen sound file and ends the call. Use it for announcements about business hours.
- "Transfer call" hands the call to the chosen extension. The destination can be an employee, but also a queue or an IVR menu, so you can build a voice menu used only at night and switch to it. To route calls to the mobile phone of whoever is on duty, use an employee who has a registered mobile number as the destination.

## Apply to only some incoming routes

If you turn on "Apply only to specific incoming routes", a list of incoming routes appears, and you can choose the ones this rule applies to. Use this to distinguish, for example, a sales number that plays an announcement at night from a fault-reporting number that connects 24 hours a day. If it stays off, the rule applies to all incoming routes.

## Register holidays

Dates of Japanese holidays change from year to year, so if you register them one day at a time under "Period", you have to update them every year. If you choose "CalDAV" under "Type", fields for the calendar URL, user name, and password appear, and you can use an external calendar as the condition. If you manage your days off in a calendar, this takes less updating work.
