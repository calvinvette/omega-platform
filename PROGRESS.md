# Platform progress · 2026-12-29

## Completed

- [2026.12-dev.5](releases/compatibility.json) pins [ten projects](docs/CODE_ATLAS.md). All development definitions include [Gortex and Hindsight Local Memory](DEVELOPER_QUICKSTART.md#use-gortex-and-hindsight-local-memory). Rollback restores the ten `2026.12-dev.4` pins and preserves the Stack approval.
- The [developer workspace](DEVELOPER_QUICKSTART.md) passed local ARM64 and hosted amd64 builds. Both editors attached Pyright. Each consumer matched the pinned generator. Per-project settings survived a Dev Container CLI rebuild.
- Copilot CLI, Codex, Claude Code, OpenCode and Pi reached a local 35B model through the gateway at a configured 32,768-token context. A 22,036-token request and a synthetic function call passed. The temporary model server was stopped after testing.
- A disposable Keycloak realm passed the device grant, scoped UUID authorization, session renewal, logout and role removal. A private HTTPS fixture verified opt-in cloud routing without a paid provider.
- The production Identity deployment passed Google, GitHub and LinkedIn sign-in on one linked UUID with an Omega authenticator. Verified email delivery and password recovery through Gmail SMTP, role isolation across HostUI, Stack and Factory Access, and an isolated restore of the database backup.
- The registered Stack pipeline runs inside HostUI. With Node 26, the component type check, 22 unit tests and 25 browser tests each in Chromium and WebKit passed with the pinned Stack checkout. The previous eight-project checkpoint passed the release audit, 18 Platform acceptance tests and the disposable registration, PostgreSQL and Kafka test. The gateway preserved views and inbox state after replacement.
- Keycloak supports local registration, email verification, authenticator codes, authenticated provider linking and UUID-based grants. Local Google, GitHub and LinkedIn test issuers, development mail, cross-application SSO, denial, recovery and sign-out were exercised. Connected Stack rejects shared user tokens.
- Factory verifies one revision across GitLab, Jenkins, Nexus, Plane, MLflow and Argo CD. The most recent connected acceptance run verified build 8. Deployment stays manual. Factory and Stack use separate MLflow 3.19.0 and PostgreSQL installations. Skill registration, tool traces and isolated memory checks passed in both.
- After a full stop and restart, 50 containers returned across two Podman engines with all 74 volumes preserved. A linked identity recovered the same view and receipt. A second operator could not read the view. All 29 published ports passed certificate checks across three interfaces and refused plaintext. See the [operations guide](docs/operations/platform.md).
- Independent review led to narrower native origin access, scoped Factory network policies and a queued-build check tied to the original commit. Kubernetes manifests passed server-side validation.

## In progress

Review DevContainer first, Identity and the router next, the independent consumers in parallel and the parent last. Keep pinned commits reachable. The model gateway remains an optional deployment. Production model grants and cloud providers have not been enabled. Merge and deployment decisions remain with the owners. Core, CLI, Court Research and Message Analysis are in design. HostUI contains synthetic examples for the two domain workflows.

## Blockers and limits

Each installation needs its own approved provider callbacks, private credentials and mail setup. The development test issuers and Mailpit remain isolated from real accounts. Kubernetes requires an actual workload rollout and client checks. The live TLS checks covered the current host. Repeat them on each additional deployment with its own certificate. Native administration retains separate accounts. Review Plane guest membership before inviting anyone to the demonstration project.

## Next

1. Review the [release and recovery procedure](releases/README.md) and [test evidence](docs/TESTING_PLAN.md). Extend the verified Identity restore to a coordinated recovery of application databases, volumes and private configuration on an isolated host.
2. Profile the largest HostUI build chunks before expanding the synthetic workflows. Exercise real devices and a staging identity provider before production use.
3. Add opt-in Gortex synchronization and Hindsight Local Memory integration independently in Stack and Factory. Retain separate stores, deletion tests and explicit access boundaries.
