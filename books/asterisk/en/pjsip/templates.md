# Sharing settings with templates

With two extensions, writing the `endpoint`, `auth`, and `aor` for each is no trouble. With ten or fifty, you repeat twenty-odd nearly identical lines, changing only the name and the password. Mistakes increase too. `pjsip.conf` has templates, which let you write the common part once, and a wizard, which creates one extension from one section.

## `(!)`: create a template

Adding `(!)` after a section name makes the section a template. A template does not become an object itself. It is the source that other sections inherit from with `(template-name)`.

```ini
; /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0

[endpoint-internal](!)
type=endpoint
context=internal
disallow=all
allow=ulaw

[aor-phone](!)
type=aor
max_contacts=1
qualify_frequency=30

[alice](endpoint-internal)
auth=alice
aors=alice

[alice](aor-phone)

[alice]
type=auth
auth_type=userpass
username=alice
password=alice-pass

[bob](endpoint-internal)
auth=bob
aors=bob

[bob](aor-phone)

[bob]
type=auth
auth_type=userpass
username=bob
password=bob-pass
```

`[endpoint-internal](!)` collects the options common to the extensions (the context and the codecs). `[alice](endpoint-internal)` inherits them and adds the options that belong to alice alone (`auth` and `aors`). `type` is inherited from the template too, so the `[alice]` section does not need `type=endpoint`. Only `auth` has no options that can be shared, so it does not use a template.

The result of inheriting is the same as writing everything out.

```console
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show endpoint alice' | grep -E '^ (allow|auth|aors|context) '
 allow                              : (ulaw)
 aors                               : alice
 auth                               : alice
 context                            : internal
$ asterisk -rx 'pjsip show aor alice' | grep -E '^ (max_contacts|qualify_frequency) '
 max_contacts         : 1
 qualify_frequency    : 30
```

## `type=wizard`: create an extension from one section

`type=wizard` creates an `endpoint`, an `aor`, and an `auth` from one section. You write the options of the objects it creates with prefixes such as `endpoint/`, `aor/`, and `inbound_auth/`. The wizard configuration goes in `pjsip_wizard.conf`.

```ini
; /etc/asterisk/pjsip_wizard.conf
[carol]
type=wizard
transport=transport-udp
accepts_auth=yes
accepts_registrations=yes
has_hint=yes
hint_context=internal
hint_exten=300
hint_application=Dial(PJSIP/carol)
inbound_auth/username=carol
inbound_auth/password=carol-pass
aor/max_contacts=1
aor/qualify_frequency=30
endpoint/context=internal
endpoint/disallow=all
endpoint/allow=ulaw
```

The first eight options (`type` through `hint_application`) belong to the wizard itself. `accepts_auth=yes` creates the authentication object, and `accepts_registrations=yes` creates an `aor` that accepts registrations from phones. The rest are passed unchanged to the object named by the prefix. `has_hint=yes` also creates, in the dialplan, a hint that represents the state of the extension (covered in the chapter on device states) and an application to execute when the number in `hint_exten` is dialed.

```console
$ asterisk -rx 'module reload res_pjsip_config_wizard.so'
Module 'res_pjsip_config_wizard.so' reloaded successfully.
$ asterisk -rx 'pjsip show endpoints' | grep -E '^ Endpoint:'
 Endpoint:  <Endpoint/CID.....................................>  <State.....>  <Channels.>
 Endpoint:  alice                                                Unavailable   0 of inf
 Endpoint:  bob                                                  Unavailable   0 of inf
 Endpoint:  carol                                                Unavailable   0 of inf
$ asterisk -rx 'dialplan show 300@internal'
[ Context 'internal' created by 'pbx_config' ]
  '300' =>          hint: PJSIP/carol                             [res_pjsip_config_wizard]
                    1. Dial(PJSIP/carol)                          [res_pjsip_config_wizard]

-= 1 extension (2 priorities) in 1 context. =-
```

The extension `carol` now exists, and `300` has joined the `internal` context. The number is assigned even though `extensions.conf` has no `exten => 300,...`.

Besides extensions, which are on the accepting side toward phones (`accepts_*`), the wizard can also create the configuration of the sending side toward an outside line provider (`sends_auth`, `sends_registrations`, `remote_hosts`). [Registration trunks](../trunks/registration.md) uses a wizard for an outside line.

## Overriding inherited options

If a child section has an option with the same name as an inherited one, the value changes. How it changes depends on the option, though. To check, create three extensions from the template `endpoint-base`.

```ini
[endpoint-base](!)
type=endpoint
disallow=all
allow=ulaw
context=internal

[endpoint-wide](!,endpoint-base)
allow=alaw
context=wide

[demo-wide](endpoint-wide)
auth=demo
aors=demo

[demo-add](endpoint-base)
context=other
allow=g722
auth=demo
aors=demo

[demo-replace](endpoint-base)
disallow=all
allow=g722
auth=demo
aors=demo
```

```console
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show endpoint demo-wide' | grep -E '^ (allow|context) '
 allow                              : (ulaw|alaw)
 context                            : wide
$ asterisk -rx 'pjsip show endpoint demo-add' | grep -E '^ (allow|context) '
 allow                              : (ulaw|g722)
 context                            : other
$ asterisk -rx 'pjsip show endpoint demo-replace' | grep -E '^ (allow|context) '
 allow                              : (g722)
 context                            : internal
```

An option with a single value, such as `context`, is replaced by the value in the child (`demo-add` has `other`). **An option that can be written more than once, such as `allow`, is added to and not replaced.** The `allow` of `demo-add` becomes `(ulaw|g722)`: the inherited `ulaw` plus `g722`. To discard the inherited codecs and replace them, write `disallow=all` in the child before `allow` (`demo-replace`). For a template to inherit from another template, list the parent after `!`, as in `[endpoint-wide](!,endpoint-base)`. In this example, the `wide` of the child overrides `context`, and `alaw` is added to `allow` (`demo-wide`).
