# Nginx from the first request to a production incident

A customer sees **502** on `/api/orders`. The gateway's health URL returns **200**, and the load balancer is still serving requests. Can all three observations be true? Build the two paths below and prove which process failed.

## Choose a starting point

| Lesson | Question to answer | What you will prove |
| --- | --- | --- |
| [1 · Install and inspect](first-request.md) | Who owns a listening port? | Serve a local file and reject a broken configuration |
| [2 · Proxy and balance](balance.md) | Who receives the next request? | Compare round robin, weights, least connections and affinity |
| [3 · Fail and recover](failure.md) | Can success hide a failed attempt? | Produce a retry, 502 and 504 and read the evidence |
| [4 · Route APIs](gateway.md) | Why does a valid route return the wrong path? | Check prefix removal, headers and health scope |
| [5 · Terminate TLS](https-lab.md) | Which certificate is actually being served? | Verify identity and compare disk with live state during renewal |
| [6 · Operate the service](operations.md) | Can you diagnose an incident without the answer? | Run independent drills, explain trade-offs and clean up |

Allow about two hours for a first pass. Run the lessons in order on one disposable Ubuntu VM. Each builds on the previous one. All files and commands are here. No repository clone or external application is required.

## Two request paths

```mermaid
flowchart TD
    C[Local client] -->|HTTP 8080| L[Load balancer]
    L --> A[Replica A 8081]
    L --> B[Replica B 8082]
    C -->|HTTPS 8443| T[TLS listener]
    T -->|HTTP 8085| G[API gateway]
    G -->|/api/| A
    G -->|/users/| B
    G -->|/health| H[Local 200]
```

All three listeners belong to one Nginx instance. For the first experiment A and B simulate interchangeable copies. In the second they stand in for different services. Routing an orders request to the users service during a failure would be incorrect. Separate pools per route are how you add replicas to that design.

## Follow one request

1. A kernel socket accepts a connection. For HTTPS, the TLS handshake selects a certificate before any HTTP path is available.
2. The listening address and port narrow the virtual servers. The HTTP host helps select the server. Nginx matches a location against the normalized URI path.
3. A handler returns a response, resolves a file or opens a separate connection to an upstream. That second connection can fail after the first succeeds.
4. The access log records the final client status and any upstream attempts. A local response can have no upstream at all.

## Read by topic

| Topic | Reference | Try it |
| --- | --- | --- |
| HTTP and file delivery | [Web servers](webserver_overview.md), [HTTP](../../software-engineering/apis/http_protocol.md), [static assets](static_assets.md) | Predict the resolved file for `/index.html` |
| Configuration | [Processes and contexts](nginx_overview.md), [reverse proxy](reverse_proxy.md) | Follow a request through `http → server → location` |
| Availability | [Load balancing](load_balancer.md), [logging](logging.md) | Compare client and upstream status |
| Performance | [Caching](caching.md), [compression](http_compression.md) | Compare a cached object with a smaller representation |
| Access control | [Address rules, passwords and request limits](access_control.md) | [Explain a 401, 403 and 200](access_control.md#lab) |
| TLS and certificates | [Handshake, chains and verification](cryptography.md) | [Create and renew a certificate](https-lab.md) or [inspect a live listener](cryptography.md#diagnosis) |

Use the numbered lessons for the working configuration. The reference articles also describe other deployments with different paths and ports.

[Start with installation →](first-request.md)
