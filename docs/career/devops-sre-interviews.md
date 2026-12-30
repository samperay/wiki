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

## 07 · Linux and networking troubleshooting

These are simulated incidents based on the seven Linux and networking lessons. Use them as mock interviews. For a personal experience question, use a project you actually handled.

**Give yourself 90 seconds per case.** State who is affected, choose a reversible mitigation, then name one observation that would change your diagnosis. Open the solution and compare. Run checks from the affected container, host or client unless indicated otherwise. Outputs are illustrative.

### 1. A new worker exits immediately

A Python API still accepts requests, but queue age climbs after an image change. Every new worker exits with 127. The previous revision is healthy. Would you increase replicas?

??? example "Solution and follow-up"

    **Protect the queue.** Pause the rollout and retain working consumers. Check queue retention and retries before replaying anything.

    `kubectl logs <pod> -c worker --previous` shows `/bin/sh: celery: not found`. Compare the effective command and environment with the last good image. In an isolated copy of the new image, run `command -v celery` and `python -m pip show celery`. Both fail. The final build stage omitted the worker dependencies.

    Restore the dependency in the runtime stage. Start one worker against a test queue and confirm one job completes once. Watch oldest message age and duplicate processing as traffic returns. Add a final-image startup check to CI.

    **What if the binary exists?** Check PATH, executable permissions and the script interpreter. A missing interpreter can make an existing script appear missing. Exit status alone cannot establish the cause.

### 2. Load is 18 on four CPUs, yet the host is mostly idle

Uploads hang on one node. CPU is 78% idle. A process remains visible after SIGKILL. Should you add CPU or restart the node?

??? example "Solution and follow-up"

    Sample `vmstat 1 5` and `ps -eo pid,stat,wchan:28,comm`. Subsequent samples show one runnable task and 16 blocked tasks. Many workers are in D state. Kernel logs from `journalctl -k --since "-10 min"` report an unresponsive NFS server matching the upload mount.

    Linux load includes runnable and uninterruptible tasks. A task in an uninterruptible wait may stay there until the kernel wait ends. Repeated signals won't repair the mount.

    Route uploads to healthy capacity only after checking whether it shares the failed storage. Otherwise pause intake. Restore the storage path with the storage team. Confirm blocked tasks clear and a test upload can be read back. Reconcile pending writes before retries.

    **When would CPU be plausible?** Sustained runnable queues above effective CPU capacity, busy cores and few blocked tasks. Check container CPU throttling too.

### 3. The node has 9 GiB available, but a container keeps dying

A batch job exits with 137 every time it processes a large export. The dashboard shows very little free RAM. How do you distinguish an OOM kill from a forced shutdown?

??? example "Solution and follow-up"

    Check `kubectl describe pod <pod>` for the last termination reason and events. Here it reports OOMKilled. In the relevant cgroup v2 scope, inspect `memory.max`, `memory.current` and `memory.events`. The limit is 512 MiB and the oom_kill count rises during a controlled reproduction. Correlate with kernel logs and pre-kill memory metrics because a replaced cgroup can reset counters.

    Exit 137 is consistent with SIGKILL. Host MemAvailable includes reclaimable memory and says little about the container limit. The worker loads the entire export into memory.

    Reduce batch size, then stream rows with bounded concurrency. Replay the largest expected export in staging and compare peak memory, completion time and output row count. Adjust limits only after checking node capacity.

    **Interview follow-up.** If termination follows the shutdown grace period and there is no OOM evidence, inspect signal handling and shutdown duration.

### 4. A deleted log still consumes 30 GiB

Writes fail on /var. An operator removes a rotated log. Disk usage barely changes. What would you check before deleting anything else?

??? example "Solution and follow-up"

    Compare `df -h /var`, `df -i /var` and `sudo du -xsh /var` on the same filesystem. The filesystem is full, inode use is 21%, and visible files account for much less space. `sudo lsof +L1` shows a writer holding a deleted 30 GiB file on that device.

    Removing the last name leaves blocks allocated while the file is open. Use the application's documented log reopen operation or drain and restart one replica at a time. Confirm the descriptor disappears, free space returns and new logs reach the collector. Test rotation under load.

    **Change one clue.** If blocks are 55% used and inodes are 100% used, investigate small-file accumulation with GNU `du --inodes -x --max-depth=1 /var`. Apply retention to confirmed disposable files and verify file creation succeeds.

### 5. Only some workers reach the old private database

A private endpoint changed at noon. New workers connect. Older workers still write to the previous endpoint. Would you flush DNS everywhere?

??? example "Solution and follow-up"

    **Protect data first.** Pause affected writes if both databases accept them. Preserve the write history for reconciliation.

    Compare `getent ahostsv4 "$DB_HOST"` with `dig "$DB_HOST" A +noall +answer` in each worker environment. Check active peers with `ss -ntp`. Both lookups now return the new address, but long-lived sessions still point to the old one. A fresh connection from that same worker reaches the new target.

    DNS expiry does not move established TCP sessions. Drain transactions and recycle pools gradually. Verify database identity using a known environment marker, reconcile writes and check that old sessions disappear before resuming.

    **What if DNS itself differs?** Compare configured resolvers, private zone association and remaining TTL. For planned changes lower the TTL at least one previous TTL in advance and plan connection retirement separately.

### 6. Local health passes but the service refuses connections

