# Nginx access control

[Course map](start.md) · [Gateway routing](gateway.md) · [TLS and certificates](cryptography.md)

A gateway serves a public API and a private operations report. The API should remain available when the report is locked down. How do you verify which rule blocked a request and whether it reached a backend?

## Choose a control

| Requirement | Nginx mechanism | Evidence |
| --- | --- | --- |
| Restrict a route to a network | `allow` and `deny` | A blocked request normally returns 403 |
| Require credentials | `auth_basic` and `auth_basic_user_file` | Missing or invalid credentials normally produce 401 and a challenge |
| Require both checks | `satisfy all`, the default | A valid password alone cannot override an address denial |
| Limit request frequency | `limit_req` | Excess requests are delayed or rejected according to the burst policy |
| Cap concurrent work | `limit_conn` | Extra active requests for the same key are rejected |
| Cap transfer speed | `limit_rate` | The response takes longer to download |

These checks operate at different layers. A successful login identifies an account. The application must still decide whether that account may read a particular customer's record.

## How Nginx makes the decision

First find the selected [server and location](gateway.md#how-a-location-wins). Within an address rule list, the **first matching rule wins**. Put specific exceptions before a broader rule. A location that defines its own address rules replaces inherited address rules at that level.

```nginx
location /reports/ {
    allow 192.0.2.25;
    deny 192.0.2.0/24;
    deny all;
    root /srv;
}
```

The documented example address `192.0.2.25` matches the first rule. Other addresses in that subnet hit the second rule. All remaining addresses hit the last one. In this example the subnet denial makes the ordering visible. The final denial alone would also cover those clients.

**Common trap.** A `return 200` directive runs during rewrite processing, before the access phase. Testing an allowlist against a location that immediately returns a response can therefore give a misleading result. Use a static file or a proxied request for the test.

## Behind a proxy

`$remote_addr` normally describes the peer connected to Nginx. Behind a load balancer, that may be the load balancer itself. Trust forwarded addresses only from known proxy addresses that sanitize the header. Restrict direct access to the origin and verify the proxy chain before enabling address-based controls.

With the real IP module configured, compare `$realip_remote_addr` (original peer) and `$remote_addr` (effective address). A shared office address can represent many users. Avoid using it as a substitute for account identity or as a per-user quota.

## Lab · Protect one HTTPS file {#lab}

Run this before cleanup in the same Ubuntu Bash session as [Lesson 5](https-lab.md). Keep the gateway and HTTPS listener running. The exercise adds one exact location to the existing TLS server. The password file stays outside the document root.

### 1. Confirm the baseline

```bash
cd "$LAB"
source lab.sh
CA=$(awk '$1=="ssl_certificate" {gsub(/;/,"",$2); print $2; exit}' tls.conf)
edge() { curl --noproxy '*' -4 --cacert "$CA" "$@"; }
edge -i https://localhost:8443/health
```

Expect 200. Resolve any [certificate error](cryptography.md#diagnosis) first. Basic authentication encodes credentials in an HTTP header. It depends on TLS for confidentiality.

### 2. Require a password

Use a disposable password when prompted. The command stores a salted password hash using the Ubuntu system crypt format. Do not use your GitHub or work password.

```bash
umask 077
cp tls.conf before-access.conf
printf 'lab report\n' > html/report.txt
HASH=$(openssl passwd -6)
printf 'reader:%s\n' "$HASH" > report.passwd
unset HASH
cat > report.conf <<'NG'
location = /report.txt {
    root html;
    satisfy all;
    allow 127.0.0.1;
    deny all;
    auth_basic "Operations";
    auth_basic_user_file report.passwd;
}
NG
sed '/server_name localhost;/a\    include report.conf;' before-access.conf > tls.conf
apply_lab
edge -i https://localhost:8443/report.txt
edge -i -u reader https://localhost:8443/report.txt
```

Check that the reload succeeded. The first request should return **401** with `WWW-Authenticate`. Enter the disposable password for the second request and expect **200** with `lab report`. The command forces IPv4 so the address matches the loopback rule.

### 3. Break the address rule

```bash
sed -i 's/allow 127.0.0.1;/deny 127.0.0.1;/' report.conf
apply_lab
edge -i -u reader https://localhost:8443/report.txt
edge -i https://localhost:8443/health
grep 'GET /report.txt' logs/access.log | tail -3
tail -5 logs/error.log
```

The same credentials now produce **403**. The health route should still return 200. For the report, look for `peer="-"` because Nginx handled the request locally. A 403 with a backend address and upstream status 403 suggests an application decision instead. Check filesystem errors too. An unreadable file can also cause a local 403.

### 4. Restore and verify

```bash
cp before-access.conf tls.conf
apply_lab
edge -i https://localhost:8443/report.txt
edge -i https://localhost:8443/health
```

Expect the original gateway fallback **404** and health **200**. After confirming both, remove the temporary files.

```bash
rm -f report.passwd report.conf html/report.txt before-access.conf
```

Continue to [cleanup](operations.md#cleanup) if you have finished the course.

## Request rate versus concurrency

Consider an export taking 30 seconds. One new request per second can leave about 30 in flight. A rate limit alone may still overload the database. A concurrency limit alone can let a burst of short requests through.

```nginx
# In http, outside server
limit_req_zone $binary_remote_addr zone=export_rate:10m rate=2r/s;
limit_conn_zone $binary_remote_addr zone=export_active:10m;

# Inside an existing server, with an existing exports upstream
location /exports/ {
    limit_req zone=export_rate burst=4 nodelay;
    limit_req_status 429;
    limit_conn export_active 3;
    limit_conn_status 429;
    proxy_pass http://exports;
}
```

This is a design example. The training VM has no `exports` upstream. The burst allows up to four excess requests without queueing while capacity recovers. The concurrency rule can still reject a fourth active request. Both modules default to 503 for rejection unless a status is configured. With HTTP/2 or HTTP/3 each concurrent request counts separately for `limit_conn`.

**Practice question.** An office reports 429 responses while individual users send very little traffic. What would you inspect? Check the effective client key, proxy configuration, shared NAT addresses and rejection logs before increasing the limit.

[Address rules](https://nginx.org/en/docs/http/ngx_http_access_module.html) · [Basic authentication](https://nginx.org/en/docs/http/ngx_http_auth_basic_module.html) · [Real IP](https://nginx.org/en/docs/http/ngx_http_realip_module.html) · [Request limits](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) · [Connection limits](https://nginx.org/en/docs/http/ngx_http_limit_conn_module.html)
