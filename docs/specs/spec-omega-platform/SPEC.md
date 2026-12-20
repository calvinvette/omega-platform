---
id: SPEC-omega-platform
companions: ["contracts.md", "stack.md", "../../../Omega Platform - Initial Prompt.md"]
sources: []
---

# Omega Platform specification

**Status** · Proposed release contract, 20 December 2026. The [source brief](../../../Omega%20Platform%20-%20Initial%20Prompt.md) carries the full product scope. [Shared contracts](contracts.md) define proposed interactions. [Stack integration](stack.md) separates existing infrastructure from work still required. Follow the [build plan](../../superpowers/plans/2026-12-20-omega-platform.md) for sequencing and verification.

## Why

Analysts need to move from a search result to its evidence, understand incomplete processing and inspect related activity without accidentally broadening access. A platform operator must be able to install either solution, upgrade it independently and remove it without disrupting the other. A developer should be able to add a third solution without editing each client.

## Capabilities

| ID | Intent | Observable success |
|---|---|---|
| CAP-1 | An operator controls which code runs and who can see it. | An upstream principal or group bootstraps the administrator. A second workspace cannot discover restricted data through an API, saved view, alert, error row, agent tool or export. An unapproved package never executes. |
| CAP-2 | A solution announces what it can do on load and withdraws it on unload. | After replay, duplicates, a crash or a client restart, the shell and CLI converge on the same authorized, compatible installations. Disabling email has no effect on registration. |
| CAP-3 | An analyst can review court evidence or communications separately and follow an authorized link between them. | Each solution passes its own workflow with the peer absent. With both present, a permitted participant and time range open in the destination. A revoked link yields no identifying preview. |
| CAP-4 | An analyst can account for every search and document. | The same screen distinguishes no matches, partial results, failed processing and successful completion. A retry clears the current failure without erasing the first attempt or double-counting a document. |
| CAP-5 | An analyst can move between views without losing context. | A filtered set survives a switch to calendar or timeline. Two synchronized views seek and pause together. Phones and tablets support touch. Keyboard users can reach every action. |
| CAP-6 | Operators can explain and recover a run. | A run links permitted errors, logs, metrics and traces. Interrupted telemetry leaves progress intact. A disposable branch isolates writes and a restore exercise documents which state was recovered. |
| CAP-7 | Teams can extend and operate the platform safely. | A contract change produces tested version-aligned clients, CLI and package checks. An agent opens a PR with evidence. Only a human can approve merge and production deployment. |
| CAP-8 | Each solution and external project keeps its own release cycle. | Upgrade one reference solution, exercise both standalone modes and roll it back. No HLM or Pattern of Behaviour Legal checkout is required to install the platform. |

## Constraints

- One organization per installation for the first release. Every protected action carries an authorized workspace. A matter is a legal use of a workspace. Group membership and solution roles never bypass the underlying IAM policy.
- Registry approval applies to an exact package version and digest, including web code, mobile integrations, CLI plugins and Bash hooks. Approval, activation and user permissions are distinct checks.
- Keep domain records in the owning solution. Only authorized references cross the link boundary. Training, indexing, memory and exports require their own policy decisions. Examples and automated acceptance tests use synthetic data.
- Honor the chosen technologies and the substitution review in the brief. The parent and six new repositories use MIT. Dependencies, third-party solutions and data keep their own licenses.
- Court Research and Message Analysis have separate release artifacts. The initial pipeline visualizer ships in HostUI. Kafka carries lifecycle events through the Hub. Direct reads use an authenticated service interface.

## Release scope and ownership

| Owner | First demonstrable increment | Further work in the product brief |
|---|---|---|
| `omega-stack` | Reproducible local stack, native data branch and scoped recovery | Kubernetes profiles for AWS, GCP and RKE2, ingress, shared blocking and recovery drills |
| `omega-core` | Access decisions, registry, Hub, progress, errors and link resolution | Identity federation and SCIM, governed ingestion, GraphRAG, ML, client publication, sharing and monetization |
| `omega-hostui` | Authorized shell, worklist, pipeline view, error drill-down and linked timeline | Angular and community adapters, mobile parity, mapping, graph, spreadsheets, floorplans, 3D and playback |
| `omega-cli` | Discover and operate approved components, follow logs and resize the console | Versioned plugin compatibility, generated clients and tool integration |
| `omega-factory` | Repeatable development environment, review and human release controls | Engineering memory sharing, Agile integration and promotion across deployment profiles |
| `omega-court-research` | A saved search through document review and verifiable provenance | Additional approved sources and richer party, counsel and case review |
| `omega-message-analysis` | A communication import through participant filters and timed replay | Richer channels, multi-party graphs and authorized location overlays |

## Non-goals

No automatic case copying between solutions, execution of unapproved code, autonomous merges or deployments, or assumption that a search failure proves absence. Multi-organization hosting, the financial product and adapting Pattern of Behaviour Legal are outside the first release. HLM remains independent.

## Success signal

Run the [acceptance scenario](contracts.md#reference-scenario) on a clean installation. Record the exact Git pins, package digests, policy inputs and sanitized results. Demonstrate the operator can recover after broker interruption, revoke access and roll back one solution. The first integrated demo is a milestone. The later legal migration begins only after the completion review defined in the build plan.

## Assumptions and open details

The first demo can use synthetic fixtures and a local upstream identity provider. Release teams must decide retention periods, recovery objectives, offline evidence policy and acceptable workload limits before production qualification. Confirm the intended MCP2 interface, Google Sheets versus separate Google Slides support, and the meaning of RuVet before committing adapters. These details do not block the reference workflows.
