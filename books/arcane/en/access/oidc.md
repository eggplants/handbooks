# Single sign-on with OIDC

Your company already has an identity provider (Keycloak, Google Workspace, and so on). You do not want to add yet another user and password for Arcane. Arcane supports OIDC and automatically creates a user authenticated by the provider at their first login. It can also assign roles from the group information the provider returns.

Here, Dex (v2.45.1), an OIDC provider you can run locally, is used. Dex's "mock" connector does not ask for a password and lets a fixed user, Kilgore Trout, through as a member of the group `authors`.

## Register Arcane with the provider

On the provider side, register Arcane as a "client". You decide three things: the client ID, the client secret, and the redirect URI. The redirect URI is Arcane's URL with `/auth/oidc/callback` appended. Here, Dex was started with the following settings.

```yaml
issuer: http://10.89.77.2:18085/dex
storage:
  type: sqlite3
  config:
    file: /var/dex/dex.db
web:
  http: 0.0.0.0:18085
oauth2:
  skipApprovalScreen: true
staticClients:
  - id: arcane
    name: Arcane
    secret: arcane-oidc-secret-2026
    redirectURIs:
      - http://10.89.77.2:3552/auth/oidc/callback
connectors:
  - type: mockCallback
    id: mock
    name: Example
```

Arcane builds the redirect URI from the `Origin` header of the login request. If there is none, it decides in the order `X-Forwarded-Host` and `X-Forwarded-Proto`, then `Host`, and uses `ARCANE_APP_URL` only when none of them is present (confirmed in the source). If the URI differs by even one character from the one registered with the provider, the provider should refuse it (not tested with Dex). With the next command, check that Dex returns the configuration Arcane reads.

```console
$ curl -s http://10.89.77.2:18085/dex/.well-known/openid-configuration | jq -c '{issuer, authorization_endpoint, device_authorization_endpoint}'
{"issuer":"http://10.89.77.2:18085/dex","authorization_endpoint":"http://10.89.77.2:18085/dex/auth","device_authorization_endpoint":"http://10.89.77.2:18085/dex/device/code"}
```

## Configure Arcane

Configure it in the "OIDC" tab of "Authentication" in System. Turn on the "OIDC Authentication" switch, and enter the Client ID, Client Secret, and Issuer URL. When you give the Issuer URL, Arcane finds the authorization and token endpoints by itself from the provider's `/.well-known/openid-configuration`.

![The OIDC settings. Enter the Client ID, Client Secret, Issuer URL, Provider Display Name, Scopes, and Groups Claim](../images/screen-oidc-settings.png)

"Groups Claim" decides which claim Arcane reads the group information the provider returns from (default: `groups`).

In the CLI, pass `settings update` a JSON file with the settings. The authentication settings are in a different scope from the per-environment settings, so add `--scope authentication`.

```console
$ cat oidc.json
{"oidcClientId": "arcane", "oidcClientSecret": "arcane-oidc-secret-2026", "oidcIssuerUrl": "http://10.89.77.2:18085/dex", "oidcScopes": "openid email profile groups", "oidcProviderName": "Example", "oidcEnabled": "true"}
$ arcane-cli settings update --scope authentication --agent 0 -f oidc.json --yes

  ✓ Settings updated successfully
```

Watch out for four points.

- When you change the issuer URL, include the client secret in the same update. If you set them one at a time, it is refused with `Changing OIDC issuer URL requires re-entering the oidcClientSecret`. If you set `oidcEnabled` first, it is refused with `oidcIssuerUrl is required when oidcEnabled is on`. If you put them in one JSON, you do not have to care about the order
- Add `--agent 0`. Without it, the CLI sends the same update to all agents, and docker02's result is also listed in the output. The authentication settings exist only once, on the manager
- To receive group information, put the name the provider requires into the scopes (`groups` for Dex)
- If the provider's signing key changes, login can fail with `failed to verify signature`. When Dex was restarted with memory storage (so the signing key is recreated), login failed while Arcane still remembered the previous key. Restarting the manager fixed it. The Dex in the settings above saves its keys in a file, so it uses the same keys after a restart

Once it is configured, a button for the provider appears on the login screen. The name on the button is decided by the setting "Provider Display Name" (`oidcProviderName`).

![The login screen. Below the user name and password, "Or continue with" and a button for the OIDC provider, Example, appear](../images/screen-login-oidc.png)

## From login to the creation of the user

When you press the button, the browser goes from Arcane to the provider's login screen and comes back to Arcane.

![The flow of an OIDC login. The browser asks Arcane for the authorization URL, authenticates at the provider, and returns to Arcane with a code and a state. Arcane exchanges the code for a token and creates the user](../images/oidc-flow.svg)

Let's check the same flow without the screen. The following script does ① to ④, which the browser handles.

- ① and ②: Ask Arcane for the authorization URL (`POST /api/oidc/url`) and go from that URL to the provider. With the mock connector, authentication is done just by following the redirects
- ③: The provider returns to Arcane's callback URL with a `code` and a `state`
- ④: Pass the `code` and the `state` to Arcane (`POST /api/oidc/callback`)

⑤ (exchanging the `code` for a token) and ⑥ (creating the user and reassigning roles) are done by Arcane inside the call of ④.

