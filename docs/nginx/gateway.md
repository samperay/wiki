# 4 · API routing and the green health check

Continue from [lesson 3](failure.md). Your pool on 8080 can send a request to either replica. The new listener on 8085 must send each URL to the **correct** service.

## How a location wins

For this flat configuration, an exact match wins immediately. Otherwise Nginx remembers the longest matching prefix. A `^~` prefix suppresses the regular-expression search when it is the longest match. Otherwise the first matching regular expression wins, falling back to the remembered prefix. Matching uses the normalized path, excluding query arguments.

## Build the gateway

```bash
cat > gateway.conf <<'NG'
server {
    listen 127.0.0.1:8085;
    server_name localhost;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $http_x_forwarded_proto;
    proxy_set_header X-Request-ID $request_id;
    location = /health { return 200 "gateway alive\n"; }
    location /api/ { proxy_pass http://127.0.0.1:8081/; }
    location /users/ { proxy_pass http://127.0.0.1:8082; }
    location / { return 404; }
}
NG
apply_lab
for path in health 'api/orders?limit=2' users/42 missing; do
    curl -sS -w 'HTTP %{http_code}\n' "http://127.0.0.1:8085/$path"
done
```

| Request | Expected result | Reason |
| --- | --- | --- |
| `/health` | 200, gateway alive | Local response |
| `/api/orders?limit=2` | A, `/orders?limit=2` | The URI `/` replaces the matching prefix |
| `/users/42` | B, `/users/42` | No URI in `proxy_pass`, so the original path survives this simple request |
| `/missing` | 404 | Explicit fallback |

The gateway forwards the incoming scheme header for the next lesson. A direct call without that header should show `proto=-`. Local clients can forge it. This listener is an isolated demonstration. In a real deployment restrict gateway callers to the trusted edge, overwrite client-supplied forwarding headers there and never authorize a caller using that header alone.

## Break the path without changing the status

```bash
cp gateway.conf good.gateway
sed -i 's|8081/;|8081;|' gateway.conf
apply_lab
curl -sS http://127.0.0.1:8085/api/orders
cp good.gateway gateway.conf
apply_lab
curl -sS http://127.0.0.1:8085/api/orders
```

The test server accepts both paths, so both requests return 200. The first body includes `/api/orders`. The second includes `/orders`. A real application registering only `/orders` could return 404. Check the upstream request line in `logs/a.log` before changing the application.

## Break one route

Confirm `ps -p "$A" -o args=` shows the lab process `backend.py A 8081` before stopping it.

```bash
kill "$A"
wait "$A" || true
for path in health api/orders users/42; do
    curl -sS -o /dev/null -w "$path %{http_code}\n" "http://127.0.0.1:8085/$path"
done
tail -3 logs/access.log
start_a
sleep 1
curl -fsS http://127.0.0.1:8085/api/orders
```

Expect **200, 502, 200**, followed by A responding after recovery. The health endpoint proves only that the gateway can answer locally. Use route-specific synthetic checks with safe requests and expected body assertions to measure actual service availability.

**Design exercise.** Add a second orders replica on paper. Where would the upstream group go? Which location would reference it? Explain why a healthy users service must never receive an orders request.

[Next · Add HTTPS and rotate a certificate →](https-lab.md) · [How Nginx processes a request](https://nginx.org/en/docs/http/request_processing.html)
