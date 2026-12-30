# DevOps and SRE interview notebook

## TL;DR

My strongest interview story is how I use software to make operations more reliable. Start with a failure someone experienced, explain how I isolated it, then show what changed and how I verified the result. Be precise about what I built, what I tested and what remains a design proposal.

Use the [technical interview cheat sheet](tech-interview-cheatsheet.md) for answer structure and [technical storytelling](communication.md) for delivery. This page collects worked examples and speaking practice.

## 01 · Which role matches my work?

**Practice introduction**

> I started in Linux administration and moved through DevOps and cloud infrastructure into SRE automation. Over roughly 15 years, the common thread has been troubleshooting systems and turning repeated operational work into software. I now build Python services that help engineers handle incidents and operational requests. One problem I worked on was duplicate scheduled notifications. It taught me to ask what happens when the same job can run in more than one process. I’m looking for a hands-on role where I can design those controls and test how they behave under failure.

### One symptom, four responsibilities

In the course example, checkout p95 rises from 400 ms to 1,600 ms after a release. The slowest part of the distribution has shifted. The timing makes the release a suspect. Compare old and new versions under similar traffic before assigning cause.

| Role | First question | Concrete deliverable |
| --- | --- | --- |
| DevOps engineer | Why did delivery checks allow this regression? | A pipeline gate comparing new and stable versions |
| Site reliability engineer | How many customers missed the latency objective? | A measured budget impact and a release decision |
| Platform engineer | How can every team adopt the same protection? | A self-service rollout template with safe defaults and documented exceptions |
| Production engineer | Where does the extra 1,200 ms come from? | A trace or profile that isolates the bottleneck and a verified fix |

During an incident these responsibilities overlap. Assign one person to coordinate mitigation while others investigate. A platform change can wait until service recovers.

**Where I fit.** SRE automation is my strongest current evidence. For platform roles, explain who can use the workflow independently, what inputs are validated and how adoption is measured. For infrastructure architecture, sketch the request path, trust boundaries, failure modes and recovery options. Prepare a Linux diagnosis for production engineering rounds.

**Role screen.** Ask how much time engineers spend building versus handling tickets, who owns after-hours pages, and whether this position participates in a rota. For a hands-on role without on-call, establish that early.

## 02 · How can more deployments reduce customer impact?

> Smaller releases narrow the list of possible causes. A canary limits who sees a defect, and automatic rollback limits how long they see it. I would compare customer impact alongside deployment frequency, because even a small release can affect a shared dependency.

### Worked example from the course

Over ten working days, use the lesson’s failure probabilities of one in four for a large release and one in forty for a small release. Estimate full-outage-equivalent minutes by multiplying expected failures by minutes per failure and the affected traffic fraction.

| Release approach | Calculation | Expected impact |
| --- | --- | --- |
| One large release | 1 × 1/4 × 120 × 1 | 30 minutes |
| 250 small releases | 250 × 1/40 × 5 × 0.05 | 1.56 minutes |

**Check the assumptions.** If the large release also failed only once in forty attempts, its expected impact would drop to three minutes. The comparison depends on the assumed failure rates. Expected failures can be fractional because the estimate averages many periods.

**Follow-up — when does this estimate break?** A canary can saturate a database shared by both versions. Five percent of traffic can then harm everyone. Compare dependency saturation and overall service health as well as per-version metrics. Weight failures by request volume when traffic varies substantially.

Track deployment frequency, change lead time, change failure rate and recovery time after failed deployments. Pair these delivery measures with a user-facing [reliability indicator](../sre/sre_measure.md).

## 03 · How much reliability budget did we spend?

A service level indicator (SLI) measures behavior. A service level objective (SLO) sets the target over a window. The error budget is the allowed shortfall.

**Course exercise.** Assume 900,000 eligible checkouts in 30 days and a target of 99.9% within one second.

1. The allowance is 900,000 × 0.001 = **900 slow checkouts**.
2. At 50 checkouts per minute for 12 minutes, 600 checkouts occurred. If nearly all exceeded one second, about 600 missed the target.
3. The incident consumed about **67%** of the allowance. Around 300 remain if there were no other misses.

**Interviewer — can you calculate this from p95 alone?**

> No. A p95 of 1.6 seconds tells me the 95th percentile crossed the threshold. I need the count of eligible events and the count meeting the one-second threshold over the same window. I’d also check how timeouts are counted, since excluding them could make a failing service look healthy.

**Apply it to an incident bot.** Define success as an eligible request producing exactly one incident and returning its reference within an agreed time. A fast HTTP acknowledgement measures only receipt. Correlate requests with downstream records, count duplicates and missing completions, and agree on a target using observed performance. This is a proposed SLI.

## 04 · Walk a change into production

> I’d test the change, build and scan one immutable image, and promote that image by digest through staging and production. I’d send a small traffic share to the new version, compare errors and latency against the stable version, and expand only when the sample supports a decision. I’d keep the previous version available and verify recovery after rollback.

| Elapsed time in the lesson | Evidence before proceeding |
| --- | --- |
| 0–4 min | Automated tests pass |
| 4–6 min | The image is built, scanned and identified |
| 6–8 min | Staging integration checks pass against that image |
| 8–18 min | 5% of live traffic exercises the canary |
| 18–20 min | Rollout completes and service health is checked |

