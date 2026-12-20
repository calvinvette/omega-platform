# Shared contracts for the first integrated release

These are proposed v1 interfaces for the seven repositories. They describe behavior to build and test. The canonical machine-readable schemas will live in `omega-core/contracts/v1/`. Publish a compatibility matrix with each release. Add optional fields within v1. Use a new major version for incompatible changes and refuse incompatible actions without hiding unrelated ones.

## Access and package lifecycle

One installation belongs to one organization. A workspace may represent a matter. Derive the principal and organization from the authenticated session. Check workspace membership, role, requested action, resource scope and underlying IAM permission on each protected operation. A delegated administrator cannot grant beyond their scope. Revoke access across API reads, stored views, streams, exports and caches. Record subject, decision, workspace, action, time and correlation ID in a restricted audit log. Never include tokens or evidence text.

| Operation | Proposed contract | Failure behavior |
|---|---|---|
| Approve a release | An operator approves `solutionId`, `version`, artifact digest, declared capabilities, client entry points, required permissions and hook digests. | A changed digest needs new approval. No entry point or hook runs before verification. |
| Load or unload | An authenticated runtime submits `POST /v1/registrations` with `operation`, `installationId`, `generation`, `instanceId`, `sequence`, `manifestDigest` and `eventId`. Core validates the lease holder and returns `202` with a receipt after durable acceptance. | An invalid signature, stale runtime credential or unapproved release fails closed. A repeat of the same request returns its receipt. Reusing its ID for another payload is a conflict. |
| Discover | `GET /v1/workspaces/{workspaceId}/solutions` returns the authorized active set, compatible actions and a revision. Subscribe to scoped changes after the revision. | Re-fetch on a gap or expired cursor. Do not expose raw broker topics to clients. |
| Open related records | `POST /v1/workspaces/{workspaceId}/links` accepts `sourceRef`, `targetAction`, optional `participantRef` and UTC `from` and `to`. Return an opaque, short-lived `linkId` scoped to principal, workspace and destination. | Reject requests outside the source policy. Resolve with `POST /v1/workspaces/{workspaceId}/links/{linkId}/resolve`. Recheck source, target, membership, mapping and active version. Return one neutral unavailable result for missing or denied targets. |

Core assigns a monotonically increasing installation generation per approved activation. Multiple replicas have separate instance leases. Load, renew and unload are asynchronous through the Notifications Hub on Kafka. Persist accepted changes and an outbox atomically. Partition lifecycle events by installation, deduplicate by event ID, and apply only newer sequences within the current generation and instance. Retain unload tombstones across replay. The last active lease controls availability. A crashed replica expires without a clean unload. Lease length and renewal interval are configurable. Approval revocation takes effect at authorization time even while the broker is offline.

An example lifecycle event on `omega.lifecycle.v1` follows. The broker audience is restricted to platform services.

```json
{
  "schemaVersion": 1,
  "eventId": "ev-21",
  "type": "solution.loaded",
  "installationId": "install-7",
  "solutionId": "omega-message-analysis",
  "generation": 3,
  "instanceId": "worker-2",
  "sequence": 1,
  "manifestDigest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "occurredAt": "2026-12-20T14:00:00Z",
  "correlationId": "corr-7"
}
```

The Hub announces availability. The authenticated link service carries an analyst's intent. Court Research offers `court.cases.open.v1` and Message Analysis offers `messages.timeline.open.v1`. A compatible action requires a valid participant mapping. Never infer a person's identity from a display name alone. Use an inclusive start and exclusive end for ranges. The destination reads its own records. New copies, automatic synchronization and cross-workspace lookups are outside this contract.

## Pipeline events and diagnostics

Producers emit `omega.progress.v1` through an authenticated ingestion endpoint or service identity. A run belongs to one workspace. A search may produce many documents. The same document may occur in several searches. Preserve each association while counting a distinct document once per run. A retry increases `attempt`, preserving previous errors and source references.

