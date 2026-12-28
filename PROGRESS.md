# Platform progress · 2026-12-28

## Completed

- [2026.12-dev.2](releases/compatibility.json) pins eight public repositories. The [code atlas](docs/CODE_ATLAS.md) links their exact revisions and describes how the four implemented projects work together. The previous seven-project release and its package approval are recorded for recovery.
- The registered Stack pipeline runs inside HostUI. A clean recursive checkout passed the release audit, 18 Platform acceptance tests and the disposable registration, PostgreSQL and Kafka test. The gateway preserved views and inbox state after replacement.
- Keycloak supports local registration, email verification, authenticator codes, authenticated provider linking and UUID-based grants. Local Google, GitHub and LinkedIn test issuers, development mail, cross-application SSO, denial, recovery and sign-out were exercised. Connected Stack rejects shared user tokens.
- Factory verifies one revision across GitLab, Jenkins, Nexus, Plane, MLflow and Argo CD. The most recent connected acceptance run verified build 8. Deployment stays manual. Factory and Stack use separate MLflow 3.19.0 and PostgreSQL installations. Skill registration, tool traces and isolated memory checks passed in both.
- After a full stop and restart, 50 containers returned across two Podman engines with all 74 volumes preserved. A linked identity recovered the same view and receipt. A second operator could not read the view. All 29 published ports passed certificate checks across three interfaces and refused plaintext. See the [operations guide](docs/operations/platform.md).
- Independent review led to narrower native origin access, scoped Factory network policies and a queued-build check tied to the original commit. Kubernetes manifests passed server-side validation.

## In progress

The public checkpoint is ready for cross-project review. Merge and deployment decisions remain with the owners. Core, CLI, Court Research and Message Analysis are in design. HostUI contains synthetic examples for the two domain workflows.

## Blockers and limits

Production sign-in needs approved social applications and SMTP credentials in a separate environment. Kubernetes requires an actual workload rollout and client checks. The live TLS checks covered the current host. Repeat them on each additional deployment with its own certificate. Native administration retains separate accounts. Review Plane guest membership before inviting anyone to the demonstration project.

## Next

1. Review the [release and recovery procedure](releases/README.md) and [test evidence](docs/TESTING_PLAN.md). Rehearse restoring consistent databases, volumes and private configuration on an isolated host.
2. Profile the largest HostUI build chunks before expanding the synthetic workflows. Exercise real devices and a staging identity provider before production use.
3. Add opt-in Gortex synchronization and Hindsight Local Memory integration independently in Stack and Factory. Retain separate stores, deletion tests and explicit access boundaries.
