# Omega Platform

Omega is an open-source workspace for reviewing documents, data and related events. The first two planned solutions let analysts trace a court search back to its source records and review communications on a synchronized timeline. HostUI demonstrates those workflows with synthetic fixtures.

The [2026.12-dev.3 checkpoint](releases/README.md) connects HostUI to the registered Stack pipeline. It includes reusable components, saved views and a Kafka-backed inbox. Keycloak provides one account across HostUI, Stack and Factory Access. The [Identity installation guide](https://github.com/calvinvette/omega-identity/blob/534345c518aed988dc94b40afabad33170b2b408/docs/INSTALLATION.md) covers local testing, Google, GitHub, LinkedIn and SMTP. Factory runs its own CI/CD tools, MLflow and PostgreSQL. The [operations guide](docs/operations/platform.md) covers roles, ports, external certificates and restarts.

[Developer quickstart](docs/QUICKSTART-DEVELOPER.md) · [Code atlas and eight project maps](docs/CODE_ATLAS.md) · [Deployment](docs/DEPLOYMENT.md) · [Endpoints](docs/ENDPOINTS.md) · [Testing](docs/TESTING_PLAN.md) · [Progress](PROGRESS.md) · [Changelog](CHANGELOG.md)

## Start here

1. Read the [master specification](docs/specs/spec-omega-platform/SPEC.md) for outcomes, ownership and constraints.
2. Walk through the [reference scenario](docs/specs/spec-omega-platform/contracts.md#reference-scenario) to see how the two solutions handle incomplete searches, retries and access changes.
3. Use the [integrated build plan](docs/superpowers/plans/2026-12-20-omega-platform.md) for dependencies, review criteria and the definition of platform completion.

## Repository map

The repository links open each project's default branch. A recursive checkout uses the eight [pinned revisions](releases/compatibility.json). Core, CLI and the two independent domain solutions are still in design.

| Project | Responsibility | Planning documents |
|---|---|---|
| [Stack](https://github.com/calvinvette/omega-stack) | Data services, analysis, processing and the registered pipeline solution | [Stack specification and build plan](docs/specs/spec-omega-platform/stack.md) |
| [Core](https://github.com/calvinvette/omega-core) | Policy, authorized discovery, Notifications Hub and pipeline state | [Spec](https://github.com/calvinvette/omega-core/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-core/blob/main/docs/superpowers/plans/2026-12-20-omega-core.md) |
| [HostUI](https://github.com/calvinvette/omega-hostui) | Web and Capacitor clients, shared views and pipeline visualizer | [Spec](https://github.com/calvinvette/omega-hostui/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-hostui/blob/main/docs/superpowers/plans/2026-12-20-omega-hostui.md) |
| [CLI](https://github.com/calvinvette/omega-cli) | Scriptable operations and watch console | [Spec](https://github.com/calvinvette/omega-cli/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-cli/blob/main/docs/superpowers/plans/2026-12-20-omega-cli.md) |
| [Factory](https://github.com/calvinvette/omega-factory) | Engineering environments, review and human release controls | [Spec](https://github.com/calvinvette/omega-factory/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-factory/blob/main/docs/superpowers/plans/2026-12-20-omega-factory.md) |
| [Identity](https://github.com/calvinvette/omega-identity) | Keycloak, linked accounts, two-factor authentication and project roles | [Identity specification](docs/specs/omega-identity.md) |
| [Court Research](https://github.com/calvinvette/omega-court-research) | Search coverage, evidence provenance and case review | [Spec](https://github.com/calvinvette/omega-court-research/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-court-research/blob/main/docs/superpowers/plans/2026-12-20-omega-court-research.md) |
| [Message Analysis](https://github.com/calvinvette/omega-message-analysis) | Participant filters, conversation replay and authorized links | [Spec](https://github.com/calvinvette/omega-message-analysis/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-message-analysis/blob/main/docs/superpowers/plans/2026-12-20-omega-message-analysis.md) |

## Get the workspace

```sh
git clone --branch feat/platform-identity --recurse-submodules https://github.com/calvinvette/omega-platform.git
cd omega-platform
git submodule status --recursive
python3 -B releases/verify.py
```

For an existing clone with clean component checkouts, run `git submodule update --init --recursive` to use the selected parent revision. Publish component commits before updating their parent pins. Keep credentials, local profiles, evidence, research exports and private configuration outside public Git history.

The [initial prompt](Omega%20Platform%20-%20Initial%20Prompt.md) records the broader vision. The parent, Identity and the six other new projects use the [MIT license](LICENSE). Existing repositories, third-party packages and data retain their own terms.
