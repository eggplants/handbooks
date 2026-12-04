# General settings: set PBX-wide defaults

"General settings" is a large screen divided into ten tabs. You do not need to understand all of it before you start. The items worth checking at installation are limited, so this page lists the key points tab by tab.

![The "General settings" screen. The tabs on the left switch between kinds of settings](../images/screen-general-main.png)

## Main

| Item | Contents |
|---|---|
| PBX system name | The name that appears on the login screen and in notification emails |
| Language of system audio messages | The language of the standard voice prompts. Japanese becomes selectable once you install the language pack ([Module marketplace: add features](../modules/marketplace.md)) |
| Maximum length of internal numbers | The upper limit on the number of digits of an extension number. The default is 3 digits |
| Allow incoming calls from any servers | Whether to accept incoming SIP calls from parties that are not registered. Off by default |
| Restart PBX every night | Restarts automatically at night |
| Send crash information to developers | Sends information about abnormal termination to the developers. On by default |

**Decide "Maximum length of internal numbers" first, because it shapes your numbering plan.** An employee's extension number can have at most this many digits. If you start operating with 3 digits and later try to move to 4-digit extensions, you end up fixing everything from phone settings to the numbers printed on business cards.

Turn off "Send crash information to developers" in an environment where you do not want information to leave.

## Call recording

"Call Recording" is the recording of calls on outside lines, and "Recording internal conversations" is the recording of calls between extensions. Both are on by default. In the two fields below them, you can set audio that announces that the call is being recorded, one for incoming and one for outgoing calls.

## Call transfers

This tab lists the codes for operations you perform with the phone's keys during a call.

| Operation | Default | How to use it |
|---|---|---|
| Blind transfer | `**` | During a call, press `**` and the destination number. The other party is connected to the destination immediately |
| Attended transfer | `##` | During a call, press `##` and the destination number. After you talk with the destination, when you hang up the other party is connected |
| Intercept an incoming call | `*8` | Pick up, on your own phone, the call that is ringing on someone else's phone |
| Call parking | `800` | Park a call temporarily. A parked call is given a number from 801 to 820, and you retrieve it by dialing that number from another phone |

When Bob (205), who is talking with Alice (204), presses `**206`, Alice is connected to Carol (206). The call history keeps a leg with Bob and a leg with Carol.

If the phone itself has a transfer button, you may use that instead. The codes here exist so that the same operations can be performed on phones and softphones that have no such button.

## SIP

You can change the SIP ports (5060 by default, and 5061 for TLS) and the RTP port range (10000 to 10800 by default). Match the firewall and router forwarding settings to the values here.

"Registration duration settings" is the interval at which phones renew their registration. By default they renew every 120 seconds.

## Audio/video codecs

You arrange the audio formats used for calls in order of priority. The higher an item is, the higher its priority. Of the formats that the other party's phone or provider supports, the topmost is used. G.711 (μ-law in Japan), which has the same quality as a landline, works with any party.

## AMI&ARI, SSH, HTTP/HTTPS

These tabs decide the ports of the connection points through which outside parties reach MikoPBX, and whether each is enabled.

| Tab | Items |
|---|---|
| AMI&ARI | Whether to use AMI, AJAM, and ARI, and their ports ([AMI and ARI: control Asterisk from external programs](ami-ari.md)) |
| SSH | The SSH port, whether to allow login with a password, and the registration of public keys |
| HTTP/HTTPS | The web interface ports, redirection to HTTPS, and the HTTPS certificate |

At first, the HTTPS certificate is a self-signed one that MikoPBX created itself. To use a proper certificate, paste the certificate and private key into "HTTPS public key" and "HTTPS private key" on this tab, or use a module that obtains one from Let's Encrypt.

## Web interface password

Change the login name and password of the web interface ([Log in to the web interface](../basics/login.md)). Passkeys are also registered here, but a passkey can be used only when you open the web interface by a domain name.

## System settings deletion

This deletes all settings, call history, recordings, and installed modules, and returns the system to its initial state. To confirm, you must type the phrase shown on the screen. **What you delete cannot be restored.** Before you run it, save your data using the method in [Backup: save the settings and data](../maintenance/backup.md).
