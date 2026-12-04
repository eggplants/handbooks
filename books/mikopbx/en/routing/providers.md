# Telephony providers: connect to outside lines

When you sign a contract with a provider, you are given a server to connect to, a user name, and a password. Register these in MikoPBX and the outside line is ready to use.

On "Telephony providers" in the menu, there are two buttons, one for each connection method. "Connect SIP" is for ordinary SIP providers, and "Connect IAX" is for IAX2 providers, which connect Asterisk servers to each other. This page covers SIP.

## Register a provider

Press "Connect SIP" and the registration form opens.

![The SIP provider form. The registration state with the provider is shown at the top right](../images/screen-provider-form.png)

| Item | Contents |
|---|---|
| Provider name | The name shown in lists and in the choice of rules |
| Account type | Which side registers with the other, MikoPBX or the provider. Explained below |
| Provider server address | The host name or IP address to connect to |
| Login | The user name you were given by the provider |
| Password | The password you were given by the provider |

## Choose the account type

The account type decides how the connection with the provider is set up.

| On the screen | Behavior | When to use it |
|---|---|---|
| Outgoing registration | MikoPBX registers with the provider's server | Ordinary IP telephony services. The default |
| Incoming registration | The provider registers with MikoPBX | A setup in which the other party's equipment connects to MikoPBX |
| No registration | No registration; the other party is identified by IP address | Lines between fixed IP addresses, and connections between PBXs |

With "Incoming registration" and "No registration", the other party connects to MikoPBX. When you use either of them, limit the addresses from which connections are accepted to the provider's, using "Network filter" under "Advanced settings".

## Check that registration succeeded

After you save and wait a few seconds, the state appears at the top right of the form and in the list. If registration succeeded, it shows a green "Registered".

![The list of providers. A provider that has registered is shown with a green circle and "Registered"](../images/screen-providers-list.png)

With a command, you can check Asterisk's list of registrations.

```console
$ docker exec mikopbx asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 SIP-TRUNK-FDB13588-REG/sip:sip.example.com:5060         SIP-TRUNK-FDB13588-REG-AUTH  Registered        (exp. 101s)

Objects found: 1
```

`Registered` means that registration succeeded. If it stays `Rejected`, the user name or password is wrong, or the request is not reaching the server. `SIP-TRUNK-FDB13588` is the ID of this provider, and it appears under this name in the call history and in the logs.

A failed registration is retried after an interval. According to the Asterisk log, it retries after 300 seconds when authentication is rejected, and after 45 seconds when the other side does not respond. How to read the logs is explained in [System logs: find the cause of a problem](../maintenance/system-logs.md).

## Sample provider

The "Demo provider" in the list is a sample, and it is disabled. The sample incoming and outgoing routes refer to it, so if you do not use it, delete it together with those rules.

## Advanced settings

Open "Advanced settings" and the items for absorbing differences between providers appear. You need them only when the provider's instructions specify something.

| Item | When you need it |
|---|---|
| SIP connection port, Transport Protocol | When you connect by something other than UDP on port 5060 |
| Outbound proxy | When you are told to go through a server other than the one you connect to |
| Additional provider addresses | When the provider sends incoming calls from several addresses |
| DID source | Which SIP header to read the called number from |
| CallerID source | Which SIP header to read the caller's number from |
| Additional PJSIP attributes | Adds arbitrary lines to the generated configuration |

"DID source" matters when one contract covers several phone numbers. An incoming route can split calls by the called number (DID), but the header that carries the number differs between providers. If a rule that splits by number does not work, check this item.
