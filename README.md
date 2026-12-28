# Omega Platform

Omega is an open-source project for reviewing documents, data and related events. The first two solutions let an analyst trace a court search back to its source records or review communications on a synchronized timeline. Each ships independently. When both are installed, a permission-checked link can open related records in the other solution.

**Published baseline** · The [first development baseline](releases/README.md) pairs HostUI with the registered Stack pipeline. It includes a browser workspace, reusable components, saved views and a Kafka-backed trial inbox. The court and message workflows use synthetic fixtures. Core, CLI and the two independent domain solutions remain in planning.

**In development** · The integrated development environment adds a separate Factory for CI/CD, Keycloak sign-in across HostUI, Stack and Factory, and external TLS for web and data services. The [operations guide](docs/operations/platform.md) describes account setup, access boundaries, ports, renewal and restart checks. These changes are being tested locally. The [published compatibility manifest](releases/compatibility.json) still describes the original seven-project baseline.

## Start here

1. Read the [master specification](docs/specs/spec-omega-platform/SPEC.md) for outcomes, ownership and constraints.
2. Walk through the [reference scenario](docs/specs/spec-omega-platform/contracts.md#reference-scenario) to see how the two solutions handle incomplete searches, retries and access changes.
3. Use the [integrated build plan](docs/superpowers/plans/2026-12-20-omega-platform.md) for dependencies, review criteria and the definition of platform completion.

## Repository map

The links below open each project's current documentation. A recursive clone checks out the revisions pinned by this parent. The Identity preview requires a separate local checkout until its repository and pins are published.

| Project | Responsibility | Planning documents |
|---|---|---|
| [Stack](https://github.com/calvinvette/omega-stack) | Data services, analysis, processing and the registered pipeline solution | [Stack specification and build plan](docs/specs/spec-omega-platform/stack.md) |
| [Core](https://github.com/calvinvette/omega-core) | Policy, authorized discovery, Notifications Hub and pipeline state | [Spec](https://github.com/calvinvette/omega-core/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-core/blob/main/docs/superpowers/plans/2026-12-20-omega-core.md) |
| [HostUI](https://github.com/calvinvette/omega-hostui) | Web and Capacitor clients, shared views and pipeline visualizer | [Spec](https://github.com/calvinvette/omega-hostui/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-hostui/blob/main/docs/superpowers/plans/2026-12-20-omega-hostui.md) |
| [CLI](https://github.com/calvinvette/omega-cli) | Scriptable operations and watch console | [Spec](https://github.com/calvinvette/omega-cli/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-cli/blob/main/docs/superpowers/plans/2026-12-20-omega-cli.md) |
| [Factory](https://github.com/calvinvette/omega-factory) | Engineering environments, review and human release controls | [Spec](https://github.com/calvinvette/omega-factory/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-factory/blob/main/docs/superpowers/plans/2026-12-20-omega-factory.md) |
| Identity (local preview) | Keycloak, linked accounts, two-factor authentication and project roles | [Identity specification](docs/specs/omega-identity.md) |
| [Court Research](https://github.com/calvinvette/omega-court-research) | Search coverage, evidence provenance and case review | [Spec](https://github.com/calvinvette/omega-court-research/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-court-research/blob/main/docs/superpowers/plans/2026-12-20-omega-court-research.md) |
| [Message Analysis](https://github.com/calvinvette/omega-message-analysis) | Participant filters, conversation replay and authorized links | [Spec](https://github.com/calvinvette/omega-message-analysis/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-message-analysis/blob/main/docs/superpowers/plans/2026-12-20-omega-message-analysis.md) |

## Get the workspace

```sh
git clone --recurse-submodules https://github.com/calvinvette/omega-platform.git
cd omega-platform
git submodule status --recursive
```

For an existing clone with clean component checkouts, run `git submodule update --init --recursive` to use the selected parent revision. Publish component commits before updating their parent pins. Keep credentials, local profiles, evidence, research exports and private configuration outside public Git history.

The [initial prompt](Omega%20Platform%20-%20Initial%20Prompt.md) records the broader vision. The parent and six new projects use the [MIT license](LICENSE). Existing repositories, third-party packages and data retain their own terms.
