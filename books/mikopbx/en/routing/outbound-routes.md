# Outgoing routes: route calls to outside lines

When someone dials `0312345678` from an extension's phone, MikoPBX can tell that it is not an extension number, but it does not know which provider to hand it to. An outgoing route is a rule that looks at the shape of the dialed number, picks a provider, and, if necessary, rewrites the number before handing it over.

![A dialed number is checked against the conditions of the rules in order, and the matching rule's conversion is applied before it goes to the provider](../images/outbound-match.svg)

Without any outgoing route, you cannot place calls on outside lines. Registering a provider alone does not decide which numbers go to it.

## Create a rule

Open "Outgoing routes" in the menu and press "Add new rule". The form has three parts: "Rule triggers if", "Transform number", and "Direct call".

![The outgoing route form. A number that starts with 9 followed by 3 more digits is handed to the provider with its first digit removed](../images/screen-outbound-route-form.png)

| Part | Item | Contents |
|---|---|---|
| Rule triggers if | Number begins with | The leading digits of the number. A regular expression can also be written here |
| Rule triggers if | Rest of number consists of specified digit count | The number of digits that follow the leading digits. `-1` means any number of digits |
| Transform number | Before starting call, trim | The number of digits to remove from the start of the number before handing it to the provider |
| Transform number | then add at beginning | The digits to put at the start of the number after the removal |
| Direct call | via provider | The provider used for the call |

The two condition items together form a single pattern. "Starts with `9`, then 3 more digits" matches `9501`, but not `95012` or `8501`.

## Add a prefix for outside calls

The convention "press 9 first when calling an outside line" can be built from a condition and a conversion. The rule in the figure above matches a 4-digit number that starts with `9`, removes the leading `9`, and then hands the number to the provider.

Looking at the channels when `9501` is dialed from Alice's (204) phone, `501` is what is passed to the provider.

```console
$ docker exec mikopbx asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)             
PJSIP/204-00000015                                               9501@SIP-TRUNK-FDB13588-22-outgo Up      Dial(PJSIP/501@SIP-TRUNK-FDB13
PJSIP/SIP-TRUNK-FDB13588-00000016                                (None)                           Up      AppDial((Outgoing Line))      
2 active channels
1 active call
17 calls processed
```

`Dial(PJSIP/501@SIP-TRUNK-…` in the first line is the converted number and the provider. The call history keeps `9501` as it was dialed.

## Match Japanese phone numbers

Japanese telephone numbers start with `0`, and landlines and mobile phones have different lengths. If you use `-1`, which ignores the length, one rule can accept them all.

| Purpose | Number begins with | Remaining digits | Example numbers that match |
|---|---|---|---|
| All domestic numbers | `0` | `-1` | `0312345678`, `09012345678` |
| Mobile phones only | `0[789]0` | `8` | `09012345678` |

**Whether you can call emergency numbers depends on your contract with the provider.** Some IP telephony services cannot call Japan's emergency numbers, 110 and 119. Before you create rules, check the provider's documentation. If you only have lines that cannot make these calls, tell your users.

The sample rule that comes with MikoPBX hands 11-digit numbers that start with `7` or `8` to "Demo provider", and it does not match Japanese numbers. You do not use it, so you can delete it.

## Rule order and backup lines

A dialed number is checked against the rules from the top of the list, and is handed to the provider of the first rule whose conditions match. If you place two rules with the same condition and different providers one after the other, the lower rule is tried when the upper one fails to place the call, so it works as a backup line.

Outgoing routes apply to all employees in the same way. If you want to give different people different routes, as in "international calls for only some people", use a module that divides employees into groups ([Module marketplace: add features](../modules/marketplace.md)).
