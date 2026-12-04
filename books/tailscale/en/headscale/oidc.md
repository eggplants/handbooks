# Logging in with OIDC

As users multiply, having an administrator run `headscale auth register` for every node registration becomes unsustainable. If you have an identity provider that supports OpenID Connect (OIDC), such as Google Workspace or Keycloak, users can log in with their accounts there and register nodes themselves.

headscale obtains its settings automatically through OIDC Discovery, supports PKCE, and can restrict users by domain, email address, or group.

**The contents of this section were not verified by running them.** No identity provider was available, so the explanation is based on the headscale documentation.

## Basic settings

Write the identity provider's details in the `oidc` section of the headscale configuration.

```yaml
oidc:
  issuer: "https://sso.example.com"
  client_id: "headscale"
  client_secret: "generated-secret"
```

On the identity provider's side, create a confidential client and register headscale's `https://<headscale address>/oidc/callback` as the redirect URI. The documentation recommends enabling PKCE on both sides and using the `S256` method.

```yaml
oidc:
  pkce:
    enabled: true
```

## Restricting users

By default, anyone who authenticates successfully at the identity provider can register. You can restrict this with the following filters. If you write several, a user must satisfy all of them.

| Key | Description |
|---|---|
| `allowed_domains` | Users whose email address domain matches |
| `allowed_users` | Users whose email address is in the list |
| `allowed_groups` | Users whose group in the `groups` claim matches. `scope` must include `groups` |

`allowed_domains` and `allowed_users` require a verified email address. For an identity provider that does not send the verified flag, set `email_verified_required: false`.

## Node lifetime

A node registered through OIDC needs to reauthenticate once the `node.expiry` period has passed. With `oidc.use_expiry_from_token: true`, the period follows the expiry of the access token that the identity provider issues. Access tokens expire quickly, so unless you lengthen them on the identity provider's side, reauthentication becomes frequent. To expire a node immediately, use `headscale nodes expire`.

## Referring to users in the policy

In the policy you can refer to an OIDC user by email address, user name, or provider identifier. To refer to a user in the policy, the name must contain exactly one `@`. If the user name contains no `@`, write it with `@` added at the end.

**OIDC groups cannot be used in the policy.** You can restrict who may register with `allowed_groups`, but group membership is not reflected in the `group:` definitions.
