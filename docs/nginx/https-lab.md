# 5 · TLS termination and certificate renewal

Start with the running [API gateway](gateway.md). The client will connect to `localhost:8443` through TLS. The edge forwards HTTP over loopback to 8085. That second connection is plaintext. In a distributed deployment decide separately how to protect and authenticate each hop.

## Know what the client verifies

The server presents a certificate and proves possession of its private key during the handshake. The client checks trust, validity and the requested identity. SNI helps the server choose a certificate. The subject alternative name identifies the host. Sending an HTTP Host header cannot repair an identity mismatch during TLS.

## Issue a disposable server certificate

Keep the private key inside the lab directory. These self-signed certificates are trusted only by individual test commands. Do not add them to the machine trust store.

```bash
cat >> lab.sh <<'SH'
issue_cert() {
    openssl req -x509 -newkey rsa:2048 -nodes -days 7 \
        -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost' \
        -keyout "$1.key" -out "$1.crt"
}
live_cert() {
    openssl s_client -connect 127.0.0.1:8443 -servername localhost </dev/null 2>/dev/null |
        openssl x509 -noout -fingerprint -sha256 -enddate
}
SH
source lab.sh
issue_cert first
cat > tls.conf <<'NG'
server {
    listen 127.0.0.1:8443 ssl;
    server_name localhost;
    ssl_certificate first.crt;
    ssl_certificate_key first.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    location / {
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass http://127.0.0.1:8085;
    }
}
NG
apply_lab
```

## Separate trust from identity

Run each command individually. The first two failures are intentional.

```bash
curl --noproxy '*' -4 https://localhost:8443/api/orders
curl --noproxy '*' --cacert first.crt https://127.0.0.1:8443/api/orders
curl --noproxy '*' -4 --cacert first.crt https://localhost:8443/api/orders
tail -2 logs/access.log
```

1. The default trust store does not recognize this self-signed certificate.
2. Trust is explicit, but the certificate has a DNS name and no IP address SAN.
3. Trust and name both match. Expect `A path=/orders proto=https`. Two log records reflect the two HTTP listeners. Their request IDs are independently generated in this configuration.

A TLS failure before HTTP can leave no access-log entry. Check the client diagnostic and the Nginx error log before inspecting application routes.

## Renew and prove what changed

```bash
live_cert
issue_cert second
openssl x509 -in second.crt -noout -fingerprint -sha256 -enddate
cp tls.conf original.tls
sed -i 's/first\./second./g' tls.conf
ng -t
live_cert
```

**Pause.** The new file passed validation. The live fingerprint should still match the first certificate. Testing configuration does not reload the listener.

```bash
apply_lab
live_cert
curl --noproxy '*' -4 --cacert second.crt https://localhost:8443/users/42
openssl x509 -in second.crt -noout -checkend 86400
openssl x509 -in second.crt -noout -checkend 1209600
```

The served fingerprint must match `second.crt` and the users route must reach B. A fresh seven-day certificate normally passes the one-day threshold and fails the fourteen-day threshold. The last command intentionally returns nonzero. A missing file is a monitoring error, not proof of expiration. Check that the certificate can be parsed before evaluating thresholds.

**Rollback practice.** While the first certificate is still valid, restore `cp original.tls tls.conf`, run `apply_lab` and check `live_cert` and the original trusted curl command. In production, validate every endpoint from a client network, including SNI and the chain. Coordinate trust distribution before switching issuers.

[Next · Incident practice and cleanup →](operations.md) · [SSL module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html) · [Mutual TLS and rotation](../networking/security/mtls-certificate-rotation.md)
