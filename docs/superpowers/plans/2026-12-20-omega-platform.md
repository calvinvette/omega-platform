# Omega Platform Implementation Plan

> Execute one checked task at a time with Superpowers executing-plans or subagent-driven-development. Each repository owns its tests and review. A human merges and deploys.

**Goal** · Ship a reproducible installation with isolated workspaces, two independently useful solutions and an authorized link between them.

**Architecture** · Core owns authoritative policy, registry state and pipeline projections. The Hub distributes lifecycle and issue events through Kafka. HostUI and the CLI consume authorized projections. Each solution owns its records. Factory supplies review and release evidence.

**Tech stack** · Omega Stack with Neon PostgreSQL, RustFS, lakeFS, Spark, Airflow, Kafka, OpenTelemetry, Prometheus and Grafana. TypeScript, Node.js 26, React, Angular adapters and Capacitor for the shell.

**Spec** · [Master specification](../../specs/spec-omega-platform/SPEC.md) · [Shared contracts and fixtures](../../specs/spec-omega-platform/contracts.md) · [Stack plan](../../specs/spec-omega-platform/stack.md)

## Global constraints

Single organization per installation, isolated workspaces, approved package digests only. No private corpus in examples or engineering memory. Validate scope in the receiving service on every link. Keep the two solution test suites runnable in isolation. Proposed files below are future deliverables. Nothing here authorizes deployment.

## Review focus

A late unload must not disable a newer release. A second replica must survive a peer crash. A partial search must remain partial after a successful retry. A stale link must reveal no preview. A busy or missing telemetry service must not turn pending work into success.

## Delivery order

| Milestone | Prerequisites | Demonstration and exit evidence |
|---|---|---|
| M0 · Reproducible baseline | Approved revisions | Clean recursive clone, manifest audit, isolated development profile, human release controls and test identities |
| M1 · Trusted extension surface | M0 | Approve an inert package, register two replicas, discover in web and CLI, revoke it, then replay delayed events |
| M2 · Independent workflows | M1 | Demonstrate court evidence and message replay separately. No peer API or live court login required. |
| M3 · Linked review | Both M2 demos | Run the shared scenario with both load orders, revocation, broker recovery, error history and isolated telemetry |
| M4 · Operational release | M3 | Exercise mobile, rollback, restore and deployment qualification. Publish a signed-off compatibility matrix and measured limits. |
| M5 · Platform completion | M4 | Review the remaining brief against evidence and obtain explicit acceptance of any deferrals before adapting Pattern of Behaviour Legal |

## M0 and M1 · Contracts before clients

- [ ] Create `tests/acceptance/fixtures/` in the parent with a synthetic organization, W1 and W2, two operators with different privileges, Analyst A and denied references. Store the example envelope fixtures in `omega-core/contracts/v1/`. Write `tests/acceptance/test_contracts.py` to reject unknown major versions and malformed or secret-bearing events. First prove a bad example fails, then require clean examples to pass.
- [ ] Follow the stack plan and Factory baseline. Produce `releases/compatibility.json` mapping each Git revision, package digest, protocol major, migration level and rollback target. Fail a test on any unknown or unapproved digest. Use an isolated profile for integration probes.
- [ ] Implement the Core identity and registry tasks, then the CLI discovery command and the empty HostUI shell against the same recorded contract. Add `tests/acceptance/test_lifecycle.py`. Reorder load, renew and unload records, stop one replica and advance the lease clock. Assert both clients agree after a revision gap.

## M2 and M3 · Evidence and interaction

- [ ] Implement the Core run projection and HostUI visualizer before connecting the court source. Send the shared R1 fixture through the Hub. `tests/acceptance/test_progress.py` must see three searches, two documents, one active failure before retry and zero afterward. Drop telemetry and duplicate incidents. Compare reconstructed state against the original revision.
- [ ] Exercise each standalone solution plan. Save a sanitized workbook and timeline snapshot with source references. Stop or omit the peer completely. Verify no startup failure, dead navigation or hidden network dependency.
- [ ] Add `tests/acceptance/test_links.py` with both solutions installed. Change role membership after issuing a reference, cross workspace boundaries, expire a link, remove a target and roll back the package. Assert no evidence copy, leaked label or orphaned action. Run `python -m unittest discover -s tests/acceptance -v` when these proposed tests exist. Require a clean result and attach the sanitized results to the review.

## M4 and M5 · Qualification and completion

- [ ] Verify keyboard, mouse and touch workflows, browser and mobile links, reduced-motion controls, read-only roles and error worklists. Pause and resume mobile clients during revocation. Prove hidden data cannot be recovered from a stale screen or local cache.
- [ ] Exercise signed package installation and failed hook rollback, credential rotation, restricted sharing and the independent store restores in the stack plan. Keep approvals, backup identifiers, actual recovery times and known exclusions in `releases/qualification.md`.
- [ ] Complete the extended component tasks. Trace every remaining brief item to a test or an explicit owner-approved deferral. Include SCIM, SDK publication, GraphRAG and model training, monetization, extended visualizations, third-party adapters, infrastructure targets and engineering memory. Record rationale, scope and review date for each deferral.
- [ ] A human release owner accepts the compatibility record, security tests and restore drill. Only then open a separate migration plan in Pattern of Behaviour Legal. Preserve its existing evidence and histories. Do not import that private repository into this parent.

For every milestone, review the smallest testable change, capture its failing case, implement, re-run the focused suite and the affected shared tests, then submit a scoped PR. Pin the new revision only after publication. A rollback restores the last accepted pins and package digests under a fresh runtime generation. Treat persisted data migrations separately from code rollback.
