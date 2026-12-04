# Mail and notifications: report missed calls

A call that arrives while you are away from your desk is easy to miss if the only trace is in the phone's history. MikoPBX can notify the person by email about calls they could not answer. Sending requires an SMTP server, and the "Mail and notifications" screen is where you set up that connection.

## Set up sending

The screen is divided into two tabs, "General Settings" and "SMTP Settings". First set up the mail server on the "SMTP Settings" tab.

| Item | Contents |
|---|---|
| Authentication Type | "Username and Password" or "OAuth2 (recommended)" |
| SMTP Host, SMTP Port | The address and port of the server used for sending |
| SMTP Username, SMTP Password | The credentials for logging in to the server |
| Encryption Type | The method that encrypts the connection with the server |
| Verify Server Certificate | Whether to verify the server's certificate |
| Sender Address, Sender Name | The sender's email address and display name |

Gmail and Microsoft mail often restrict sending with a password. In that case, choose "OAuth2 (recommended)" and enter the client ID and the client secret that the service issued.

After you configure it, send a test email from "Testing Mail Settings" on the screen to check. You can do the same with the API.

```console
$ curl -s -X POST -H "Authorization: Bearer $API_KEY" -H 'Content-Type: application/json' \
    -d '{"to":"admin@example.com"}' \
    http://127.0.0.1:8080/pbxcore/api/v3/mail-settings:sendTestEmail | jq -c '.messages'
{"success":["Email sent successfully → admin@example.com"]}
```

## Choose the kinds of notification

On the "General Settings" tab, turn on "Enable Notifications" and choose the notifications to send.

| Notification | Sent to |
|---|---|
| Send missed call notifications | The email address of the employee who could not answer the call |
| Send voicemail notifications | The email address of the employee who received the voicemail |
| Send login notifications | Tells the administrator that someone logged in to the web interface |
| Send system notifications | Tells the administrator about the state of the system, such as low free disk space |

Missed call notifications go to the employee's "Email address". For a call from Alice (204) that Bob (205) did not answer, the subject of the email that reached Bob was as follows.

```text
Missed Call 204 (Alice)
```

The body gives the number and name of the caller and the time of the call. For a missed call from an outside line, if the employee who could not answer has no email address registered, the notification goes to the address set in "Common Email for Missed Call Notifications".

"System Administrator Email" is where system notifications and login notifications are sent. A sample address is entered, so change it to your own.

## Voicemail

As an employee's forwarding destination you can choose "Voicemail" as well as an extension or a queue. For a call forwarded to voicemail, the caller leaves a message after an announcement. The recording is designed to be delivered as an email attachment, so if you use voicemail, first finish the sending settings on this screen and confirm that the test email arrives.