A web container answers on localhost:8080. A peer gets an immediate refusal on the pod IP. Where would you look first?

??? example "Solution and follow-up"

    Run `ss -lntp` in the web container. It shows `127.0.0.1:8080`. Compare a local request to loopback with one to the pod IP. Only loopback works. A refusal can also come from an active reject, so confirm the listener before changing network rules.

    Bind the application to the intended pod interface, commonly `0.0.0.0:8080` for IPv4 inside a pod. Keep access restricted to intended callers. Align the Service targetPort and probe port. Roll out one replica and verify readiness, EndpointSlice membership and a request through the Service.

    **What if it times out?** Check the destination address, routes, policies and return path. A timeout alone cannot identify which hop dropped traffic.

### 7. Python fails TLS verification after certificate renewal

A browser works. A fresh Python container reports “unable to get local issuer certificate.” How do you distinguish a chain problem from a client trust problem?

??? example "Solution and follow-up"

    From the affected environment, inspect the chain with the same CA bundle the application uses.

    ```bash
    openssl s_client -connect "$HOST:443" -servername "$HOST" \
      -verify_hostname "$HOST" -verify_return_error \
      -CAfile "$CA_BUNDLE" -showcerts </dev/null
    ```

    The server presents only the leaf, issued by an intermediate. A staging listener serving the leaf plus the intermediate passes with the unchanged client bundle. Deploy that chain on each TLS terminator. Retest from a clean Python process with verification enabled.

    **What if the full chain is present?** Check the trusted root, hostname, clock and whether the application uses a different CA bundle. SNI selects a virtual host. Hostname verification checks the identity it returned.

### 8. The API takes 1.4 seconds and the database looks idle

A fresh HTTPS request reports cumulative times of 0.010 s for DNS, 0.040 s for TCP, 0.090 s for TLS, 1.390 s for first byte and 1.400 s total. Which team should investigate?

??? example "Solution and follow-up"

    Reproduce from an affected client using a small read-only endpoint.

    ```bash
    curl -sS -o /dev/null -w 'dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} first=%{time_starttransfer} total=%{time_total}\n' "$URL"
    ```

    The interval after TLS until first byte is **1.300 s**. Download takes **10 ms**. The 1.300 s includes network and upstream time. Adding cumulative timers would double-count latency.

    Correlate a request ID across proxy and application traces. Here pool checkout takes 1.21 s and SQL takes 18 ms. A recent code change holds database connections during an external API call. Roll back that change, then shorten the transaction and release connections before remote work where semantics permit.

    **Why avoid immediately enlarging the pool?** Each replica consumes database capacity. Check the aggregate connection budget. Verify checkout wait, p95 latency and errors under comparable concurrency.

### 9. Each deployment causes five seconds of 502s

Steady-state checks pass. The proxy logs upstream resets during rollout. How would you separate startup failures from shutdown failures?

??? example "Solution and follow-up"

    Match upstream IPs and timestamps to pod readiness, termination events and application logs. Here requests fail on **old** pods just after SIGTERM. New pods serve successfully. The server exits while requests are still running.

    Pause the rollout. Keep sufficient ready capacity, coordinate endpoint withdrawal with proxy propagation, and allow active requests to finish within the termination grace period. Measure the required drain time. If failures instead hit new pods, verify readiness reflects actual startup completion.

    Repeat a rolling deployment under representative traffic, including slow requests. Check for resets, lost operations and duplicate submissions. Retry writes only with appropriate idempotency guarantees.

    **How I would say it:** “I’d identify which revision handled the failed requests. If they all hit terminating pods, I’d compare the last routed request with the worker exit time. Then I’d prove the fix by rolling again under load.”

### Weekend drill on a Linux VM

Use an empty temporary directory. In terminal A, run the following commands.

```bash
lab=$(mktemp -d) && python3 -m http.server 18080 --bind 127.0.0.1 --directory "$lab"
```

In terminal B, run `ss -lnt 'sport = :18080'` and `curl --noproxy '*' -i http://127.0.0.1:18080/`. Record the listener and status. Repeat with the VM's own non-loopback IPv4 address from `ip -br -4 addr`. Predict the outcome first.

**Expected result.** Loopback returns 200. The other address normally refuses because the socket only listens on loopback. If it times out, investigate local filtering. Stop the server with Ctrl+C and repeat the loopback test. Explain how the missing listener differs from a listener bound to the wrong address. Remove the empty directory with `rmdir "$lab"` in terminal A.

**Score yourself out of five.** Award one point each for impact, a safe mitigation, a test that separates two causes, a measurable recovery check and a prevention measure. Repeat any case scoring below four with one clue changed.

## Reading log

DesignGurus, *Grokking DevOps and SRE Interviews*, first four uploaded lessons, 30 December 2026. The grocery examples are course exercises. The project stories, design extensions and drills are personal interview preparation.

| Lesson | Review focus |
| --- | --- |
| What a DevOps Engineer Does | Deployment risk and delivery measures |
| DevOps, SRE, Platform, and Production Engineers | Role fit and error budgets |
| How a Code Change Reaches Production | Promotion gates and rollback |
| How DevOps and SRE Interview Loops Test the Job | Round-specific practice |

The next seven lessons covered processes, resource usage, filesystems, DNS, TCP, TLS and the HTTP request path. Section 07 applies them to simulated incidents.

**Next reading** — A Method for Troubleshooting.
