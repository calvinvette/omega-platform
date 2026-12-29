# Omega Platform code atlas

Use this map to follow a change across the ten repositories in [2026.12-dev.5](../releases/compatibility.json). The parent selects compatible versions, exercises them together and supplies a shared TLS relay. The applications, data services and identity server live in their own repositories.

[Developer quickstart](QUICKSTART-DEVELOPER.md) · [Deployment](DEPLOYMENT.md) · [Endpoint index](ENDPOINTS.md) · [Test plan](TESTING_PLAN.md) · [Operations](operations/platform.md)

## Where to make a change

The links open the component atlases at the exact commits in this checkpoint. In a recursive clone, the same map is at `<project>/docs/CODE_ATLAS.md`.

| Project atlas | What it owns | Status |
| --- | --- | --- |
| [HostUI](https://github.com/calvinvette/omega-hostui/blob/0c60c819e0c46605e29669fb2c45766b30172809/docs/CODE_ATLAS.md) | Browser and Capacitor shell, reusable components, session, discovery and pipeline interaction | Running web app and optional preview |
| [Stack](https://github.com/calvinvette/omega-stack/blob/3371fb952fd7c27f69ae3b73cde4ab105cf9911b/docs/CODE_ATLAS.md) | Web gateway, registered solution, views, inbox, data plane and analysis MLflow | Running |
| [Identity](https://github.com/calvinvette/omega-identity/blob/015e2565d3f7587fa5ed2103904cb4d9813b5661/docs/CODE_ATLAS.md) | Keycloak realm, broker links, two-factor sign-in, UUID grants, mail and HTTPS access | Real providers and SMTP verified, separate local fixtures available |
| [Factory](https://github.com/calvinvette/omega-factory/blob/8a6464d4107ab0b6f0295937ba9b5e074ec0b5a3/docs/CODE_ATLAS.md) | GitLab, Jenkins, Nexus, Plane, Argo CD, development MLflow and Factory Access | Running with manual deployment |
| [DevContainer](https://github.com/calvinvette/omega-devcontainer/blob/e955738ce2f5fa21df2b38bc9f498fbb68c29e6e/docs/CODE_ATLAS.md) | Pinned toolchain, Gortex, Hindsight Local Memory, editor configuration, agent launchers and consumer generator | Available in all checkouts |
| [LLM Router](https://github.com/calvinvette/omega-llm-router/blob/160ccb375dfd42f7eaf65f7930e5a4aceb986d3b/docs/CODE_ATLAS.md) | Alias policy, token introspection, key lifecycle, per-UUID limits and inference streaming | Optional deployment, cloud off by default |
| [Core](https://github.com/calvinvette/omega-core/blob/def48a52902e03719690a75670af730aa2416671/docs/CODE_ATLAS.md) | Shared policy, discovery and notification contracts | Design |
| [CLI](https://github.com/calvinvette/omega-cli/blob/a2da8df9c2628836aa0ad0b6a076b529c67de7df/docs/CODE_ATLAS.md) | Command surface and watch console | Design |
| [Court Research](https://github.com/calvinvette/omega-court-research/blob/917a11a2baa9f7908a8b4575a9f841bb41afa054/docs/CODE_ATLAS.md) | Search coverage, source records and case review | Design |
| [Message Analysis](https://github.com/calvinvette/omega-message-analysis/blob/beb5d9894f611e2b20c5e36198ca77906570fa4d/docs/CODE_ATLAS.md) | Conversation timeline and authorized links | Design |

HostUI includes synthetic examples of the two domain workflows. The implemented registration and notification trial runs in Stack. The [master specification](specs/spec-omega-platform/SPEC.md) and [build plan](superpowers/plans/2026-12-20-omega-platform.md) describe the broader target.

## Running system

Start at HTTPS port 3000 to exercise the solution. Port 8443 manages the user's profile. Port 8445 shows delivery evidence. The same issuer and UUID identify a user across clients. Each API checks its own audience and grants. The three projects keep separate databases. Both MLflow installations have their own artifacts, Skills, traces and memory.

![HostUI, Identity and Factory with their private storage](diagrams/architecture.png)

[Architecture source](diagrams/architecture.mmd)

## Parent modules

| Entry point | Responsibility |
| --- | --- |
| [Submodules](../.gitmodules) and [compatibility manifest](../releases/compatibility.json) | Remote locations, exact commits, supported package, state levels and rollback |
| [Release audit](../releases/verify.py) | Compare the committed release, index, checked-out components, approval and previous parent |
| [Provisioning](../releases/configure.py) | Install the reviewed descriptor digest and separate credentials into private Stack configuration |
| [Integration workflow](../.github/workflows/integration.yml) and [acceptance tests](../tests/acceptance/) | Exercise release policy, browser interoperability and disposable infrastructure |
| [TLS manager](../deploy/tls/manage.py), [relay](../deploy/tls/main.go) and [cluster renderer](../deploy/tls/kubernetes.py) | Discover private Podman ports, terminate TLS per protocol and render private Kubernetes routes |
| [Operations](operations/platform.md) and [Identity specification](specs/omega-identity.md) | Account lifecycle, external interfaces and recovery expectations |

![Ownership of parent code and component repositories](diagrams/modules.png)

[Module map source](diagrams/modules.mmd)

## Use a model from the workspace

Every consumer pins the shared image source. The [workspace check](../tests/acceptance/test_devcontainer.py) compares both generated files with the released generator. The [development workflow](../.github/workflows/development.yml) exercises the Identity grant and runs the real terminal clients against local protocol fixtures. See the [DevContainer quickstart](../DEVELOPER_QUICKSTART.md).

With device login, the developer approves a public client in a browser. The router introspects the resulting token using its confidential client. For service keys it resolves the assigned UUID and grants locally. Each terminal session gets a temporary loopback ticket. The gateway checks the alias, role and budget before forwarding a request. Only the operator-selected provider receives the request. A failure ends the request without switching providers.

![Developer model request and authorization](diagrams/model-access.png)

[Model access source](diagrams/model-access.mmd)

## Sign in across applications

The browser completes separate authorization code flows with PKCE. Keycloak can reuse its session. A provider link requires authenticated proof. Matching email addresses alone never establish ownership. Stack stores views and inbox records by subject, independently of the role that permits the action. Use the [Identity installation guide](https://github.com/calvinvette/omega-identity/blob/015e2565d3f7587fa5ed2103904cb4d9813b5661/docs/INSTALLATION.md) to configure issuers and mail. Follow the [restore procedure](https://github.com/calvinvette/omega-identity/blob/015e2565d3f7587fa5ed2103904cb4d9813b5661/docs/BACKUP-RESTORE.md) to recover the realm and [test plan](TESTING_PLAN.md#connected-installation) to verify access.

![One user session with separate tokens and permissions](diagrams/identity.png)

[Sign-in source](diagrams/identity.mmd)

## Register and execute the Stack solution

Start at `omega-stack/deploy/tools/` for the pipeline and gateway and `omega-hostui/src/registry/` for client discovery. The runtime registers using a machine credential. The gateway checks a live lease and approved descriptor before exposing an action. A permission change must also take effect at execution. Kafka carries trial events. SQLite preserves the registry, views and deduplicated receipts across gateway replacement.

![Runtime registration, discovery and action authorization](diagrams/registration.png)

[Registration source](diagrams/registration.mmd)

## Compare one development revision

`omega-factory/deploy/identity/` owns the viewer and operator boundary. A request queues the fixed Jenkins job for the trusted revision. Compare the resulting build with all six tools. A successful build for another commit cannot satisfy the request. Native administrative accounts remain separate. Argo CD synchronization is a distinct operator decision.

![Verification starting from a push or an authorized request](diagrams/verification.png)

[Verification source](diagrams/verification.mmd)

## Renew external certificates

The [TLS runbook](../deploy/tls/README.md) covers per-host keys, loopback preview and read-only mounts. The Identity edge has its own lifecycle. A successful handshake verifies the endpoint certificate. Exercise signed URLs, database queries and the other real protocols before reopening network access.

![Certificate preflight, replacement and protocol verification](diagrams/certificates.png)

[Certificate source](diagrams/certificates.mmd)

## Build and release checks

Use Python 3.12+, Node 26.15.1 and Go 1.24+ with a C compiler for the race detector. Run the following in a clean full-history checkout. The final step creates and removes disposable containers. See the [test plan](TESTING_PLAN.md) for browsers and checks against a running installation.

```sh
python3 -B releases/verify.py
python3 -B -m unittest discover -s tests/acceptance -v
make -C omega-identity test
(cd deploy/tls && python3 -B -m unittest && go test -race ./... && go vet ./...)
python3 -B tests/acceptance/containers.py --engine podman
```

The [release procedure](../releases/README.md) pairs a reviewed package with pinned revisions. Publish component commits before the parent. Update the atlas links when a pin changes. A checkpoint does not authorize a merge or deployment.

![Checkpoint publication and independent integration checks](diagrams/checkpoint.png)

[Checkpoint source](diagrams/checkpoint.mmd)