**Would you promote?** With stable p95 at 400 ms, a 20% tolerance gives 480 ms. The observed 410 ms passes. Both error rates are 0.2%. At 2,000 requests per minute the canary sees about 1,000 requests in ten minutes, or just two errors. That is weak evidence for rare failures. Check critical paths and extend observation if the sample is too small. Define the error threshold before rollout.

**What if both versions are slow?** Pause promotion. A relative comparison can pass while customers are suffering. Check absolute SLOs and shared dependencies.

**What if rollback cannot undo the change?** An older binary may fail against a changed schema. Add compatible fields first, migrate data, switch readers, and remove obsolete fields only after the rollback window. Reverting an image cannot undo a duplicate external action.

**Delivery versus deployment.** Continuous delivery keeps a tested change ready for release. Continuous deployment automatically releases passing changes. For infrastructure, review a Terraform plan for replacements and unexpected scope, apply the reviewed plan, then test real connectivity. See [release engineering](../sre/release_engineering.md).

## 05 · Project stories to rehearse

### Why did a scheduled job send duplicate notifications?

> I investigated duplicate shift notifications in a Python service. A scheduler’s concurrency setting limits its own executions. Separate scheduler instances can each believe they own the job. I used a file lock for local coordination and a PostgreSQL advisory lock for coordination across processes sharing the database. That mitigated overlapping runs. I would still test what happens if a worker sends the message and crashes before recording success.

**Senior follow-up.** A lock prevents concurrent ownership while held. A later retry can still repeat a completed action. For a stronger design, persist a unique key per shift, date and destination. Reconcile uncertain sends before retrying. A unique database row alone cannot guarantee exactly-once delivery to an external service.

**Failure drill.** Start two workers against the same test database and a fake notification sink. Trigger one scheduled occurrence, then simulate a crash after the sink accepts it. Inspect both the sink and the job record. Explain the difference between an overlapping run and a sequential retry.

### How did you validate private PostgreSQL connectivity?

> I tested from the cloud application runtime so the checks used the intended network path. I verified DNS, TCP connectivity, TLS certificate validation, authentication and a simple SQL query. The query succeeded, but creating an object in the default schema failed. That narrowed the problem to permissions. I tested a dedicated schema with explicit grants and verified the required database operations in the proof of concept.

**What did that prove?** A successful SELECT 1 proves the session can execute a simple query. It says nothing about table writes, sequence access or application transactions. Before production cutover, exercise incident updates, request creation and audit writes with the application identity. Verify committed state from a separate session and rehearse recovery. Keep these checks distinct from completed proof-of-concept work.

## 06 · Prepare for the interview loop

The lessons group skills into systems, automation, infrastructure, delivery, reliability and communication. Practice explaining the evidence behind each decision aloud.

| Round | Rehearsal |
| --- | --- |
| Recruiter or manager | Give the introduction above in under a minute and clarify operating responsibilities. |
| Coding | Stream a log file in Python, count failures by service and test malformed input. Explain memory use. |
| Linux and networking | Explain how DNS, TCP, TLS and application errors differ using the database story. |
| Troubleshooting | Investigate a website outage aloud using the sequence below. |
| Tool depth | Explain why a container can be running while its readiness probe fails. |
| Infrastructure design | Draw a public application with a private database. Trace inbound requests and outbound database connections separately. |
| Reliability | Calculate the checkout budget and defend a release decision. |
| Take-home | Include reproducible setup, tests, one failure case and known limitations. |
| Behavioral review | Describe the duplicate notification issue, your contribution and the remaining retry risk. |

### Mock round — the website is down. What do you check first?

> I’d confirm the symptom from an affected client and establish scope. A DNS failure, a connection timeout and an HTTP 503 point to different stages. I’d check recent changes and compare a failing request with a healthy path. If users are affected and a recent release is implicated, I’d pause rollout and assess whether rollback is safe while collecting evidence.

| Observation | Next check and why |
| --- | --- |
| Name fails to resolve | Compare resolver answers from affected and healthy networks. The request may never reach the service. |
| Connection refused | Check the expected port with `ss -lntp` and verify the bind address. |
| Proxy returns 503 | Inspect backend readiness and proxy logs. A proxy response does not prove an application instance received the request. |
| Local request works but external access fails | Compare routing, host headers and upstream targets along the external path. |
| Recovery appears complete | Repeat the original customer request and confirm latency and errors recover across affected locations. |

### Weekend practice

1. Record the role introduction and one project story. Remove any claim you cannot support with evidence.
2. Recalculate the canary decision for 500 ms stable and 590 ms candidate. The latency gate passes at 600 ms. What else would you need?
3. Inject one failure in a local lab by pointing a readiness check at an unused port. Predict the process state and traffic eligibility, then verify both before restoring the port.

## Reading log

DesignGurus, *Grokking DevOps and SRE Interviews*, first four uploaded lessons, 30 December 2026. The grocery examples are course exercises. The project stories, design extensions and drills are personal interview preparation.

| Lesson | Review focus |
| --- | --- |
| What a DevOps Engineer Does | Deployment risk and delivery measures |
| DevOps, SRE, Platform, and Production Engineers | Role fit and error budgets |
| How a Code Change Reaches Production | Promotion gates and rollback |
| How DevOps and SRE Interview Loops Test the Job | Round-specific practice |

**Next reading:** How Linux Runs a Process. Add notes after reading.
