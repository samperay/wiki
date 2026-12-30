# Labs & Projects

**Choose one small failure to investigate, then record what the evidence proves.** This is a discovery dashboard, not a claim that the labs have been executed.

**LEARN → DESIGN → BUILD → BREAK → INVESTIGATE → FIX → VALIDATE**

## Choose a lab by skill

*Durations are planning estimates, not measured execution times. Allow extra time for installation and debugging. “Published” describes documentation only; practical completion remains unverified until you record outputs.*

| Lab | Skill / failure to investigate | Environment | Level | Optional hands-on estimate | Status |
| --- | --- | --- | --- | --- | --- |
| [Linux namespaces and routing](networking/linux-routing-namespaces.md) | veth, routes, reachability | Ubuntu VM | Intermediate | 45–75 min | Published; unverified |
| [Docker bridge DNS and published ports](networking/docker-bridge-dns-port-publishing.md) | Container DNS, isolation, host binding | Mac Docker Desktop | Intermediate | 35–60 min | Published; unverified |
| [Nginx guided labs](../devops-platform/nginx/start.md) | Reverse proxy, failover, routing and TLS | Ubuntu VM | Beginner to advanced | 2 hours | Published |
| [Kubernetes projects](kubernetes/projects.md) | Larger Kubernetes builds | Local cluster | Varies | Project-dependent | Reference; not assessed |
| [AWS project catalog](aws/index.md) | Cloud and CI/CD builds | AWS | Varies | Project-dependent | Reference; not assessed |

## Pick by today's goal

- **Troubleshoot a network path:** start with [connection failure diagnosis](../sre/troubleshooting/networking/connection-failure-diagnosis.md), then practice the [Docker DNS lab](networking/docker-bridge-dns-port-publishing.md).
- **Diagnose slow APIs:** review [timeout budgets](../engineering-fundamentals/networking/performance/keepalive-pooling-timeouts.md), then [distinguish 502 from 504](../devops-platform/nginx/failure.md).
- **Explore Kubernetes:** review [architecture](../devops-platform/kubernetes/architecture.md) and choose a [project](kubernetes/projects.md).

## Progress and evidence

| Track | Published content and existing progress log | What counts as verified |
| --- | --- | --- |
| Networking & backend | [Networking progress](../engineering-fundamentals/networking/learning.md) | Baseline, controlled failure, logs/captures, fix and retest |
| Larger projects | [Kubernetes projects](kubernetes/projects.md) / [AWS projects](aws/index.md) | Working implementation and reproducible validation |

### Copyable lab evidence template

```markdown
### YYYY-MM-DD — Lab title
- Environment and resource limits:
- Baseline command / observed result:
- Failure injected (one at a time):
- Hypothesis:
- Evidence: commands, logs, metrics or packet capture:
- Immediate cause and systemic weakness:
- Repair / rollback:
- Validation output:
- Cleanup and preserved data:
- Architecture trade-off learned:
- Evidence link (commit, PR or notes):
```

**Recommended habit:** Run one step, capture its actual output, explain the observation, and only then inject the next fault. Do not mark a lab complete because the instructions exist.

[Back to the learning homepage](../index.md)
