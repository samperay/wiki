# 3 · Diagnose retries, 502 and 504

Continue from [lesson 2](balance.md) with both processes running. A green availability graph can hide a failing replica. Observe a failed attempt and the final response for the **same** request.

## Read the clock correctly

| Field or setting | Measures | Diagnostic use |
| --- | --- | --- |
| `proxy_connect_timeout` | Time allowed to establish the upstream connection | A refusal can arrive immediately |
| `proxy_send_timeout` | Idle interval between writes to the upstream | Investigate an upstream that stops reading |
| `proxy_read_timeout` | Idle interval between reads from the upstream | A streaming response can last longer than this |
| `$upstream_header_time` | Time until upstream response headers | Compare with connect time to isolate delay after connection |
| `$upstream_response_time` | Elapsed upstream attempt | Compare attempts in the same order as their addresses |
| `$request_time` | Total time from initial client bytes through response logging | Includes client transfer time and retries |

## Experiment A · Hide one failed peer behind a 200

Use the same shell. Before stopping a process check that its command matches the lab. Stop if the PID is missing or belongs to something else.

```bash
ps -p "$B" -o pid,args
```

After confirming `backend.py B 8082`, run the following.

```bash
kill "$B"
wait "$B" || true
for i in {1..4}; do curl -sS http://127.0.0.1:8080/pool/id; done
tail -4 logs/access.log
tail -5 logs/error.log
```

Look for an entry similar to this abbreviated example.

```text
status=200 peer="127.0.0.1:8082, 127.0.0.1:8081" result="502, 200"
```

B refused the connection. Nginx could try A because the GET was eligible, no response bytes had been sent to the client and the two-attempt limit allowed one more attempt. The passive failure setting temporarily excludes B after one qualifying failure. Waiting five seconds makes B eligible for a future attempt. It does not prove recovery.

## Experiment B · Isolate refusal from delay

Use a single destination with retries off. This removes peer selection as a variable.

```bash
cp routes.conf balanced.routes
cat >> routes.conf <<'NG'
location /probe/ {
    proxy_pass http://127.0.0.1:8082/;
    proxy_connect_timeout 1s;
    proxy_read_timeout 1s;
    proxy_next_upstream off;
}
NG
apply_lab
curl -sS -o /dev/null -w '%{http_code} %{time_total}\n' http://127.0.0.1:8080/probe/id
start_b
sleep 1
curl -sS http://127.0.0.1:8082/id
curl -sS -o /dev/null -w '%{http_code} %{time_total}\n' http://127.0.0.1:8080/probe/slow
tail -2 logs/access.log
tail -6 logs/error.log
```

| Observation | Why it happens here | What to inspect next |
| --- | --- | --- |
| 502 almost immediately | B is stopped | Connection refused and the destination port |
| 504 near one second | B accepted TCP but waited three seconds before headers | Timeout while reading response header |
| 200 on direct `/id` | B can handle fast requests | Compare the **same slow route** before blaming Nginx |

Status alone cannot prove the cause. For example, an upstream can itself return 502. Correlate the error log with the peer and timing.

## Fix and verify

```bash
curl -sS -w 'direct %{time_total}\n' http://127.0.0.1:8082/slow
sed -i 's/proxy_read_timeout 1s/proxy_read_timeout 5s/' routes.conf
apply_lab
curl -sS -w 'proxy %{time_total}\n' http://127.0.0.1:8080/probe/slow
cp balanced.routes routes.conf
apply_lab
sample
```

Both slow requests should now finish in about three seconds. The longer timeout changes who gives up first. It does nothing to improve backend speed. The final sample should include both peers.

## Make the production decision

A caller allows two seconds. A three-second response cannot meet that deadline even after this lab fix. Investigate downstream latency, reduce work or move it to an asynchronous job. Budget retries across all layers. Two attempts at each of three layers can generate eight backend attempts.

**Interview question.** Can a gateway safely retry a timed-out payment? The original write may have committed before the response was lost. Use a durable idempotency key, persist the outcome and reconcile uncertain results. Avoid enabling retries for non-idempotent methods by default.

[Next · Build a path-based gateway →](gateway.md) · [Proxy directive reference](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)