```json
{
  "schemaVersion": 1,
  "eventId": "ev-45",
  "type": "document.failed",
  "workspaceId": "W1",
  "solutionId": "omega-court-research",
  "runId": "R1",
  "searchId": "S1",
  "documentId": "D2",
  "attempt": 1,
  "sequence": 3,
  "stage": "processing",
  "errorCode": "EXTRACT_FAILED",
  "occurredAt": "2026-12-20T14:05:00Z",
  "correlationId": "corr-7"
}
```

- A search moves from `triggered` to `running` and ends in `complete`, `partial`, `failed` or `cancelled`. An explicit complete search may return zero results. A missing event is unknown. A successful document retry cannot erase partial search coverage.
- A document moves through `discovered`, `downloaded`, `processing`, `processed`, then `complete` when required outputs and provenance are durable. A failure records the stage and attempt. A new attempt can resume from the last valid checkpoint. Repeated terminal events do not create new documents or alerts.
- Deduplicate by producer and event ID. Order by attempt and sequence within a workspace, run and entity. Buffer missing transitions for reconciliation. Reject conflicting duplicates, retain late evidence in history and never regress the current state. Persist events and projections in PostgreSQL. Rebuild and compare counts after replay.
- `GET /v1/workspaces/{workspaceId}/runs/{runId}` returns coverage, counts, entity state, last update and revision. `GET /v1/workspaces/{workspaceId}/errors` supports time, solution, run, stage, severity, resolution state and cursor filters. Each row includes a safe error code, occurrence, attempt, references and correlation ID. Raw diagnostics require a separate permission.
- Associate optional Airflow DAG, run, task, map index and attempt identifiers with domain events. One task can process several documents. One document can traverse several tasks. [Airflow Grid and Graph](https://airflow.apache.org/docs/apache-airflow/2.11.0/ui.html) support operations drill-down. A green task cannot certify coverage. Check Airflow access before opening its UI.
- The Hub routes a sanitized incident through Kafka to authorized subscribers according to preferences. Deduplicate deliveries per incident, attempt, recipient and channel. Retry provider failures separately from the underlying pipeline. External messages carry a safe summary and an authenticated link. Case titles, snippets, contact details and tokens stay out of notifications.

## Observability and resilience

Use OpenTelemetry to propagate trace context and correlate structured logs across HTTP, Kafka, workers and task retries. Prometheus collects bounded metrics by service, stage and outcome. Keep principal, document, matter, trace and run IDs out of metric labels. Grafana presents latency, failure rate, consumer lag and stale projections. Restrict aggregate dashboards to operators. Use authorized APIs for matter detail.

For the first implementation, store restricted searchable error summaries, audit references and processing state in PostgreSQL. Use Kafka to buffer sanitized events. Define independent retention and deletion policies for logs, traces, metrics, evidence and audit history. Decide long-term trace storage from measured volume. Telemetry loss cannot alter processing results. Report a stale timestamp when the consumer falls behind. Never turn absence of telemetry into success.

## Reference scenario

Use fictional data in two isolated workspaces, `W1` and `W2`. Give Analyst A only `W1` access. An approved operator controls packages. Keep all external delivery in a recording test sink.

1. Load Court Research alone. Trigger run `R1`. Search `S1` returns `D1` and `D2`, `S2` completes with zero hits, `S3` is partial and also returns `D1`. Show three searches, two distinct documents, both `D1` source references and incomplete coverage.
2. Complete `D1`. Fail `D2` during extraction. Replay the failure twice. Expect one active error, one permitted notification per enabled channel and no unauthorized disclosure. Complete attempt 2, then deliver a late failure from attempt 1. Expect two completed documents, zero active errors, preserved history and a still-partial search.
3. Run Message Analysis alone with two participants sharing a display name. Filter by one verified participant reference and a time interval. Verify the other person's records stay out and an event exactly at the end is excluded.
4. Load both solutions in either order. Open the verified participant's timeline from Court Research. Remove the user's target permission and replay the link. Expect no preview or data. Repeat with a `W2` reference, an expired token and a revoked package.
5. Restart a consumer, replay stale registrations, stop one replica, then let the final lease expire. Both clients lose only the unavailable action. Reinstall a newer generation, roll it back under a fresh generation and confirm standalone operations remain intact.
