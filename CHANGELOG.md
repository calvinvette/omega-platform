# Platform changelog

## 2026.12-dev.5 · Local development tools · 2026-12-29

- Added [Gortex and Hindsight Local Memory](DEVELOPER_QUICKSTART.md#use-gortex-and-hindsight-local-memory) to every DevContainer. VS Code can discover both local servers and terminal agents can opt in per session.
- Kept the approved Stack package and runtime settings unchanged. The rollback record restores all ten pins from the merged development baseline.

## 2026.12-dev.4 · Developer environment · 2026-12-29

- Added [Omega DevContainer](https://github.com/calvinvette/omega-devcontainer/tree/171e5f1ffa6735daf6f1fa29e41bd7956bed37ee) and [Omega LLM Router](https://github.com/calvinvette/omega-llm-router/tree/7158efc8c5b7225ba84fcf2237d8ca8f81dc6a40). The Platform and all ten projects include a development definition.
- Added a [DevContainer quickstart](DEVELOPER_QUICKSTART.md), Node 26, Python 3.13 with uv, editor and tmux support and routed Copilot, Codex, Claude Code, OpenCode and Pi sessions.
- Added optional Identity device login, separate local and cloud model grants, service keys, persistent UUID budgets and external TLS support for the gateway. Cloud access defaults off.
- Added consumer drift, disposable sign-in and isolated agent checks. Release recovery returns to the previous eight pins and retains the approved Stack package.

## 2026.12-dev.3 · Identity checkpoint · 2026-12-29

- Updated [Identity](https://github.com/calvinvette/omega-identity/commit/534345c518aed988dc94b40afabad33170b2b408) to supply LinkedIn's public signing key URL while retaining signature validation.
- Added [installation](https://github.com/calvinvette/omega-identity/blob/534345c518aed988dc94b40afabad33170b2b408/docs/INSTALLATION.md) and [backup and restore](https://github.com/calvinvette/omega-identity/blob/534345c518aed988dc94b40afabad33170b2b408/docs/BACKUP-RESTORE.md) runbooks. Clarified how to link providers and verify grants on the same Omega account.
- Recorded the previous Identity pin in the [rollback manifest](releases/compatibility.json). All seven other pins, the Stack solution approval and migration levels are unchanged.

## 2026.12-dev.2 · development checkpoint · 2026-12-28

### Added

- [Omega Identity](docs/specs/omega-identity.md) as the eighth public submodule, with the Platform MIT license and copyright. HostUI, Stack and Factory Access share Keycloak sign-in and enforce separate permissions. Development includes three local provider profiles and a private test mailbox.
- External TLS for published Podman web and data protocols, a containerized HostUI preview, certificate renewal checks and a private [Kubernetes route renderer](deploy/tls/README.md).
- A six-tool Factory verification workflow with a human deployment decision. Stack and Factory have independent MLflow 3.19.0 services, Skill registries, nested tool traces and opt-in agent memory.
- A [code atlas](docs/CODE_ATLAS.md) for every repository, with deployment instructions, endpoint references, test plans and rendered diagrams. The Platform workflow now checks Identity configuration and the TLS relay alongside the registered solution.

### Changed

- The [compatibility manifest](releases/compatibility.json) pins eight components. Recovery checks preserve the prior registered package approval and identify the submodule added since the previous release.
- A connected Stack requires its configured OIDC login for human users. The isolated registration trial retains disposable credentials. Linked accounts keep one issuer and UUID for permissions and saved state.
- Factory restricts access to its optional Kubernetes relay and correlates queued verification with a newer build of the requested revision. Password recovery requires a fresh sign-in with the enrolled authenticator.

## 2026.12-dev.1 · initial development baseline

Paired HostUI and its reusable components with the approved Stack pipeline solution. Added registration and lease checks, readiness execution, persistent views, Kafka-backed trial notifications, browser interoperability and disposable integration tests.
