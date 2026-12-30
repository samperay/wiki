# Networking & Backend Engineering

> **Learn → Design → Build → Break → Investigate → Fix → Validate.** A practical networking track for backend engineers, SREs, and aspiring platform architects.

## Why this track exists

An API failure can begin at name resolution, routing, TCP, TLS, an intermediary, or the application itself. The goal is to **identify the failing hop using evidence**, not to memorize commands or assume every timeout is a firewall problem.

```mermaid
flowchart LR
    C[Client / application] --> D[DNS resolver]
    C --> T[TCP connection]
    T --> L[TLS if HTTPS]
    L --> P[Proxy / gateway]
    P --> A[Backend]
    A --> DB[(Dependency)]
```

## Start here: Phase 1

| Read | What you will learn | Practice |
| --- | --- | --- |
| [DNS resolution](../../interview-preparation/devops-sre-interviews.md#74-dns-resolution) | Resolver path, caches, TTL, negative answers, split DNS | Compare resolver answers and application resolution |
| [TCP lifecycle](../../interview-preparation/devops-sre-interviews.md#75-tcp-and-ports) | SYN/SYN-ACK/ACK, retransmissions, close, RST, TIME_WAIT | Observe socket states and controlled refused connections |
| [Connection failure diagnosis](../../sre/troubleshooting/networking/connection-failure-diagnosis.md) | Evidence-first isolation across DNS, TCP, TLS, HTTP | Build and break a local backend |
| [Packet capture analysis](../../sre/troubleshooting/networking/packet-capture-analysis.md) | Capture vantage point, filters, SYN/RST, retransmission caveats | Capture a loopback handshake and reset |

**Recommended order:** DNS → TCP → failure diagnosis → packet capture. Complete one lab at a time; record actual findings in [learning progress](learning.md).

## How to use a lesson

1. **LEARN:** Predict what happens and identify the responsible protocol layer.
2. **DESIGN:** Draw client, DNS, network path, proxies, and backend separately.
3. **BUILD:** Use disposable localhost or Docker Desktop exercises.
4. **BREAK:** Introduce a reversible failure; never disrupt a shared environment.
5. **INVESTIGATE:** Record command, observation, hypothesis, and what the evidence *does not* prove.
6. **FIX & VALIDATE:** Restore baseline, rerun checks, and document architectural controls.

## Canonical references — no duplication

These existing pages remain authoritative for their respective implementations:

- [Linux networking: interfaces, routing and ARP](linux.md)
- [Nginx reverse proxy](../../devops-platform/nginx/reverse_proxy.md) and [load balancing](../../devops-platform/nginx/load_balancer.md)
- [Nginx TLS and certificates](../../devops-platform/nginx/cryptography.md)
- [Kubernetes networking](../../devops-platform/kubernetes/networking.md)
- [SRE observability](../../sre/observability/index.md)

This section explains protocol behavior and diagnosis. Existing technology-specific pages explain their own configurations.

## Source and editorial approach

Phase 1 is a new synthesis informed by the uploaded Codemia *Networking for Backend Engineers* chapters **DNS Resolution End to End**, **The TCP Connection Lifecycle**, **Diagnosing Connection Failures**, and **Reading a Packet Capture**. The lab commands, examples, diagrams, and wording here are independently authored; do not publish the original course PDFs.

## Phase 2 — Linux and Docker networking labs

| Existing canonical reference | Practical lab |
| --- | --- |
| [Linux interfaces, routing and neighbors](linux.md) | [Network namespaces, veth and routing](../../hands-on-labs/networking/linux-routing-namespaces.md) |
| [Docker networking](../../devops-platform/docker/overview.md) | [Bridge DNS, isolation and published ports](../../hands-on-labs/networking/docker-bridge-dns-port-publishing.md) |

Record your results in the [practice tracker](learning.md).

## Phase 3 — Backend performance and reliability

| Topic | Why it matters |
| --- | --- |
| [Keepalive, pooling and timeouts](performance/keepalive-pooling-timeouts.md) | Diagnose stale sockets, pool waits and timeout budgets |
| [TCP flow vs congestion control](performance/flow-congestion-control.md) | Separate receiver backpressure from path congestion |
| [Packet loss and tail latency](performance/packet-loss-tail-latency.md) | Understand retransmission and p99 symptoms |
| [Latency, bandwidth and BDP](performance/latency-bandwidth-bdp.md) | Calculate data-in-flight and distinguish RTT from throughput |
| [Connection limits and capacity](performance/connection-capacity.md) | Find the first saturated boundary |
| [Nginx failure lab](../../devops-platform/nginx/failure.md) | Distinguish refusal, delay and a successful retry |

These are protocol and reliability references; [Nginx load balancing](../../devops-platform/nginx/load_balancer.md) and [SRE observability](../../sre/observability/index.md) remain the implementation-specific guides.

## Phase 4 — Security and advanced backend protocols

| Topic | What you will learn |
| --- | --- |
| [gRPC and Protocol Buffers](https://grpc.io/docs/what-is-grpc/introduction/) | HTTP/2 RPC, schemas, streaming, deadlines |
| [QUIC and HTTP/3](../../system-design/components.md#http3-2020) | UDP transport, TLS 1.3, multiplexing and fallback |
| [WebSockets, SSE and long polling](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API) | Choosing realtime communication patterns |
| [HTTPS lab](../../devops-platform/nginx/https-lab.md) | Verify server identity and certificate renewal |

These extend—not replace—the existing [Nginx cryptography](../../devops-platform/nginx/cryptography.md), [HTTP protocol](../../software-engineering/apis/http_protocol.md), and [system-design components](../../system-design/components.md) pages.

## Roadmap

- **Phase 1 — Foundations & diagnosis:** the four pages above.
- **Phase 2 — Networking:** Linux namespaces and Docker bridge exercises.
- **Phase 3 — Backend performance:** connection reuse, timeouts, congestion, loss, latency and capacity.
- **Phase 4 — Security and protocols:** HTTPS, gRPC, QUIC and realtime communication.

**Documentation is not evidence of practice.** Update [learning.md](learning.md) only after you personally execute and verify a lab.
