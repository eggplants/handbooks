# Start MikoPBX with different ports

When you attach MikoPBX to the host network, the web interface uses the host's ports 80 and 443. If a web server runs on the same host, the ports collide and the web interface does not open. SSH also collides with the host's port 22. You can change these ports with environment variables.

## Add environment variables to `compose.yaml`

Add the ports you want to change to `environment:` in the `compose.yaml` of [Installing MikoPBX](../intro/install.md).

```yaml
# compose.yaml (the environment part)
    environment:
      - ID_WWW_USER=${ID_WWW_USER}
      - ID_WWW_GROUP=${ID_WWW_GROUP}
      - PBX_NAME=acme-pbx
      - PBX_TIMEZONE=Asia/Tokyo
      - SSH_PORT=2222
      - WEB_PORT=8080
      - WEB_HTTPS_PORT=8443
```

| Environment variable | Target | Default |
|---|---|---|
| `WEB_PORT` | Web interface and API (HTTP) | 80 |
| `WEB_HTTPS_PORT` | Web interface and API (HTTPS) | 443 |
| `SSH_PORT` | SSH | 22 |
| `SIP_PORT` | SIP | 5060 |
| `TLS_PORT` | SIP over TLS | 5061 |
| `RTP_PORT_FROM`, `RTP_PORT_TO` | RTP range | 10000, 10800 |
| `AMI_PORT` | AMI | 5038 |
| `AJAM_PORT`, `AJAM_PORT_TLS` | AJAM and ARI | 8088, 8089 |

## Recreate the container and restart once more

After you change the environment variables, recreate the container.

```console
$ ID_WWW_USER="$(id -u www-user)" ID_WWW_GROUP="$(id -g www-user)" docker compose up -d
 Container mikopbx Recreated 
 Container mikopbx Starting 
 Container mikopbx Started 
```

**At this point the ports have not changed yet.** The values of the environment variables are written to the settings database partway through startup, but in that startup the services come up with the old values. Wait for startup to finish, and then restart once.

```console
$ docker compose restart
 Container mikopbx Restarting 
 Container mikopbx Started 
```

After the restart, if you check the ports that are listening, they have the new numbers.

```console
$ docker exec mikopbx sh -c "ss -ltn | grep -E ':(80|443|8080|8443|2222) '"
LISTEN 0      511          0.0.0.0:8443      0.0.0.0:*   
LISTEN 0      1000         0.0.0.0:2222      0.0.0.0:*   
LISTEN 0      511          0.0.0.0:8080      0.0.0.0:*   
LISTEN 0      1000            [::]:2222         [::]:*   
```

Ports 80 and 443 are no longer used, and the web interface opens at `http://<host address>:8080`.

## Change them from the screen

You can also change the same ports on the "SIP", "AMI&ARI", "SSH", and "HTTP/HTTPS" tabs of "General settings". Values changed on the screen and values passed through environment variables go to the same settings database.

However, as long as you leave an environment variable in `compose.yaml`, its value is written back to the database at every startup. If you change 8080 to 9090 on the screen, it changes to 9090 on the spot. But at the next startup the database value is returned to 8080, and at the startup after that, the listening port also returns to 8080. To change a port that you pass through an environment variable, fix it in `compose.yaml`.

## When you change the SIP port

If you change the SIP port from 5060, brute-force attempts decrease, but you must match all the settings of the phones and the providers. Some contracts accept only port 5060 from the provider. Do not rely on changing ports for defense; harden with the firewall and intrusion protection ([Network and Firewall](../network/README.md)).
