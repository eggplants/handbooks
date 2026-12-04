# API keys: call the REST API

On the morning ten new hires join, nobody wants to open the employee form ten times and save it each time. MikoPBX exposes most of what you can do in the web interface as a REST API. The web interface itself works by calling this API, so what you can do on the screen you can also do through the API.

## Create an API key

Calling the API requires an API key. Open "API keys" in the menu and press "Add API Key", and a form opens.

![The API key form. The key is generated automatically, and the table below sets the permissions for each resource](../images/screen-api-key-form.png)

| Item | Contents |
|---|---|
| Description | What the key is for. Shown in the list |
| API key | The automatically generated key. The buttons on the right regenerate and copy it |
| Network filter | Limits the sources that can use this key to the subnets defined in the firewall |
| Full access permissions | If on, all resources can be read and written |

**The key value can be seen only on this screen, before you save.** After you save, only the first and last few characters are shown. Copy it before saving and keep it in a safe place. If you forget to note it down, create a new one.

If you turn off "Full access permissions", you can choose "No access", "Read", or "Read and Write" for each resource in the table below. Give only what the purpose requires, for example only read access to the call history for a program that merely tallies calls.

## Call the API

The API URL is the address of the web interface with `/pbxcore/api/v3/` appended. You pass the key in the `Authorization` header. In the following examples, the key is stored in the environment variable `API_KEY`.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" http://127.0.0.1:8080/pbxcore/api/v3/employees \
    | jq -c '.data.data[] | {number, user_username}'
{"number":"204","user_username":"Alice"}
{"number":"205","user_username":"Bob"}
{"number":"202","user_username":"Brown Brandon"}
{"number":"206","user_username":"Carol"}
{"number":"203","user_username":"Collins Melanie"}
{"number":"201","user_username":"Smith James"}
```

If you call without a key, 401 is returned.

```console
$ curl -s http://127.0.0.1:8080/pbxcore/api/v3/employees | jq -c '{result, messages}'
{"result":false,"messages":{"error":["The user isn't authenticated."]}}
```

The response has the same shape for every resource. `result` is success or failure, `data` is the outcome, and `messages` holds error and supplementary messages.

## The shape of URLs

Resource URLs take three shapes.

| Shape | Example | Meaning |
|---|---|---|
| A collection of resources | `GET /employees`, `POST /employees` | Retrieve the list, and create a new item |
| A single item | `GET /employees/114`, `PATCH /employees/114`, `DELETE /employees/114` | Retrieve, partially modify, and delete |
| An operation that starts with `:` | `GET /sip:getStatuses`, `POST /system:reboot` | An operation that is not create, retrieve, modify, or delete |

`PUT` replaces a whole item, and `PATCH` changes only the fields you pass. If you only want to change one setting, use `PATCH`.

## Find out what APIs exist

Press "API Documentation" on the "API keys" screen and the API documentation built into MikoPBX opens. It lists every resource and parameter, and you can try calls right there. You can retrieve the same content in OpenAPI format.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    http://127.0.0.1:8080/pbxcore/api/v3/openapi:getSpecification \
    | jq -r '.info.title, .info.version, (.paths | length)'
MikoPBX REST API
3.0.0
275
```

The third line is the number of URLs, 275. Here are the ones you will use often.

| URL | Contents |
|---|---|
| `/employees` | Employees |
| `/call-queues`, `/ivr-menu`, `/conference-rooms` | Queues, IVR menus, conferences |
| `/sip-providers`, `/incoming-routes`, `/outbound-routes` | Providers and routes |
| `/cdr` | Call history |
| `/sip:getStatuses` | The registration state of extensions |
| `/pbx-status:getActiveCalls` | Calls in progress |
| `/general-settings` | General settings |

## When a write fails

If you rewrite settings in quick succession, you may get the following response.

```json
{"result":false,"messages":{"error":["SQLSTATE[HY000]: General error: 5 database is locked"]}}
```

This means the settings database is still in use for applying the previous change. If you wait a few seconds and send the same request again, it goes through. When a script writes in succession, make it check `result` and, on failure, wait and send again.

## Call with the web interface password

When you want to use the API with the login name and password of the web interface, for example before you have created an API key, obtain a token with `/auth:login`.

```console
$ curl -s -X POST http://127.0.0.1:8080/pbxcore/api/v3/auth:login \
    --data-urlencode login=admin --data-urlencode "password=$PBX_PASSWORD" \
    | jq -c '.data | {tokenType, expiresIn, login}'
{"tokenType":"Bearer","expiresIn":900,"login":"admin"}
```

Pass the `accessToken` in the response with `Authorization: Bearer`, just like an API key. The token expires in 15 minutes. For a program that keeps running, an API key, which does not expire, is more suitable.
