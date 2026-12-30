# Nginx TLS and certificates

[Course map](start.md) · [HTTPS and renewal lab](https-lab.md) · [Access control](access_control.md)

An HTTPS request can fail before it has a URL path that Nginx can route. Start by deciding whether the client reached TCP, completed TLS or received an HTTP response. Each stage has different evidence.

## Find the right exercise

| Goal | Where to go |
| --- | --- |
| Install Nginx and understand its configuration | [First request](first-request.md) |
| Create a self-signed certificate and renew it | [Lesson 5](https-lab.md#issue-a-disposable-server-certificate) |
| Build a root CA, intermediate CA and server chain | [PKI workshop](../../security/pki.md) |
| Diagnose a running listener | [Live checks below](#diagnosis) |
| Restrict access after TLS succeeds | [Protect an HTTPS file](access_control.md#lab) |

## Follow the handshake

For a typical full TLS 1.3 handshake with server authentication, the client and Nginx agree on keys and verify the server before exchanging application data.

```mermaid
sequenceDiagram
    participant C as Client
    participant N as Nginx
    participant G as Gateway
    C->>N: TCP connection and TLS ClientHello with SNI
    N-->>C: ServerHello and key share
    N-->>C: Encrypted handshake with certificate and proof
    C->>C: Verify chain, name, validity and signature
    C->>N: Finished, then encrypted HTTP request
    N->>G: HTTP over loopback in this lab
    G-->>N: HTTP response
    N-->>C: Encrypted response
```

- **SNI** gives the server the requested hostname during TLS. An HTTP Host header arrives later. Changing it cannot repair a certificate already selected for another name.
- **Authentication** uses the certificate's public key to verify the server's signature over handshake data. The private key stays with the server.
- **Key agreement** lets both sides derive traffic keys. A server with an RSA certificate can still use ephemeral Diffie–Hellman key agreement in TLS 1.3.
- **Record protection** uses symmetric authenticated encryption for application traffic. A valid certificate alone says nothing about the application’s permissions or health.

## Read the deployed configuration

In the [gateway lab](gateway.md), the TLS listener is on 8443 and the gateway is on 8085. An HTTPS request to 8443 passes through two separate connections.

| Directive | What to verify |
| --- | --- |
| `listen 127.0.0.1:8443 ssl` | The intended process owns the right address and port |
| `server_name localhost` | The client supplies the expected SNI name |
| `ssl_certificate` | The server file contains the leaf first, followed by required intermediates in order |
| `ssl_certificate_key` | The private key corresponds to the leaf and is readable by the master |
| `ssl_protocols` | The allowed versions overlap with the client and installed TLS library |
| `proxy_pass http://…` | The next connection is plaintext, even when the original client used HTTPS |

The root normally lives in the client's trust store. Sending a root certificate from the server does not cause a client to trust it. With a self-signed lab certificate, the client explicitly trusts that certificate for a particular command.

For an HTTPS upstream, configure upstream verification separately. Review `proxy_ssl_verify on`, `proxy_ssl_trusted_certificate`, `proxy_ssl_server_name on` and `proxy_ssl_name` together. The name must match the upstream certificate, which can differ from the Nginx upstream group label.

## Diagnose a live listener {#diagnosis}

Use the Ubuntu shell from [Lesson 5](https-lab.md) before cleanup. These read-only checks work with either lab certificate after a successful reload.

### 1. Verify the exact name and trust source

```bash
cd "$LAB"
CERT=$(awk '$1=="ssl_certificate" {gsub(/;/,"",$2); print $2; exit}' tls.conf)
KEY=$(awk '$1=="ssl_certificate_key" {gsub(/;/,"",$2); print $2; exit}' tls.conf)
openssl s_client -connect 127.0.0.1:8443 \
    -servername localhost -verify_hostname localhost \
    -verify_return_error -CAfile "$CERT" -showcerts </dev/null
```

Look for `Verify return code: 0 (ok)`. The connection uses an IP address while the client sends and verifies the DNS name `localhost`. The list shown by `-showcerts` is what the server sent. It does not by itself demonstrate successful validation.

### 2. Check the files without exposing the private key

```bash
openssl x509 -in "$CERT" -noout -subject -issuer -dates -ext subjectAltName
openssl pkey -in "$KEY" -check -noout
openssl x509 -in "$CERT" -pubkey -noout > logs/cert-public.pem &&
openssl pkey -in "$KEY" -pubout > logs/key-public.pem &&
diff -u logs/cert-public.pem logs/key-public.pem && echo "Public keys match"
```

Expect the DNS entry `localhost` and matching public keys. These checks establish that the files form a pair. To establish which certificate the listener actually serves, use the [live fingerprint comparison](https-lab.md#renew-and-prove-what-changed).

### 3. Change only one variable

```bash
for version in -tls1_2 -tls1_3; do
    openssl s_client -brief "$version" -connect 127.0.0.1:8443 \
        -servername localhost -verify_hostname localhost \
        -verify_return_error -CAfile "$CERT" </dev/null
done
```

The lab enables both versions. Check the negotiated protocol and verification result for each run. If one fails, compare `openssl version` with `nginx -V` and the active listener configuration. A local unsupported option differs from a server rejecting the handshake.

## Diagnose by symptom

| Observation | First check | Likely next action |
| --- | --- | --- |
| Connection refused | Listener address and process | Restore the listener before looking at certificates |
| Unknown issuer | Chain sent by the server and client trust roots | Supply the missing intermediate or correct the client trust source |
| Hostname mismatch | Requested name, SNI and SAN | Use the intended name or reissue for the right identities |
| Certificate expired or not yet valid | Validity window and system clock | Correct time or deploy a valid replacement |
| Reload fails with key mismatch | Compare the public keys | Restore a matching certificate and key pair |
| Browser succeeds but an automation job fails | Trust store and hostname inside the job runtime | Test from that runtime with its configured CA bundle |
| TLS succeeds, then 502 | Nginx upstream address and error log | [Investigate the gateway connection](failure.md) |

## Renewal, revocation and client identity

A certificate can be within its validity window and still be revoked. A CRL publishes a signed list of revoked certificates. OCSP provides status for an individual certificate. Stapling lets a server supply a signed OCSP response when the issuer and deployment support it. Check the issuer's current facilities and the client's verification policy before relying on either mechanism.

If a private key is exposed, replace it, obtain a new certificate, revoke the affected certificate through the issuer where applicable and verify the replacement on each listener. A routine reload alone cannot invalidate a stolen key.

**Interview question.** Does HTTPS identify the caller? Ordinary server-authenticated TLS proves the server's identity to the client. Mutual TLS also verifies a client certificate. The application still needs a policy mapping that identity to permitted actions.

[Nginx TLS configuration](https://nginx.org/en/docs/http/configuring_https_servers.html) · [SSL module](https://nginx.org/en/docs/http/ngx_http_ssl_module.html) · [Upstream TLS settings](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_ssl_verify)
