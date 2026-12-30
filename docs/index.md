# Learn. Build. Break. Understand. Improve.

A practical notebook for SRE, DevOps and architecture.

Design a system, run it locally, introduce a failure, investigate it and record what happened.

## Where should I start?

| My goal today | Start here |
| --- | --- |
| Prepare for an engineering interview | [Technical interview resources](interview-preparation/index.md) |
| Pick an exercise or a project to build | [Labs & Projects](hands-on-labs/index.md) |
| Troubleshoot DNS, TCP and backend connectivity | [Linux network troubleshooting](engineering-fundamentals/linux/network-troubleshooting.md) |
| Refresh Kubernetes architecture | [Kubernetes Architecture](devops-platform/kubernetes/architecture.md) |
| Strengthen production reliability knowledge | [SRE Overview](sre/overview.md) |
| Explore practical automation and pipelines | [CI/CD Overview](devops-platform/cicd/overview.md) |
| Practice explaining engineering work | [Technical Communication](interview-preparation/communication.md) |

## Learning dashboard

This is a **navigation dashboard**, not an automatically calculated completion score. Documentation may be published while hands-on work remains unverified.

| Track | Start / browse | Progress and next action |
| --- | --- | --- |
| Networking & Backend Engineering | [Linux network troubleshooting](engineering-fundamentals/linux/network-troubleshooting.md) | [Lab evidence template](hands-on-labs/index.md#copyable-lab-evidence-template) |
| Practical labs and projects | [Skill-based lab catalog](hands-on-labs/index.md) | Choose one fault and record actual validation output |
| Kubernetes | [Architecture reference](devops-platform/kubernetes/architecture.md) | [Networking diagnostics](devops-platform/kubernetes/networking.md) |
| Nginx | [Guided course](devops-platform/nginx/start.md) | [Install and serve your first request](devops-platform/nginx/first-request.md) |
| Interview preparation | [Technical practice roadmap](interview-preparation/index.md) | Capture one design decision and explain the evidence behind it. |

### How the tracks connect

```mermaid
flowchart LR
    N[Networking & backend concepts] --> L[Hands-on labs]
    K[Kubernetes architecture] --> L
    L --> E[Observed evidence & trade-offs]
    E --> C[Technical explanations and design judgment]
```

**Progress labels:** *Published* = documentation exists; *Practiced* = exercise attempted with notes; *Verified* = observed outputs and repair validated; *Planned* = not yet published or attempted. Do not infer completion from publication.

## My learning method

```mermaid
flowchart LR
    A[Learn the concept] --> B[Design a small system]
    B --> C[Build a local lab]
    C --> D[Break something safely]
    D --> E[Investigate and recover]
    E --> F[Document trade-offs]
    F --> A
```

!!! tip "Make each session count"
    Choose **one** lesson or failure scenario. Before running commands, predict what should happen. Afterward, write down what surprised you and what you would change in production.

## Technical reference library

Browse the navigation for Python, Linux, Docker, Kubernetes, Nginx, cloud, CI/CD, monitoring, system design, security, AI, and more. Use the search bar to find a command, explanation, or troubleshooting pattern quickly.

## Beyond the technical work

Use the [technical practice roadmap](interview-preparation/index.md) to turn a lab into a short explanation of the failure, the decision and the outcome.

---

*This wiki is a living record. Practical findings, lessons learned, and updated decisions belong here.*
