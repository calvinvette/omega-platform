# Omega Platform

Omega is an open-source workspace for reviewing documents, data and related events. The first two planned solutions let analysts trace a court search back to its source records and review communications on a synchronized timeline. HostUI demonstrates those workflows with synthetic fixtures.

The [2026.12-dev.5 checkpoint](releases/README.md) connects HostUI to the registered Stack pipeline. It includes reusable components, saved views and a Kafka-backed inbox. Keycloak provides one account across HostUI, Stack and Factory Access. The [Identity installation guide](https://github.com/calvinvette/omega-identity/blob/015e2565d3f7587fa5ed2103904cb4d9813b5661/docs/INSTALLATION.md) covers local testing, Google, GitHub, LinkedIn and SMTP. Factory runs its own CI/CD tools, MLflow and PostgreSQL. The [operations guide](docs/operations/platform.md) covers roles, ports, external certificates and restarts.

[Open the DevContainer](DEVELOPER_QUICKSTART.md) · [Developer quickstart](docs/QUICKSTART-DEVELOPER.md) · [Code atlas and ten project maps](docs/CODE_ATLAS.md) · [Deployment](docs/DEPLOYMENT.md) · [Endpoints](docs/ENDPOINTS.md) · [Testing](docs/TESTING_PLAN.md) · [Progress](PROGRESS.md) · [Changelog](CHANGELOG.md)

Every checkout includes a [shared development environment](DEVELOPER_QUICKSTART.md) with Node 26, Python and uv, tmux, Vim, Neovim and five terminal coding tools. The [LLM Router](docs/DEPLOYMENT.md#optional-llm-router) authorizes local and opt-in cloud models with separate grants and per-user quotas. Editing and builds work without a model server.

## Start here

1. Read the [master specification](docs/specs/spec-omega-platform/SPEC.md) for outcomes, ownership and constraints.
2. Walk through the [reference scenario](docs/specs/spec-omega-platform/contracts.md#reference-scenario) to see how the two solutions handle incomplete searches, retries and access changes.
3. Use the [integrated build plan](docs/superpowers/plans/2026-12-20-omega-platform.md) for dependencies, review criteria and the definition of platform completion.

## Repository map

The repository links open each project's default branch. A recursive checkout uses the ten [pinned revisions](releases/compatibility.json). Core, CLI and the two independent domain solutions are still in design.

| Project | Responsibility | Planning and development guides |
|---|---|---|
| [Stack](https://github.com/calvinvette/omega-stack) | Data services, analysis, processing and the registered pipeline solution | [Stack specification and build plan](docs/specs/spec-omega-platform/stack.md) |
| [Core](https://github.com/calvinvette/omega-core) | Policy, authorized discovery, Notifications Hub and pipeline state | [Spec](https://github.com/calvinvette/omega-core/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-core/blob/main/docs/superpowers/plans/2026-12-20-omega-core.md) |
| [HostUI](https://github.com/calvinvette/omega-hostui) | Web and Capacitor clients, shared views and pipeline visualizer | [Spec](https://github.com/calvinvette/omega-hostui/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-hostui/blob/main/docs/superpowers/plans/2026-12-20-omega-hostui.md) |
| [CLI](https://github.com/calvinvette/omega-cli) | Scriptable operations and watch console | [Spec](https://github.com/calvinvette/omega-cli/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-cli/blob/main/docs/superpowers/plans/2026-12-20-omega-cli.md) |
| [Factory](https://github.com/calvinvette/omega-factory) | Engineering environments, review and human release controls | [Spec](https://github.com/calvinvette/omega-factory/blob/main/SPEC.md) · [Plan](https://github.com/calvinvette/omega-factory/blob/main/docs/superpowers/plans/2026-12-20-omega-factory.md) |
| [Identity](https://github.com/calvinvette/omega-identity) | Keycloak, linked accounts, two-factor authentication and project roles | [Identity specification](docs/specs/omega-identity.md) |
| [DevContainer](https://github.com/calvinvette/omega-devcontainer) | Shared toolchain, Gortex, Hindsight Local Memory, terminal coding agents and editors | [Workspace quickstart](DEVELOPER_QUICKSTART.md) · [Rollout](https://github.com/calvinvette/omega-devcontainer/blob/e955738ce2f5fa21df2b38bc9f498fbb68c29e6e/docs/DEPLOYMENT.md) |
| [LLM Router](https://github.com/calvinvette/omega-llm-router) | Model aliases, Identity roles, UUID quotas and local or opt-in cloud inference | [Deployment](docs/DEPLOYMENT.md#optional-llm-router) · [API](https://github.com/calvinvette/omega-llm-router/blob/160ccb375dfd42f7eaf65f7930e5a4aceb986d3b/docs/ENDPOINTS.md) |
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

The [initial prompt](Omega%20Platform%20-%20Initial%20Prompt.md) records the broader vision. The parent, DevContainer, LLM Router, Identity and the six other new projects use the [MIT license](LICENSE). Existing repositories, third-party packages and data retain their own terms.
