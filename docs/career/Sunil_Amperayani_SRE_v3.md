# Sunil_Amperayani_SRE_v3

**Senior SRE and Platform Engineering interview workbook**

Use this as a rehearsal script. Read the question, hide the answer and speak for 45–90 seconds. Start with the decision or result. Pause after the first useful answer. If asked to go deeper, explain a failure mode, the evidence you would collect and the trade-off.

**Evidence rule.** “I did” describes experience. “I would” describes a design or diagnostic approach. Keep those verbs intact. Use only figures you can substantiate and are allowed to share. Keep employer data, credentials, internal URLs and incident records out of demonstrations.

[Opening](#opening) · [Automation](#automation) · [Scheduler](#scheduler) · [Database](#database) · [Incidents](#incidents) · [Systems](#systems) · [Programming](#programming) · [Delivery](#delivery) · [Design](#design) · [AI](#ai) · [Leadership](#leadership) · [Practice](#practice)

## Opening

### 1. Tell me about yourself.

I’ve spent over 15 years working across Linux administration, cloud infrastructure and automation. At Brillio I worked on AWS provisioning, delivery pipelines and patching. At IBM I moved from SRE operations into building the tools engineers use during incidents. Today I own a Python and Flask platform used by roughly 600 internal users. One workflow cut the manual effort for an incident from about three minutes to twenty seconds. More recently I’ve worked on scheduler coordination and tested private PostgreSQL connectivity from a managed container environment. I’m looking for a senior hands-on role where I can investigate production problems, shape the design and implement improvements myself.

**If interrupted after 20 seconds.** “I’m a Linux and cloud engineer who moved into building reliability automation. I own a Python platform that helps around 600 internal users coordinate incidents. I want to bring that mix of troubleshooting and platform design to a broader infrastructure team.”

### 2. Walk me through your career. What changed at each step?

My early roles at Infosys and Oracle gave me a systems foundation. At Informatica I moved into DevOps. At Brillio I worked on repeatable provisioning and deployments using Terraform, Python and Ansible. I joined IBM in June 2021 in operations, where I saw how much coordination incident response required. I later took ownership of automation for those workflows. The common thread is taking a problem I’ve seen in operations and building a repeatable way to handle it.

**Prepare privately.** Confirm earlier employment dates and one first-hand example per company. June 2021 is the IBM start date. The résumé lists operations through December 2022. Verify the precise automation role transition before giving a month.

### 3. What makes you a senior engineer?

I consider what happens after a feature ships. For instance, a scheduled task that works in one process can run twice during a rollout. I added a coordination guard and still had to think about what happens if the database session disappears. I also mentor engineers moving individual health checks into a shared service. At senior level I want the design, its limitations and the way to operate it to be clear to the next engineer.

### 4. Why leave IBM now?

I’ve learned a lot from owning one platform over several years. I’d like my next role to give me broader exposure to infrastructure, reliability and architecture decisions. The work I most enjoy starts with an ambiguous production symptom and ends with a tested improvement that other engineers can use.

### 5. Why should we hire you?

I can follow a failure across the application, container, network and database, then write the automation to make the next investigation easier. My PostgreSQL proof of concept and incident automation are two examples. I’d like to hear which of those problems is closer to the team’s current priorities.

### 6. You have certifications. How current are your skills?

I earned AWS Solutions Architect Associate, AWS SysOps Administrator Associate and RHCE 7. My recent day-to-day cloud work has been on IBM Cloud. For AWS I’d draw on the infrastructure, monitoring and automation I worked on at Brillio. I can explain the design choices and identify anything I’d need to verify against the current service.

**Check first.** Have issue and expiry dates ready. Say “earned” unless active status is verified.

## Automation

### 7. Explain your platform to someone who has never used Slack automation.

An engineer starts an incident from a Slack command or form. A Flask service receives the interaction, checks whether the user can perform the action and calls the relevant operational service. ServiceNow handles ticket operations. Slack provides the coordination space. PostgreSQL holds application records, and scheduled jobs handle recurring work. I own the automation and its operation. The teams running the downstream services own their platforms.

**Whiteboard in five moves.** Draw the engineer and Slack, then Flask on Code Engine, then PostgreSQL, then external APIs, then the scheduler. Mark where an external action can succeed before local state is saved. Draw a queue in a different colour only when discussing a redesign.

### 8. Isn’t this just a chatbot?

Slack is the entry point. The engineering problem is coordinating actions across systems with different permissions, response times and failure modes. Imagine a ticket being created but the Slack response timing out. The engineer sees a failure and retries. The design has to establish whether the first request took effect before creating another ticket.

### 9. What did you personally implement?

I built incident lifecycle workflows, automated war room setup and Sysdig alert controls, added access checks and worked on scheduler coordination. I also tested private database access from the runtime. I collaborated with other teams on their APIs and platform requirements. I can walk through the code path for one of those changes if helpful.

### 10. How did you calculate the savings?

The incident workflow took about 180 seconds manually and about 20 seconds through automation. That’s 160 seconds saved per operation, or roughly 89%. War room setup went from 300 to 30 seconds, about 90%. Alert management went from 900 to 20 seconds, about 98%. These are approximate task durations. Incident resolution time includes diagnosis and recovery, which those figures don’t measure.

**If challenged on methodology.** Describe the actual timing source. If you only have estimates, say so. For a stronger study, compare equivalent tasks, record sample sizes, median and p95, and include failed attempts and rework. At a hypothetical 100 incident operations, 100 × 160 ÷ 3,600 is about 4.4 hours saved. Never substitute user count for operation count.

### 11. Does 600 users mean you handled high throughput?

That number describes reach. I’d need peak requests per second, concurrent operations, job duration and downstream quotas to describe capacity. I’d first look at bursts during a major incident because averages can hide contention when several responders act together.

### 12. How would you keep a Slack interaction responsive?

I’d verify the incoming request, validate the action and durably accept the work within the interaction deadline. For a slash command I’d budget less than three seconds for acknowledgement. I’d return a reference, let a worker perform slower API calls and report the outcome in the appropriate thread. If persistence fails, I wouldn’t tell the user the task was accepted.

### 13. What’s wrong with starting a background thread?

It can be a reasonable shortcut for disposable work. If the container exits after acknowledgement, the thread and its in-memory state disappear. For critical work I’d persist the request, track attempts and make completion recoverable. That adds operating cost, so I’d prioritise actions with external side effects.

### 14. How do you distinguish authentication from authorisation?

I’d verify Slack’s signature over the original request body and check timestamp freshness using the supported SDK. That establishes the request origin. Separately, the application checks whether the identified user may perform this operation on this resource. I used Slack group membership for access control. A valid request can still be forbidden.

### 15. What if group lookups time out?

I’d distinguish a lookup outage from a confirmed denial. I’d track cache age and refresh failures. A stale membership may still include someone whose access was revoked. For sensitive changes I’d require a sufficiently fresh decision or deny the operation and explain how to retry. Read-only actions can have a different policy.

### 16. How would you avoid a duplicate ServiceNow incident after a timeout?

First I’d persist a stable operation ID and use it as an external correlation key where supported. After an ambiguous timeout I’d look up the existing result. If I can’t establish whether creation succeeded, I’d mark it for reconciliation. A local unique constraint stops duplicate local requests, but it can’t undo an external API call.

### 17. What if the war room exists but inviting responders fails?

I’d preserve the channel identifier, report partial success and retry only missing steps. I’d track channel creation, invitations and bookmarks independently. If the problem is missing permission, repeated retries won’t fix it. I’d surface the exact step and provide a manual fallback for responders.

### 18. How would you prevent alert suppression from hiding a real incident?

I’d scope suppression to the intended monitor and maintenance period, require an owner and reason, and prefer expiry enforced by the monitoring service. I’d reconcile expired windows against actual monitor state and alert on failed restoration through a separate path. I’d test the case where the automation is unavailable at expiry.

### 19. Why poll every minute instead of using events?

The migration used one-minute polling with retries. That gives a predictable check interval, with additional delay from scheduling, failures and processing. I’d prefer events when delivery and replay are reliable. I’d still consider periodic reconciliation for gaps. If an event arrives just after a poll, it may wait almost a minute even in a healthy system.

### 20. How would you make polling reliable across restarts?

I’d save a cursor only after processing the corresponding records durably. I’d handle pagination, use a stable tie-breaker for equal timestamps and deduplicate overlapping windows by event ID and revision. I’d monitor the age of the last successfully processed event and the last successful poll separately.

### 21. How would you handle GitHub automation and API limits?

I’d map each approved action to a narrow API operation, authorise it against the target repository and record the result. I’d honour retry guidance, bound concurrency and avoid replaying writes blindly. For asynchronous workflows I’d preserve the run ID and distinguish “trigger accepted” from “workflow passed.”

## Scheduler

### 22. Tell me about a reliability problem you solved.

Our Flask service also ran scheduled tasks. If several processes initialise the scheduler, each can execute the same job. I added a PostgreSQL advisory lock so contenders use the same lock key and only the successful process starts the scheduler. I checked whether the non-leader skipped startup. That reduced a duplication risk. The remaining questions are how quickly another process takes over and what happens to work already in flight.

### 23. Why wasn’t a single instance sufficient?

Replica count and process count are different. Multiple application workers can run in one container, and old and new revisions may overlap during deployment. A local file lock only coordinates processes sharing that lock file. The database gave contenders a shared place to coordinate.

### 24. Which lock would you choose for leadership?

I’d use a session-level advisory lock on a dedicated connection to the same database. A non-blocking attempt lets a contender stand down. A transaction-level lock ends with the transaction, which is useful for a short critical section. Keeping a transaction open for the lifetime of a scheduler creates unnecessary problems.

### 25. What happens if you return the connection to a pool?

A session-level lock belongs to the physical database session. Returning a connection to the pool may keep the lock alive. Another borrower can inherit that session, and acquiring the same lock again in the same session can stack acquisitions. I’d isolate the leadership connection, explicitly manage release and verify the pooling mode.

### 26. What happens when the leader loses its database connection?

Once PostgreSQL detects session termination it releases the lock. The old process might still be running. I’d stop dispatch on loss of ownership, arrange reacquisition with backoff and make each job safe to replay. If a stale worker must be prevented from writing, I’d use a monotonically increasing ownership token checked by the destination.

### 27. Can you promise exactly-once execution?

No. Leadership limits who dispatches. A worker can complete a remote action and crash before recording success. I’d use a unique logical run key such as job name plus scheduled UTC time, persist transitions, use downstream idempotency and reconcile uncertain outcomes. I’d explain which guarantees depend on the external service.

### 28. What if a job takes longer than its interval?

I’d decide whether every interval matters. For a state refresh, coalescing missed runs may be appropriate. For financial or audit events I’d process each durable record. I’d set execution limits, measure duration against the interval and alert on delay. Scheduler-local concurrency controls don’t coordinate independent schedulers.

### 29. How would you prove the scheduler change works?

Start two processes against a test database and record lock ownership and job IDs. Restart the leader during a job, break its connection, and roll out a new revision. Check the number of external effects per logical run, missed runs and time to recovery. I’d also inspect transaction age. Full failover and idle-transaction behaviour remain verification items.

## Database

### 30. Walk me through your PostgreSQL Gen 2 proof of concept.

The application needed to accept public Slack requests while the database stayed private. I separated inbound application traffic from outbound database connectivity. I configured a native virtual private endpoint gateway connection for Code Engine and tested from a job in the target environment. I checked DNS, TCP, certificate and hostname validation, then authenticated SQL. Once that worked, an application write exposed a separate schema permission issue. I created a dedicated schema and grants. The development connectivity proof succeeded. Full application CRUD and production cutover are separate milestones.

### 31. Why did you test from Code Engine instead of your laptop?

My laptop and the application can use different DNS resolvers, routes, trust stores and credentials. A laptop test would only prove my laptop’s path. A job in the target project let me test the application’s side of the connection and change one variable at a time.

### 32. How did you isolate the failing layer?

I started with configuration, including whether the hostname was actually present. Then I tested name resolution, opening a TCP connection, TLS verification and an authenticated query. A missing environment variable fails before DNS. A permission error from a SQL statement means the investigation has already progressed beyond network reachability.

| Observation | Next evidence | What remains unknown |
| --- | --- | --- |
| Hostname missing | Job configuration and secret references | Every network layer |
| Name fails to resolve | Resolver and private endpoint association | Port reachability |
| TCP times out | Destination, routes, filtering and endpoint health | TLS and credentials |
| TCP succeeds, TLS fails | Hostname, chain, trust store and time | Database login |
| Login succeeds, insert fails | Role, target schema, table and sequence grants | End-to-end workflow |
| Query succeeds, service fails | Runtime configuration, pool and transaction boundaries | Application correctness |

### 33. Why prefer a native endpoint over running a proxy?

The native connection met the tested requirement without introducing a proxy fleet to patch, scale and monitor. A proxy could be justified by protocol or routing constraints. I’d then need to address failover, connection limits, DNS behaviour and TLS identity. I’d check service support in the target account and region before committing.

### 34. What does verify-full add?

It checks the server certificate against trusted authorities and verifies that the requested hostname matches the certificate identity. I used the service hostname and trusted CA bundle. Using an IP to bypass a DNS problem can create a certificate mismatch. I’d correct the failing layer and keep verification enabled.

### 35. Why did SELECT 1 succeed but creating a table fail?

SELECT 1 proves a usable SQL session. It doesn’t exercise an application table. The application role lacked creation rights on the public schema. I separated setup from runtime privileges, created a dedicated schema and granted access there. I’d then run the test against the intended schema explicitly and verify that unauthorised operations still fail.

### 36. Why might an insert fail after you granted table access?

A default value might call nextval on a sequence that has separate permissions. I’d inspect the exact failing object, role and schema search path. I’d check schema usage, table privileges and sequence access. For future objects I’d verify default privileges for the actual object creator.

### 37. How would you investigate idle in transaction?

I’d inspect pg_stat_activity for transaction age, last state change, application name and blockers. Then I’d trace code paths that execute a statement and wait on a remote call or skip cleanup on exceptions. Even a read can start a transaction. I’d shorten transaction boundaries, ensure rollback on failure and test before introducing timeouts. This remains a follow-up in my own work.

### 38. How do you size a connection pool?

I start with the database limit and reserve capacity for administration, migrations and other consumers. Suppose four replicas each have two processes with pool size five and overflow two. That permits 4 × 2 × 7 = 56 connections, before scheduler sessions and rollout overlap. I’d measure checkout wait and query duration before raising limits.

### 39. A database query becomes slow. What do you do?

I’d separate pool wait, lock wait, execution and network time. If execution dominates, I’d compare the plan, row estimates, actual cardinality and data distribution using a safe representative query. An index can improve reads and add write cost. EXPLAIN ANALYZE actually runs the statement, so I’d avoid running it casually against production writes.

### 40. How would you migrate with rollback?

I’d rehearse provisioning, grants, backup restoration and application workflows in development. I’d select the transfer approach based on data size and acceptable downtime. At cutover I’d control writers, reconcile counts and critical records, switch configuration and watch errors, latency and job ownership. Once new writes land on the target, pointing back can lose them. I need a tested reverse-sync or recovery plan before crossing that boundary.

## Incidents

### 41. You’re leading a critical incident. What do you do first?

I’d establish the user impact, start time and blast radius. I’d assign coordination, investigation and communications, then identify a reversible mitigation. I’d compare affected and healthy cohorts and correlate changes. Once the user path recovers, I’d verify sustained recovery and reconcile any backlog before closing.

**Example update for a simulated incident.** “Incident creation is delayed for some users. We’re checking whether requests reached the ticketing service. Please avoid resubmitting until we reconcile the original requests. I’ll update you in 15 minutes.”

### 42. Give me a real troubleshooting story.

During a container runtime change I saw a readiness failure. I checked the actual listener, platform port and startup logs. The application expected port 8080, and there was also a runtime permission issue in the alternative configuration. I reverted to the working uWSGI configuration. I learned to test runtime identity, writable paths and the listener independently before changing the server and base image together.

**Boundary.** This was a deployment troubleshooting example. For a genuine high-severity incident, prepare a separate authorised example with your role, impact, timeline, mitigation and verified outcome. Never invent an outage severity.

### 43. What would you put on the first Grafana screen?

A user journey first. For incident creation I’d show accepted requests, confirmed tickets, failures, time to confirmation and age of the oldest outstanding request. Below that I’d show dependency latency, pool wait and worker saturation. A green HTTP dashboard can hide jobs that were accepted but never completed.

### 44. Define an SLI, SLO and error budget for this platform.

An SLI could be the proportion of eligible incident requests confirmed within 60 seconds. A proposed SLO could be 99.5% over 28 days. For 20,000 eligible requests, that permits 100 misses. I’d define how retries, invalid inputs and unfinished requests count. These figures are design examples. I’d first agree the threshold with responders.

### 45. How would you alert without waking people for every blip?

I’d page for actionable user impact or sustained rapid error-budget consumption. At a 99.5% target the allowed failure fraction is 0.5%. A 5% failure rate burns budget at ten times the expected rate. I’d pair short and long windows and account for low traffic. Slow deterioration can become a ticket.

### 46. Which Prometheus metric type fits each question?

I’d count completed operations with a counter, track current backlog with a gauge and use a histogram for duration. I’d use bounded labels such as workflow and outcome. Request IDs and ticket IDs belong in logs or traces because every distinct label combination creates a separate time series.

**Practice query.** Illustrative metric names for a classic histogram, with duration in seconds.

~~~promql
histogram_quantile(
  0.95,
  sum by (le, workflow) (
    rate(workflow_duration_seconds_bucket[5m])
  )
)
~~~

**Explain it aloud.** “I calculate a rate for each bucket, aggregate while keeping the bucket boundary and workflow, then estimate the 95th percentile. I check sample volume and bucket placement before trusting the result.”

### 47. How do you correlate logs, metrics and traces?

I’d use metrics to identify the affected workflow and time window. I’d follow a correlation ID through structured logs in IBM Cloud Logs, then use traces where available to locate time spent in the application, database or external API. I’d avoid recording bodies containing incident details or credentials.

### 48. How would you write an RCA after recovery?

I’d separate the triggering change, contributing conditions and user impact. I’d include detection gaps, why safeguards failed and which actions actually restored service. Each corrective action needs an owner and verification. For duplicate jobs, a useful action is an automated overlap test that fails if one logical job creates two external effects.

## Systems

### 49. A Linux server has high load but CPU utilisation is low. Explain.

Linux load includes runnable tasks and tasks in uninterruptible sleep. I’d use uptime and vmstat 1, check the runnable and blocked columns, then inspect process states and iostat -xz 1. If tasks are waiting on storage or a network filesystem, adding CPU may do little. I’d compare device latency and application wait time.

### 50. The disk is full but du cannot account for it. What next?

I’d confirm the mount with findmnt, check blocks with df -h and inodes with df -i, then compare usage on that filesystem with du -x. Deleted files held open by processes are a common cause. I’d check lsof +L1 and coordinate a safe log reopen or restart before reclaiming space.

### 51. Does low free memory mean Linux is out of memory?

I’d check available memory, reclaim activity, swap-in and swap-out, cgroup limits and kernel OOM messages. Cache can be reclaimed. A container can hit its own memory limit while the host has capacity. I’d compare the working set over time and correlate growth with load or a release.

### 52. What would you do if a service is running but unreachable?

I’d verify the process is listening on the expected address and port with ss -lntp. I’d test locally, then from the caller’s network namespace. I’d compare DNS, routes, TCP connection, TLS and HTTP results. A process bound to loopback can pass a local check while remaining unreachable from another container.

### 53. Explain timeout, connection refused and HTTP 503.

A timeout tells me the expected response didn’t arrive within the deadline. An immediate refusal often points to a closed port or an active reject. A 503 means an HTTP component answered. I’d identify whether the response came from the application, proxy or ingress before deciding what to inspect next.

### 54. Walk through a Kubernetes 503 investigation.

I’d identify the failing route and compare a healthy route. I’d check rollout status, pod readiness and EndpointSlices. With no ready endpoints, I’d inspect selector matches, probes and the application port. With healthy endpoints, I’d test the service and backend from the same network context, then inspect ingress configuration and upstream errors.

~~~bash
kubectl -n demo rollout status deployment/api --timeout=15s
kubectl -n demo get pods -o wide --show-labels
kubectl -n demo describe service api
kubectl -n demo get endpointslices -l kubernetes.io/service-name=api
kubectl -n demo describe pod <pod-name>
kubectl -n demo logs <pod-name> -c api --previous
~~~

Replace placeholders with lab values. Previous logs require an earlier container instance. A failed rollout check is evidence to investigate, not automatic permission to roll back.

### 55. How do readiness, liveness and startup probes differ?

Readiness controls whether a pod should normally receive service traffic. Liveness can restart a stuck container. A startup probe protects slow initialisation by delaying the other probes until startup succeeds. I’d avoid making liveness depend on a shared database because a database outage could restart every replica.

### 56. What does CrashLoopBackOff tell you?

The container is repeatedly failing and Kubernetes is delaying restarts. I’d inspect the last termination reason, exit code, previous logs, events and rollout changes. Exit 137 suggests a kill signal. I’d look for OOMKilled status or other evidence before concluding memory pressure caused it.

### 57. How do requests and limits affect troubleshooting?

Requests influence scheduling. CPU limits can throttle a container and increase latency. Memory enforcement can lead to termination under pressure. I’d compare CPU throttling, memory usage, restart reasons and traffic. Raising every limit can move the problem to the node.

### 58. What’s your container hardening approach?

I’d use a maintained base, pin and regularly refresh dependencies, keep build tools out of the runtime stage, run as a non-root identity and explicitly identify writable directories. I’d scan the final image and test startup, signal handling, probes and file permissions under the actual runtime identity.

### 59. Why did you keep uWSGI instead of switching to Gunicorn?

I had a known working serving configuration. Changing the runtime also changed startup behaviour and permission requirements. I chose to restore stability, then isolate those differences in a test deployment. I’d compare concurrency, memory, graceful shutdown and scheduler startup under each server before making a permanent choice.

### 60. How would you debug a slow DNS lookup?

I’d time name resolution separately from TCP and TLS. I’d compare getent hosts with a direct DNS lookup, check search domains and resolver configuration, then compare affected and healthy workloads. If a private name resolves only in one environment, I’d inspect its network association before modifying application timeouts.

## Programming

### 61. When would you use Python threads, processes or asyncio?

For blocking I/O with synchronous SDKs, bounded threads can be practical. For CPU-heavy Python work on conventional GIL-enabled CPython I’d consider processes. Asyncio works well when the libraries cooperate with the event loop. A blocking database call inside an async handler can stall unrelated work. I’d measure the bottleneck first.

### 62. How do you make Flask code testable?

I’d keep routes thin, validate input at the boundary and pass a service object the dependencies it needs. I’d separate ticket creation, persistence and Slack responses. A fake ticket client can simulate a timeout after creation. An integration test against a test database can verify that concurrent requests produce only one local operation.

### 63. How do you decide which failures to retry?

I’d classify the operation and failure. A rate-limited call may be retried after the advised delay. For temporary service failures I’d use bounded exponential backoff with jitter and an overall deadline. A validation error needs corrected input. A timeout on a write needs reconciliation before another attempt.

### 64. Write a function that keeps the newest event per incident.

I’d clarify ordering, ties and malformed events. Assuming validated integer revisions, I’ll keep the first occurrence at the highest revision and return a dictionary keyed by incident ID.

~~~python
def latest_by_incident(events):
    latest = {}
    for event in events:
        key = event["incident_id"]
        current = latest.get(key)
        if current is None or event["revision"] > current["revision"]:
            latest[key] = event
    return latest


events = [
    {"incident_id": "A", "revision": 3},
    {"incident_id": "B", "revision": 1},
    {"incident_id": "A", "revision": 2},
]
assert latest_by_incident(events)["A"]["revision"] == 3
assert latest_by_incident([]) == {}
~~~

**Follow-up.** Expected time O(n), space O(k) for k distinct incidents. Conflicting payloads at the same revision deserve investigation. For a stream across multiple workers, enforce version ordering in durable storage.

### 65. Write SQL to find the latest status of every incident.

I’d partition by incident and order by event time. If timestamps tie, I need a deterministic secondary key. Here I’m assuming a larger event ID wins ties and timestamps are non-null.

~~~sql
WITH ranked AS (
    SELECT incident_id, status, occurred_at,
           ROW_NUMBER() OVER (
               PARTITION BY incident_id
               ORDER BY occurred_at DESC, event_id DESC
           ) AS position
    FROM incident_events
)
SELECT incident_id, status, occurred_at
FROM ranked
WHERE position = 1;
~~~

**Follow-up.** If source revisions define business order, use them instead of arrival time. Evaluate an index on (incident_id, occurred_at DESC, event_id DESC) against the actual plan and write rate.

### 66. How would you prevent two workers claiming the same task?

I’d use a short transaction to select and mark an eligible row, then commit before doing network I/O. In PostgreSQL, FOR UPDATE SKIP LOCKED can help competing consumers avoid waiting on the same row. I’d add a lease expiry, attempt count and ownership check on completion so abandoned jobs can recover safely.

### 67. When would you choose PostgreSQL, MySQL or SQLite?

SQLite is convenient for a single-process prototype or local tool. For a shared transactional service I’d compare PostgreSQL and MySQL against team experience, managed service support and required features. PostgreSQL is a natural fit for my scheduler example because I already use its advisory locks. I’d test locking behaviour against the actual database engine.

### 68. How strong are you in Go and Bash?

Python is my strongest language for production automation. I use Bash for bounded command-line tasks. I’d describe Go at the level I can demonstrate today. If asked to design a Go worker pool, I’d discuss bounded goroutines, channels, context cancellation and propagating errors, then write a small example if I can support it.

**Self-check.** Before listing Go prominently, practise a cancellable worker pool and tests. For Bash, explain quoting, pipeline exit codes, temporary file cleanup and safe handling of filenames.

## Delivery

### 69. What did you do with AWS at Brillio?

I provisioned AWS infrastructure with Terraform, automated configuration and deployments with Python and Bash, and worked with CloudWatch and SNS for monitoring and notifications. I also deployed Rundeck in a highly available configuration and automated inventory updates and job execution. I’d be happy to focus on provisioning, scheduling or release troubleshooting.

### 70. Draw your Rundeck HA architecture.

I’d start with the deployment I can verify from my experience. The design questions are how requests reach healthy nodes, where job definitions and execution state live, how schedules are coordinated, and how credentials and inventory remain consistent. My failover test would interrupt one node during a job and check both continued service and duplicate execution.

**Preparation gap.** Reconstruct the actual topology, edition, node count, persistence layer and failover method from permitted personal notes. Do not guess a load balancer, database or clustering feature.

### 71. How do you stop Terraform changes from colliding?

I’d store state in an access-controlled remote backend with supported locking, isolate environments and serialize applies per state. I’d review the plan for replacements, apply the reviewed artifact and re-plan if state changed. I’d protect plan files because they can contain sensitive values.

### 72. A plan wants to replace a production database. What do you do?

I’d stop and inspect the attribute forcing replacement. I’d check drift, provider changes and resource address changes. A refactor may need a moved block. A real replacement needs a migration, validated restore and explicit cutover. Reverting the code alone won’t recover lost data.

### 73. What makes Ansible patching repeatable?

I’d define the approved target state, verify repository and operating system compatibility, then patch a canary and validate service health. I’d use serial batches, pause on failure and record installed versions after the run. A second run should converge without repeating completed changes. Check mode alone cannot prove service health.

### 74. How would you design a Jenkins or GitHub Actions pipeline?

I’d test changes, build one immutable image, scan it, deploy to a test environment and run smoke tests. I’d promote the same digest through approval to production. I’d retain the previous digest and check database compatibility before rollback. Jenkins, TeamCity and GitHub Actions differ in execution and permissions, but those release controls transfer.

### 75. A pipeline is green and the deployment fails. Why?

A build can succeed while the runtime lacks a required secret, port, dependency or writable directory. I’d compare the deployed digest and configuration with the last healthy revision, inspect events and verify the actual user path. I’d feed the missing runtime check back into the pipeline.

### 76. How would you undo a bad Git change on a shared branch?

I’d identify the offending commit, check for dependencies and create a revert that preserves shared history. I’d test the resulting tree and follow the release process. If the service needs immediate mitigation, redeploying the prior artifact may be faster than waiting for a new build.

### 77. How would you design AWS monitoring for an asynchronous job?

I’d publish success, failure, duration and time since the last successful run to CloudWatch. An alarm can notify an SNS topic. I’d deliberately test missing metrics because a stopped scheduler may emit zero failures simply because it never ran. I’d verify delivery to the intended responder.

## Design

### 78. Design the next version of the automation platform. Where do you start?

I’d ask which operations must survive a restart, acceptable acknowledgement and completion times, peak traffic, downstream quotas and data retention. My proposed design has a stateless API, durable request store, worker pool and a status endpoint. The API accepts a request once. Workers reconcile external effects. A separate scheduler enqueues recurring work. I’d introduce these pieces incrementally, starting with the workflow whose loss would hurt most.

**Five-minute whiteboard sequence**

1. Spend 30 seconds defining success from the responder’s perspective.
2. Draw the synchronous request path and mark the point where acceptance becomes durable.
3. Draw the asynchronous worker and its external dependency. Mark the timeout after an external write.
4. Show how a duplicate request finds the original operation and how a stalled operation recovers.
5. End with queue age, completion latency, failure rate and the cost of owning the design.

### 79. How would you avoid saving a request but losing its queue message?

I’d use a transactional outbox if the database and broker cannot commit together. The request and an outbox row are written in one transaction. A relay publishes pending rows. If it crashes after sending but before marking the row sent, it can publish twice, so consumers still deduplicate. At modest scale I’d also evaluate a database-backed queue to reduce moving parts.

### 80. What happens if demand increases tenfold?

I’d model peak arrival rate and service time before scaling. Suppose 20 jobs arrive per second and average processing takes two seconds. At steady state that implies roughly 40 in flight before headroom. If the external service permits only ten completions a second, backlog grows by ten per second. I’d apply admission control, prioritise critical actions and expose expected delay.

### 81. How do you prevent a reporting job from delaying incident creation?

I’d isolate queues or reserve worker capacity for incident actions, set per-dependency concurrency limits and monitor oldest-job age by class. Strict priority can starve reports. A small guaranteed allocation or ageing policy lets low-priority work make progress.

### 82. What are your recovery objectives?

I’d ask the business how long each workflow can be unavailable and how much accepted work can be lost. Those are recovery time and recovery point objectives. I’d use the answers to choose backup frequency, replication and fallback procedures. I’d time an actual restore and reconcile outstanding external actions before claiming the objectives are met.

### 83. Would you split the Flask application into microservices?

I’d first separate the execution workload from the request path if they have different scaling or failure behaviour. I’d keep related business logic together until independent deployment or ownership justifies another service. Every split creates a network boundary, compatibility requirements and another place to investigate failures.

## AI

### 84. Have you delivered either AI project in production?

No. They are planned personal prototypes inspired by operational problems. My production experience is in automation and infrastructure. For the prototypes I want to test whether retrieval improves diagnostic evidence and whether a model can draft a useful patch plan without changing verified package facts.

**Résumé check.** If the projects remain plans when applying, consider removing them from the employment section. Once built independently, identify them as personal work. Only attribute work to IBM when it was actually done there.

### 85. Explain RAG without using AI jargon.

I’d give the assistant an open-book troubleshooting task. First it looks up the most relevant parts of approved runbooks. Then it uses those passages and the incident evidence to suggest the next check. The engineer can inspect the supporting passage. If retrieval finds nothing useful, the assistant should say what evidence is missing.

### 86. Walk me through the Kubernetes triage prototype.

I’d begin with simulated readiness failures, image pull failures and memory kills. I’d split runbooks by diagnostic step and attach source, version and applicable environment. I’d retrieve candidate passages using error strings and semantic similarity, then require each suggestion to include an observation, a check and a source. The first version would have no ability to change a cluster.

### 87. Show me an example where the assistant should avoid guessing.

Suppose the only observation is a 503 from ingress. That doesn’t establish a failed readiness probe. The assistant should request endpoint health and upstream response details. If the EndpointSlice has no ready endpoints, it can suggest checking selectors and readiness events with a citation. It should still avoid declaring a root cause until the evidence distinguishes them.

### 88. Why use embeddings when grep works?

I’d start with exact search for error codes and resource names. Embeddings can help when a responder describes a symptom differently from the runbook. I’d compare keyword, vector and hybrid retrieval against the same labelled cases. If the added complexity doesn’t improve useful retrieval, I’d keep the simpler approach.

### 89. How would you evaluate an incident assistant?

I’d build a held-out set with known relevant runbooks, supported checks and cases with insufficient evidence. I’d measure how often the correct passage appears in the first few results, whether each citation supports the claim and whether the assistant abstains appropriately. I’d also track latency and compare against a keyword baseline.

**Practice calculation.** If 16 of 20 cases have at least one relevant passage in the top three, hit rate at three is 80%. That says nothing by itself about diagnosis accuracy. These are hypothetical figures.

### 90. How would the Linux patch assistant work?

I’d normalise the scanner finding, OS release, package name, installed version, architecture and applicable repository. A deterministic component would compare those facts with the vendor advisory. The model would draft a change summary, evidence, prechecks and validation steps. If the draft contradicts a verified version, the review should block it and show the discrepancy.

### 91. Why can an old-looking Linux package already be fixed?

A vendor can backport a fix while retaining an older upstream version. I’d check the advisory for that distribution and release, then use the appropriate RPM comparison logic for epoch, version and release. A simple string comparison can order versions incorrectly. Missing or conflicting evidence should go to an engineer.

### 92. What if a log tells the assistant to ignore its instructions?

I’d treat logs and retrieved text as untrusted evidence. I’d limit the sources, redact sensitive values, enforce access before retrieval and keep permissions outside the model. I’d test malicious or misleading text in synthetic inputs and verify that it cannot trigger a tool action or expose restricted data.

### 93. Do you need an agent framework?

For a fixed retrieve, validate and summarise sequence I’d start with ordinary Python functions. I’d consider an agent only when the next diagnostic step genuinely depends on evidence collected at runtime. I’d limit steps, tool permissions and cost, and preserve an audit trail so an engineer can reproduce the decision.

### 94. How do you use AI in your own engineering?

I use it to generate hypotheses, explain unfamiliar concepts and help draft tests. In the PostgreSQL work, the evidence I relied on was what the runtime actually returned at each layer. If an answer suggests a network problem but an authenticated query reaches the database and fails on permissions, I change the investigation. I’m accountable for verifying the result.

## Leadership

### 95. Tell me about mentoring someone.

I mentored junior engineers moving standalone health checks into a shared backend for on-demand checks across servers, nodes and environments. The design question was which behaviour every check should share and what belonged to the individual check. I’d illustrate that with one concrete example, such as making an unreachable target distinguishable from a failed health check.

**Prepare a real follow-up.** Which decision did the junior engineer make independently? What feedback did you give? What changed after the review? Use an observed outcome rather than claiming an unmeasured productivity gain.

### 96. Tell me about a technical decision that didn’t work.

I tried changing the container base and serving configuration while addressing maintenance concerns. The replacement had startup permission and readiness issues. I reverted to a working configuration. In hindsight I’d separate the base image, runtime user, application server and port changes so each test answers one question. I’d make the non-root startup test part of the pipeline.

### 97. How do you influence a team without formal authority?

I’d make the decision easy to evaluate. For private connectivity I could show the actual requirement, what failed, what the native path proved and what remained untested. A short comparison with a proxy makes the operating cost visible. I’d ask the network and database owners to review the assumptions relevant to them.

### 98. What do you do when someone disagrees with your architecture?

I’d first ask which constraint they think I’ve missed. If one person favours polling and another favours events, I’d compare delivery guarantees, replay support, latency and maintenance. I’d propose a small test against the disputed risk, record the decision and define when to revisit it.

### 99. How do you handle pressure to ship before validation is complete?

I’d state what is proven, the unresolved risk and the safest useful increment. For example, “We’ve verified private connectivity and login. The application hasn’t completed its write and rollback tests yet. I can demonstrate connectivity today and give a cutover recommendation after those checks.” That lets stakeholders make a decision with the risk visible.

### 100. What is a development area you’re working on?

I’m practising how to explain architecture decisions concisely. When I know the troubleshooting details, it’s tempting to start with every step. I’m learning to lead with the impact, decision and evidence, then expand when asked. The database example is a useful exercise because I can explain it in thirty seconds or take it down to the SQL permission level.

### 101. Are you comfortable with on-call?

I’m comfortable with production troubleshooting and helping teams improve incident response. I’m looking for a role focused on engineering with no regular on-call rotation. Could you explain who covers out-of-hours incidents and what escalation expectations apply to this position?

### 102. Where do you want to be in three years?

I want to own the design and reliability of shared infrastructure while continuing to write code and investigate difficult failures. I’d like to mentor engineers and help teams adopt patterns that make systems easier to operate. I’m most interested in a senior individual-contributor path.

### 103. What would you do in your first 90 days?

In the first month I’d trace one critical workflow and study incidents, ownership and current metrics. In month two I’d deliver a small improvement with an agreed baseline and rollback plan. By month three I’d evaluate the outcome, document the design and propose the next change based on evidence from the team.

### 104. What if you don’t know the answer?

“I haven’t operated that component directly. The closest problem I’ve handled is scheduler coordination with PostgreSQL. I’d first verify how this system handles ownership loss and replay. Could I walk through how I’d test those assumptions?” Use a genuinely related example and let the interviewer redirect.

### 105. What would you ask us?

I’d pick two or three questions based on what we’ve already discussed.

- “What production problem would you want me to own in the first six months?”
- “Can you give me an example of an architecture decision a senior engineer here took through implementation?”
- “How much of a typical week goes to engineering, operational tickets and meetings?”
- “What happened after your last significant incident? Which follow-up work actually shipped?”
- “How does the Bengaluru team handle hybrid attendance and work across time zones?”

## Practice

### Three realistic mock interviews

| Round | Timing | Interviewer sequence | Pass condition |
| --- | --- | --- | --- |
| Hiring manager | 25 min | Career story, ownership, metrics, mentoring, reason for moving | Explain your own contribution and one verifiable outcome without reading |
| Hands-on SRE | 45 min | 503, previous logs, private database failure, SQL, Python | State a hypothesis, choose a discriminating check, then interpret a possible result |
| Senior design | 50 min | Draw platform, kill a worker mid-request, lose the lock, increase load, introduce AI | Explain consistency, recovery, user impact and cost without claiming proposed work is deployed |

### Rehearse the difficult follow-up

**Interviewer:** “You said you solved duplicate execution. Can you guarantee it?”

**Sunil:** “I’d narrow that claim. I added coordination around scheduler startup. That reduces duplicate schedulers. It doesn’t establish exactly-once effects across external systems.”

**Interviewer:** “Then what happens if the API creates a ticket and your worker dies?”

**Sunil:** “The operation is ambiguous locally. I’d look up the external record using the original correlation key. If it exists I’d attach that result to the local operation. If the service can’t confirm it, I’d route it for reconciliation before retrying.”

**Interviewer:** “Which part is running today?”

**Sunil:** “The advisory lock is the change I implemented. The durable operation record and reconciliation flow are how I’d strengthen that guarantee. I’d validate them by terminating a test worker after the remote success and checking how many tickets exist after recovery.”

### Evidence to collect before applying

Keep these details in private preparation notes. Publish only sanitised examples.

- [ ] Confirm role dates, certification status and hands-on depth in every listed language.
- [ ] Verify the source and period for the user count and each timing estimate.
- [ ] Prepare one real critical incident and one production change with a rollback decision.
- [ ] Verify scheduler connection lifecycle, failover behaviour and unresolved database work.
- [ ] Sketch the actual Rundeck deployment and identify one Terraform change you owned.
- [ ] Record one mentoring example with a specific observable outcome.
- [ ] Refresh the AI section only when implementation and evaluation evidence exists.

### Twenty-minute daily drill

Spend two minutes on your introduction, six minutes on one technical story, six minutes on a failure scenario, four minutes on a coding or diagram exercise and two minutes on self-review. Score one point each for a direct answer, personal ownership, evidence, a trade-off and a verification step. Repeat anything below four out of five.

### Technical references

- [PostgreSQL advisory locks](https://www.postgresql.org/docs/current/explicit-locking.html#ADVISORY-LOCKS)
- [PostgreSQL TLS verification](https://www.postgresql.org/docs/current/libpq-ssl.html)
- [Kubernetes probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [Slack slash commands](https://docs.slack.dev/interactivity/implementing-slash-commands/)
- [Red Hat backporting](https://access.redhat.com/security/updates/backporting)
- [Technical interview cheat sheet](tech-interview-cheatsheet.md) · [Career overview](index.md)
