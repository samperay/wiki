# 6 · Operate Nginx under failure

Use the running [lab environment](first-request.md). For a quick revision session, predict the next check for each symptom before revealing the explanation.

## Build an evidence trail

```bash
ss -ltn | grep -E ':(8080|8081|8082|8085|8443) '
tail -10 logs/access.log
tail -10 logs/error.log
tail -5 logs/a.log logs/b.log
```

Work from the client toward the dependency. Use the same path, hostname, method and caller identity wherever possible. A successful direct connection tests only the path from the machine where you ran it.

| Symptom | First discriminating check | Next decision |
| --- | --- | --- |
| Connection refused | Is the expected address listening? | Check process startup, bind address and port |
| TLS fails before HTTP | Compare SNI, SAN, trust and served expiry | Repair the failing trust or identity check |
| 404 with no peer | Inspect server and location selection | Check Host, prefix and local file mapping |
| 404 with upstream 404 | Read the backend request line | Compare forwarded URI with the application contract |
| 502 | Check the peer port and error message | Distinguish refusal, reset and invalid response |
| 504 | Identify connect versus read phase | Investigate the slow hop before raising a timeout |
| 200 with earlier 502 | Compare attempt list with final status | Check retry volume and remaining capacity |

## Workshop · Static delivery and compression

A static response can avoid an upstream request. Compression reduces transmitted bytes at a CPU cost. A cache directive controls reuse. Test each property separately.

```bash
cp routes.conf before-assets.routes
python3 -c 'print("edge delivery " * 2000)' > html/demo.txt
cat >> routes.conf <<'NG'
location = /demo.txt {
    default_type text/plain;
    gzip on;
    gzip_min_length 256;
    gzip_vary on;
    expires 1m;
    try_files $uri =404;
}
location = /restricted { deny all; }
NG
apply_lab
for encoding in identity gzip; do
    curl -sS -H "Accept-Encoding: $encoding" -D - -o /dev/null \
        -w 'downloaded %{size_download} bytes\n' http://127.0.0.1:8080/demo.txt
done
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/restricted
tail -3 logs/access.log
cp before-assets.routes routes.conf
apply_lab
```

Expect a smaller gzip transfer, `Content-Encoding: gzip` on the compressed response, cache freshness of about 60 seconds and a 403 on the denied path. Neither curl process maintains a shared browser cache. A freshness header does not establish a reverse-proxy cache hit. For that, instrument `$upstream_cache_status` and verify that an eligible repeated request reaches HIT without an extra backend request. Avoid shared caching for private responses.

## Two independent drills

### A · The wrong endpoint is healthy

Repeat the [gateway outage](gateway.md#break-one-route) without reading its explanation. Save the status for all three routes and the upstream address for each. Recover the failed service and demonstrate the correct response body.

??? success "Review the diagnosis"
    A local health response proves that a worker can serve that location. It never opened a connection to A. A working users route narrows the fault to the orders path. Verify recovery using the affected route, including its path in the body.

### B · A certificate was renewed but the alert persists

Use [certificate renewal](https-lab.md#renew-and-prove-what-changed). Compare the served and local fingerprints before and after reload. Explain what happens if monitoring reads only a file.

??? success "Review the diagnosis"
    An on-disk certificate can be newer than the one held by running workers. A failed reload, wrong SNI or another TLS terminator can explain a mismatch. Test a fresh connection to the intended listener and verify every replica separately.

## Interview practice

**How would you detect hidden degradation?** Track final status, upstream attempts per request, latency by route and available capacity. A stable 200 rate can coexist with twice the backend load.

**Would increasing worker connections fix slow responses?** First check open sockets, descriptor limits, CPU and dependency latency. Raising concurrency can move a queue into an already saturated database.

**What would you record after a fix?** Keep the symptom, initial hypothesis, evidence that ruled out another cause, one reversible change and a repeatable validation. Include what remained untested.

## Cleanup

In the original Bash session check the command lines before stopping anything. If you reconnected, identify backend processes by port and working directory before assigning their PIDs. Never use a blanket process kill.

```bash
pwd
ps -p "${A:-0},${B:-0}" -o pid,args
cat logs/nginx.pid
```

If both entries are the lab backends and the master belongs to this lab, stop them.

```bash
ng -s quit
kill "$A" "$B"
wait "$A" "$B" 2>/dev/null || true
sleep 1
ss -ltn | grep -E ':(8080|8081|8082|8085|8443) ' || echo "Lab listeners closed"
```

Keep any sanitized evidence you need. Remove the disposable keys and configuration only after checking the printed directory and confirming the listeners are closed.

```bash
if [[ "$LAB" == "$HOME"/nginx-lab.?????? && "$PWD" == "$LAB" && ! -e logs/nginx.pid ]]; then
    cd "$HOME" && rm -rI -- "$LAB"
fi
```

If you intentionally stopped a previously running package service, restore it with `sudo nginx -t && sudo systemctl start nginx` and confirm its original listener.

[Return to the Nginx guide](start.md)
