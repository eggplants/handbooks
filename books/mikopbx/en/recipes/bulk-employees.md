# Register employees in bulk with `curl` and `jq`

You want to create extensions for three new hires in one go. The web interface can import CSV, but if you register repeatedly from an HR system or a list you keep, calling the REST API from a script is easier to build in. You call the API with `curl`, build the JSON to send with `jq`, and extract the parts you need from the response.

## Prepare a list

Prepare a file with the extension number, name, and email address separated by commas.

```text
207,Dave,dave@example.com
208,Erin,erin@example.com
209,Frank,frank@example.com
```

## Register one line at a time

Read the file one line at a time and `POST` it to `/employees`. Put an API key that allows reading and writing employees in the environment variable `API_KEY` ([API keys: call the REST API](../system/api-keys.md)).

```console
$ while IFS=, read -r number name email; do
    jq -n --arg n "$number" --arg u "$name" --arg e "$email" --arg s "$(openssl rand -base64 18)" \
      '{number: $n, user_username: $u, user_email: $e, sip_secret: $s}' \
    | curl -s -X POST -H "Authorization: Bearer $API_KEY" -H 'Content-Type: application/json' -d @- \
        http://127.0.0.1:8080/pbxcore/api/v3/employees \
    | jq -c '{result, id: .data.id, number: .data.number, messages}'
    sleep 3
  done < employees.csv
{"result":true,"id":"116","number":"207","messages":[]}
{"result":true,"id":"117","number":"208","messages":[]}
{"result":true,"id":"118","number":"209","messages":[]}
```

The role of each part is as follows.

| Part | Role |
|---|---|
| `IFS=, read -r number name email` | Splits a line at the commas and puts the pieces in three variables |
| `jq -n --arg …` | Builds JSON from the variables. Even if a name contains quotation marks or Japanese characters, it is escaped correctly |
| `openssl rand -base64 18` | Generates a random SIP password |
| `curl … -d @-` | Receives the built JSON from standard input and sends it |
| `jq -c '{result, …}'` | Shows only the result and the number from the response, on one line |
| `sleep 3` | Pauses to avoid failures when writing in succession |

The required fields are three: `number`, `user_username`, and `sip_secret`.

## Tell failures apart

When registration fails, `result` is `false` and `messages` holds the reason. If you specify a number that is already in use, the following response comes back.

```json
{"result":false,"messages":{"error":["Extension already occupied"]}}
```

A weak SIP password is also rejected.

```json
{"result":false,"messages":{"error":["Default password is being used","For security, password must have at least fair strength"]}}
```

After the script has run to the end, check whether any line had `result` as `false`.

## Check the result

List the registered employees in tab-separated form.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" http://127.0.0.1:8080/pbxcore/api/v3/employees \
    | jq -r '.data.data[] | [.number, .user_username, .user_email] | @tsv'
204	Alice	alice@example.com
205	Bob	bob@example.com
202	Brown Brandon	
206	Carol	carol@example.com
203	Collins Melanie	
207	Dave	dave@example.com
208	Erin	erin@example.com
209	Frank	frank@example.com
201	Smith James	
```

## Retrieve the password to enter on the phone

The passwords generated inside the script are not noted anywhere. When you set up a phone, retrieve the password from the API.

```console
$ curl -s -H "Authorization: Bearer $API_KEY" \
    'http://127.0.0.1:8080/pbxcore/api/v3/sip/207:getSecret' | jq -r '.data.secret'
```

The output is the password itself, so be careful when you run this where it stays on the screen or in history. If you hand it to a phone auto-provisioning mechanism, capture it in a variable and pass it straight to the next command.
