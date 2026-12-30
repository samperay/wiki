# 2 · Reverse proxy and load balancing

Continue in the shell from [lesson 1](first-request.md). The client knows one address. Nginx chooses a peer, opens a separate connection and relays the response. We will make that choice visible in both the body and access log.

## Build two observable backends

The same program runs twice. Each process reports its name, the URI it received and the forwarded scheme. A controlled delay lets you hold a connection open without slowing every request.

```bash
cat > backend.py <<'PY'
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import sys, time

name, port = sys.argv[1:]
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] == "/slow":
            time.sleep(3)
        proto = self.headers.get("X-Forwarded-Proto", "-")
        body = f"{name} path={self.path} proto={proto}\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

ThreadingHTTPServer(("127.0.0.1", int(port)), Handler).serve_forever()
PY
cat >> lab.sh <<'SH'
start_a() { python3 backend.py A 8081 >logs/a.log 2>&1 & A=$!; }
start_b() { python3 backend.py B 8082 >logs/b.log 2>&1 & B=$!; }
sample() {
    for i in {1..12}; do curl -fsS http://127.0.0.1:8080/pool/id; done | sort | uniq -c
}
SH
source lab.sh
start_a
start_b
sleep 1
curl -sS http://127.0.0.1:8081/id
curl -sS http://127.0.0.1:8082/id
```

Look for `A path=/id proto=-` and `B path=/id proto=-`. If either fails, inspect `logs/a.log` or `logs/b.log`. Resolve the direct failure before adding a proxy.

## Predict the upstream path

```bash
cat > pool.conf <<'NG'
upstream replicas {
    server 127.0.0.1:8081 max_fails=1 fail_timeout=5s;
    server 127.0.0.1:8082 max_fails=1 fail_timeout=5s;
}
NG
cp pool.conf baseline.pool
cat > routes.conf <<'NG'
location /pool/ {
    proxy_pass http://replicas/;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_connect_timeout 1s;
    proxy_read_timeout 5s;
    proxy_next_upstream error timeout;
    proxy_next_upstream_tries 2;
}
NG
apply_lab
curl -i 'http://127.0.0.1:8080/pool/orders?limit=2'
sample
tail -3 logs/access.log
```

The URI component `/` in `proxy_pass` replaces the matched `/pool/` prefix. Expect `path=/orders?limit=2 proto=http`. The query survives. With equal weights, one worker, sequential requests and healthy backends, expect roughly six responses from each. Confirm the peer ports in the log.

## Change one variable at a time

Run these Bash commands on the Ubuntu VM. Each candidate starts from the same baseline.

```bash
sed 's/8081 /8081 weight=3 /' baseline.pool > pool.conf
apply_lab
sample
sed '/upstream replicas {/a\    ip_hash;' baseline.pool > pool.conf
apply_lab
sample
sed '/upstream replicas {/a\    least_conn;' baseline.pool > pool.conf
apply_lab
curl -sS http://127.0.0.1:8080/pool/slow > slow.out &
slow_pid=$!
sleep 0.5
sample
wait "$slow_pid"
cat slow.out
cp baseline.pool pool.conf
apply_lab
```

| Policy | Expected evidence | Operational limitation |
| --- | --- | --- |
| Round robin | About 6 and 6 | Equal request counts can hide very different service times |
| Weight 3 to 1 | About 9 and 3 | Static weights describe relative capacity, not live CPU |
| IP hash | One peer for the loopback source | Many clients behind one NAT can cluster on one peer |
| Least connections | Most short requests favor the peer absent from `slow.out` while the slow request is active | An active connection is a proxy for work. It does not measure queue depth or CPU |

**Interpret the experiment.** If both peers share short requests in the last run, check the timestamps. Did the slow call finish before the sample? With no overlap, least connections can look like round robin. With several workers, shared upstream state also matters.

**Independent exercise.** Predict the effect of doubling both weights, then verify it. Record the ratio, the sample size and the conditions that make the comparison meaningful.

[Next · Diagnose hidden failures →](failure.md) · [Upstream reference](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)