```sh
B=http://10.89.77.2:3552/api
O=http://10.89.77.2:3552
rm -f /tmp/arc.cookies /tmp/dex.cookies
AU=$(curl -s -c /tmp/arc.cookies -X POST $B/oidc/url -H 'Content-Type: application/json' -H "Origin: $O" -d "{\"redirectUri\":\"$O/auth/oidc/callback\"}" | jq -r .authUrl)
LOC="$AU"
for i in 1 2 3 4 5; do
  OUT=$(curl -s -c /tmp/dex.cookies -b /tmp/dex.cookies -o /dev/null -w '%{http_code} %{redirect_url}' "$LOC")
  LOC=${OUT#* }
  echo "hop$i: ${OUT%% *} -> ${LOC%%\?*}"
  case "$LOC" in *auth/oidc/callback*) break;; esac
  case "$LOC" in http*) ;; *) LOC="http://10.89.77.2:18085$LOC";; esac
done
CODE=$(echo "$LOC" | sed -E 's/.*[?&]code=([^&]*).*/\1/'); STATE=$(echo "$LOC" | sed -E 's/.*[?&]state=([^&]*).*/\1/')
curl -s -b /tmp/arc.cookies -X POST $B/oidc/callback -H 'Content-Type: application/json' -H "Origin: $O" -d "{\"code\":\"$CODE\",\"state\":\"$STATE\"}" | jq -c '{success, user: .user.username, email: .user.email, name: .user.displayName, roles: [.user.roleAssignments[]?.roleId]}'
```

```console
$ sh oidc-login.sh
hop1: 302 -> http://10.89.77.2:18085/dex/auth/mock
hop2: 302 -> http://10.89.77.2:18085/dex/callback
hop3: 303 -> http://10.89.77.2:3552/auth/oidc/callback
{"success":true,"user":"kilgore","email":"kilgore@kilgore.trout","name":"Kilgore Trout","roles":[]}
```

The user `kilgore` was created with the email address and name the provider returned. It has no role.

```console
$ arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="kilgore") | [.username, .email, (.roleAssignments | length)] | @tsv'
kilgore	kilgore@kilgore.trout	0
```

A user without a role cannot do anything ([Users and permissions](README.md)).

## Assign roles from groups

Tie roles to the group values the provider returns. This tie is called a "Role Mapping". Set it in the "Role Mappings" tab of "Authentication" in System.

`arcane-cli admin oidc create` was refused with a 422 in 3.2.1 (it says `body.source` must be `manual` or `env`). The CLI sends an empty `source`. Create it with the API.

```console
$ arcane-cli admin oidc create --claim authors --role role_editor --agent 0 2>&1 | grep -o '"location":"[^"]*"'
"location":"body.source"
$ curl -s -X POST localhost:3552/api/oidc/mappings -H "X-API-Key: $(cat ~/arcane-key)" -H 'Content-Type: application/json' -d '{"claimValue": "authors", "roleId": "role_editor"}' | jq -c '{success, claim: .data.claimValue, role: .data.roleId, source: .data.source}'
{"success":true,"claim":"authors","role":"role_editor","source":"manual"}
```

A mapping is applied at every login. If you log in again, `kilgore` gets `role_editor`. That the mapping's own `source` is `manual` shows that it was created by hand. The "SOURCE" column of a role assignment becomes `oidc` because the role came from the provider's group.

```console
$ sh oidc-login.sh | tail -1
{"success":true,"user":"kilgore","email":"kilgore@kilgore.trout","name":"Kilgore Trout","roles":["role_editor"]}
$ arcane-cli admin roles assignments $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="kilgore") | .id')

┌─────────────┬────────┬────────┬──────────────────┐
│ ROLE        │ SCOPE  │ SOURCE │ CREATED          │
├─────────────┼────────┼────────┼──────────────────┤
│ role_editor │ global │ oidc   │ 2026-12-10 00:24 │
└─────────────┴────────┴────────┴──────────────────┘
```

When the mapping was deleted and the user logged in again, the role that had been attached was removed at login.

```console
$ arcane-cli admin oidc delete $(arcane-cli admin oidc list --json | jq -r '(if type=="object" then (.data // .) else . end)[0].id') --yes

  ✓ OIDC mapping deleted
$ sh oidc-login.sh | tail -1
{"success":true,"user":"kilgore","email":"kilgore@kilgore.trout","name":"Kilgore Trout","roles":[]}
$ arcane-cli admin roles assignments $(arcane-cli admin users list --json | jq -r '(.data // .)[] | select(.username=="kilgore") | .id')

  No role assignments for user ccc7e19c-9839-4b6c-9000-f6e4c885f44b
```

What is replaced at every login is only the `oidc` assignments. An assignment attached by hand with `roles assign` is kept separately as `manual` and is not changed by this replacement (confirmed in the source).

You can also decide mappings with an environment variable. Pass a JSON array to `ARCANE_OIDC_ROLE_MAPPINGS`. If you include `environmentId`, the role applies only to that agent.

```json
[
  {"claimValue": "authors", "roleId": "role_editor"},
  {"claimValue": "ops", "roleId": "role_deployer", "environmentId": "<agent ID>"}
]
```

Mappings decided by the environment variable are recreated exactly as written at every startup. They cannot be edited or deleted from the screen or the API (confirmed in the source). Arcane does not recreate mappings made on screen.

## Notes on the settings

- Enabling `oidcMergeAccounts` ("Link OIDC with Existing Accounts") ties an OIDC login to the local account with the same email address. Do this only when you can trust the email address the provider returns. Not tested
- For `authLocalEnabled` ("Local Authentication"), the screen says "Keep enabled as a fallback." If you disable it, you cannot log in when the provider is down. Disable it only after you have confirmed that you can get in through the provider. Not tested
- On a terminal without a browser, `arcane-cli auth login` logs in with OIDC device authorization. This works only when the provider has a device authorization endpoint. Not tested
