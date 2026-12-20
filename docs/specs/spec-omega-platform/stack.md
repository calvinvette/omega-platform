# Omega Stack integration specification and build plan

Baseline · [`omega-stack` at 64a7f0a](https://github.com/calvinvette/omega-stack/tree/64a7f0a850ff9e2dabf571715570c59a15af71a4). This plan belongs to the platform and leaves the stack’s own release process intact.

## Scope and acceptance

| ID | Operator need | Proof |
|---|---|---|
| ST-1 | Start a trusted workstation profile or render a cluster profile from the same service definitions. | Status reports each dependency separately. No rendered artifact contains resolved credentials. A public ingress cannot reach a private service without policy enforcement. |
| ST-2 | Fork a development database with native PostgreSQL copy-on-write and pair it with a lakeFS data branch. | Record the parent timeline, LSN, lakeFS revision and Git SHA. A child reads a seeded row, changes it, and the parent still returns the original value. A separate Delta write stays on the child. |
| ST-3 | Restore or retire a branch without mistaking it for a complete platform backup. | An interrupted fork can be reconciled without deleting the parent. Restored access grants, Kafka offsets, graph state, catalog entries, models and audit records each have an independent recovery result. |
| ST-4 | Observe and share data under limited authority. | A test recipient can read exactly the granted table. A sibling prefix and a revoked grant are denied. A failed pipeline is visible in scoped errors even when trace sampling is disabled. |

The existing [Neon control functions](https://github.com/calvinvette/omega-stack/blob/64a7f0a850ff9e2dabf571715570c59a15af71a4/deploy/neon/control.py) and [Neon tests](https://github.com/calvinvette/omega-stack/blob/64a7f0a850ff9e2dabf571715570c59a15af71a4/tests/test_neon.py) cover the native path. The [logical branch tool](https://github.com/calvinvette/omega-stack/blob/64a7f0a850ff9e2dabf571715570c59a15af71a4/deploy/tools/branch.py) still handles dump and restore. Select the mode explicitly and record it in the operation result. A failed native fork must never silently trigger a full database copy. Never promise a single atomic checkpoint across PostgreSQL, lakeFS, Kafka and Neo4j.

## Implementation plan

**Goal** · Verify local isolation, scoped sharing and operability before promotion. **Stack** · Compose, Kubernetes, Neon PostgreSQL, lakeFS, RustFS, Spark, Airflow, Kafka and the selected telemetry tools. Paths below are relative to `omega-stack`. New files are proposals.

- [ ] **ST-1 · Establish the baseline.** Run `uv run --no-project --python 3.12 --with-requirements requirements-dev.txt python -B -m unittest discover -s tests -v`. The planning baseline passed 15 tests, including eight Neon tests. Extend `tests/test_stack.py` with missing-secret and unintended-public-service cases. Exercise `deploy/k8s/render.py` against each target profile, check manifests and perform a cluster-side dry run in an isolated namespace. Save only redacted results.
- [ ] **ST-2 · Prove native isolation.** Add `tests/integration/test_neon_fork.py` with a disposable synthetic parent. Assert the returned child identifies its exact parent timeline and the same recorded data cut. Verify distinct child writes, concurrent reads, and denial of inherited privileged logins. Exercise the control path in `deploy/neon/control.py` and `compute.py`. Time the fork and record storage growth independently of logical restore.
- [ ] **ST-3 · Rehearse recovery.** Inject loss of the lakeFS response after a native fork and failure of the compute launch. In `tests/integration/test_recovery.py`, retry by operation ID and assert convergence or an explicit repair record. Test expiry, resume, invalid names, deletion barriers and preservation of main. Rehearse the logical fallback separately. Document quiescence, backup and restore order in `deploy/BRANCHES.md`.
- [ ] **ST-4 · Connect processing and diagnostics.** Use the sample DAG and generated fixtures. Configure workload identities, TLS and prefix-scoped reader grants. Verify denial outside the prefix and check a revoked recipient against both catalog and data access. Exercise the Hub with a stopped collector. Validate Grafana access, consumer lag alarms and recovery of the error worklist.
- [ ] **Qualify deployment.** Validate storage classes, concurrency, resource budgets, backups and recovery times on AWS, GCP and RKE2. Exercise Fail2ban at the proxy, Redis convergence and asynchronous PostgreSQL persistence. Prove a stale record cannot reapply an expired ban. Obtain human promotion approval per target.

Run destructive drills only against disposable fixtures. Record measured recovery times, the last durable reference in each store and any omitted state. An environment that has only passed unit tests remains unqualified for production.
