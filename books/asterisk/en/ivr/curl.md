# Calling an external service with `CURL()`

You want the caller to enter an account number, ask an in-house web service for the balance, and read it out. `CURL()` is a function that fetches a page over HTTP, and the dialplan can use the result as a value.

## The in-house web service

Run the following small web service (written with only the Python standard library) on port 8088 of the same machine as the PBX. Given an account number, it returns the name and the balance as JSON, and it returns 404 if the number does not exist.

```python
# /usr/local/bin/ivr-web.py
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

ACCOUNTS = {"1234": {"name": "Acme", "balance": 1200},
            "5678": {"name": "Example", "balance": 350}}

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        acct = ACCOUNTS.get(q.get("id", [""])[0])
        body = json.dumps(acct if acct else {"error": "not found"}).encode()
        self.send_response(200 if acct else 404)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

HTTPServer(("127.0.0.1", 8088), H).serve_forever()
```

```console
$ curl -s 'http://127.0.0.1:8088/account?id=1234'
{"name": "Acme", "balance": 1200}
$ curl -s -o /dev/null -w '%{http_code}\n' 'http://127.0.0.1:8088/account?id=0000'
404
```

## Calling it from the dialplan

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 950,1,Answer()
 same => n,Read(ACCT,beep,4,,1,5)
 same => n,NoOp(account ${ACCT})
 same => n,Set(RESP=${CURL(http://127.0.0.1:8088/account?id=${URIENCODE(${ACCT})})})
 same => n,NoOp(response ${RESP})
 same => n,Set(BAL=${JSON_DECODE(RESP,balance)})
 same => n,NoOp(balance ${BAL} name ${JSON_DECODE(RESP,name)})
 same => n,SayNumber(${BAL})
 same => n,Hangup()
```

- `Read(variable,prompt,maxdigits,options,attempts,timeout)`: accepts up to 4 digits of key input and puts them in `ACCT`.
- `${CURL(URL)}`: sends an HTTP GET to the URL and returns the body of the response.
- `${URIENCODE(...)}`: puts a value in a form that can go in a URL (encoding with `%` signs). Even if `&` or `?` gets into the input, the URL does not break.
- `${JSON_DECODE(variable,item)}`: extracts the value of an item from the JSON held in a variable.
- `SayNumber()`: reads out the balance as a number.

From alice's phone, call `950` and enter `1234`.

```console
$ bash -c "grep -E 'NoOp|Playing' /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", //; s/.*Playing //; s/ in new stack//'"
'beep.ulaw' (language 'en')
"account 1234")
"response {"name": "Acme", "balance": 1200}")
"balance 1200 name Acme")
'digits/1.ulaw' (language 'en')
'digits/thousand.ulaw' (language 'en')
'digits/2.ulaw' (language 'en')
'digits/hundred.ulaw' (language 'en')
```

The web service was queried with the `1234` that was entered, the JSON `{"name": "Acme", "balance": 1200}` came back, `balance` and `name` were extracted, and `1 thousand 2 hundred` (one thousand two hundred) was read out.

## Things to watch out for

- **`CURL()` stops the processing of the call until the response returns.** If the web service is slow or does not respond, the caller waits in silence. `Set()` short values (such as 3 seconds) for `CURLOPT(conntimeout)` (the connection timeout) and `CURLOPT(httptimeout)` (the response timeout).
- The body of the response is returned even on a 404. The web service above returns 404 and `{"error": "not found"}` when the number does not exist, but `CURL()` returns only the body and not the HTTP status. To tell errors apart, put an item in the body that shows success or failure, and check it in the dialplan.
- Do not put raw input into a URL. Pass it through `URIENCODE()`. Otherwise the caller can rearrange the URL and call a page you did not intend.
- For HTTPS APIs, do not disable the default of `CURLOPT(ssl_verifypeer)` (certificate verification).

If the read-out needs Japanese audio, mind the limitations in [Reading out dates, times, and numbers](../i18n/say.md). The Japanese `SayNumber()` cannot be used as it stands.

## Combining with recorded prompts

Record the prompts of an IVR in your own voice, as in [Building an auto attendant](../auto-attendant/build.md), and play them with `Background()` or `Playback()`. Leave only the parts that read out numbers or proper names to the `Say*` family of applications.
