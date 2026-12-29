# Verify the Platform checkpoint

The [integration workflow](../.github/workflows/integration.yml) checks the release first, then exercises the browsers and containers independently. Hosted jobs use synthetic data and disposable configuration. Verification of live sign-in, transport and storage requires the connected development installation. Use the [quickstart](QUICKSTART-DEVELOPER.md) for prerequisites.

## Release and offline tests

Use a clean recursive clone with complete parent history. A working tree with untracked files in a component can fail the release audit. Preserve local work and test a clean checkout instead.

```sh
python3 -B releases/verify.py
python3 -B -m unittest discover -s tests/acceptance -v
make -C omega-identity test
(cd deploy/tls && python3 -B -m unittest discover -s . -v && go test -race ./... && go vet ./...)
```

| Area | Expected result |
| --- | --- |
| Release and configuration | Eight exact revisions, supported descriptor and approval. Reject changed bytes, reused credentials and inconsistent rollback details. Verify the preceding approvals and the list of newly added submodules. |
| Identity | Separate clients and audiences, explicit grants, safe provisioning, development and production isolation, certificate validation and a fresh login after recovery. |
| TLS | Reject unsupported routes and unsafe mappings. Verify protocol handling, certificate validation, private Services and restricted ingress. Run Go race tests and static checks. |

## Disposable registration test

```sh
python3 -B tests/acceptance/containers.py --engine podman
```

The Docker variant uses `--engine docker`. Allow image pulls and local builds. The test starts a disposable gateway, pipeline, PostgreSQL with PostGIS and Kafka. Require rejection of an unapproved descriptor, correct operator and viewer behavior, registration, a database readiness result, delivery and replay handling, saved state after replacing the gateway and revocation of a shared link. Ensure temporary resources are removed. The hosted job also checks restrictive source file permissions.

## Browser and component checks

Use Node 26.15.1. From the recursive checkout run the following commands sequentially so the browser runs do not rebuild the same output directory concurrently.

```sh
cd omega-hostui
npm ci
npm run typecheck --workspace @omega/hostui-components
npm test
npm run build
npm exec -- playwright install --with-deps chromium webkit
STACK_INTEROP=1 npm run test:e2e -- --browser=chromium --workers=2
STACK_INTEROP=1 npm run test:e2e -- --browser=webkit --workers=2
```

These checks cover synthetic browser fixtures and real Stack HTTP handlers with controlled dependencies. They do not use a production identity. The [HostUI plan](https://github.com/calvinvette/omega-hostui/blob/0c60c819e0c46605e29669fb2c45766b30172809/docs/TESTING_PLAN.md) also covers Capacitor sync. A store release or physical device pass is separate.

## Development environment and model routing

Use a recursive checkout with Node 26, Python 3.13 through uv and a Linux container engine. The [development workflow](../.github/workflows/development.yml) builds a standalone consumer from the published source, compares the generated definitions and runs a real device sign-in with disposable credentials. It exercises the five installed CLIs with external networking disabled and synthetic model replies.

```sh
python3 -B tests/acceptance/test_devcontainer.py -v
make -C omega-devcontainer install quality
make -C omega-llm-router install quality
make -C omega-devcontainer docker-build smoke
make -C omega-llm-router docker-build smoke
```

Run `make -C omega-devcontainer smoke` against the matching image to check Gortex tool discovery, Hindsight recall in both directions, blocked database overrides and the five terminal agents. Use synthetic records in a disposable workspace.

See [agent verification](https://github.com/calvinvette/omega-devcontainer/blob/e955738ce2f5fa21df2b38bc9f498fbb68c29e6e/docs/TESTING_PLAN.md) for cross-project streaming tests and [Identity acceptance](https://github.com/calvinvette/omega-llm-router/blob/160ccb375dfd42f7eaf65f7930e5a4aceb986d3b/docs/TESTING_PLAN.md) for the browser and temporary realm. Verify default denial, local role access, refresh, sign-out and denial after role removal. Use a separate private HTTPS fixture for cloud checks. A live model or a production account is unnecessary for CI.

## Connected installation

Use the [development setup](DEPLOYMENT.md) with a synchronized clock, trusted certificate and private mail and administration access on the operator host. Run the browser acceptance suite only with synthetic users and the local providers.

```sh
cd omega-identity
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-browser.txt
.venv/bin/python -m playwright install chromium
make acceptance PYTHON=.venv/bin/python
```

`OMEGA_FACTORY_VERIFY=1 make acceptance PYTHON=.venv/bin/python` additionally queues a real Jenkins job. Use it only when a new demonstration build is intended. Back at the parent root, compare evidence with `make -C omega-factory verify`. Check a newer completed build against the originally requested revision, including Nexus, Plane, MLflow and Argo CD. Leave deployment manual.

- Verify local email, authenticator enrollment and a fresh login after password recovery. The reset link alone must leave no active application session. Check account collision handling and authenticated linking of all three test providers.
- Confirm one UUID across sign-ins, single sign-on between HostUI and Factory Access, separate audiences, role removal and session revocation. Check that a Factory viewer cannot request a build. In connected mode reject shared human tokens at the Stack gateway.
- Check the native origin allowlist for identity discovery and reject an unrelated origin. Ensure role checks run on the server even when a client omits or changes UI controls.
- Save a view and subscribe to a trial alert. After a [planned restart](operations/platform.md#renew-certificates-and-restart-safely), reconnect via another linked provider, find the view and confirm a single inbox receipt. A second operator must not see private state. Compare active names and persistent volumes. Remove only test data created for the run.
- Use `make -C omega-stack verify-sharing`, `make -C omega-stack verify-agents` and `make -C omega-factory verify-agents` with the respective project environments. Check signed downloads and separate Skill registries, nested tool-call traces, opt-in memory and deletion. Follow the component test guides for prerequisites.

### Real providers and mail

Use the [Identity verification procedure](https://github.com/calvinvette/omega-identity/blob/015e2565d3f7587fa5ed2103904cb4d9813b5661/docs/TESTING_PLAN.md) on a separately configured deployment. Keep the fixture suite above on the development realm. Have the account owner link each provider from the authenticated profile, then sign out and sign back in with each one. Confirm a successful session on the same issuer and UUID. Verify that the Omega authenticator still applies and that each application honors its own grants. Test email verification and password recovery with an authorized mailbox. Keep credentials, links, codes and user identifiers out of test reports.

## Transport checks

Run `python3 -B deploy/tls/manage.py verify --host "$TLS_HOST"` with the same project, engine and address options used for publication. Verify the Identity issuer, redirect and portal on 8443–8445 separately. Test every intended interface using the certificate DNS name. Reject plaintext and confirm the leaf, expiry and trust chain.

| Client | Positive check |
| --- | --- |
| HTTPS | Sign in, run the registered action, inspect Factory Access, follow native Plane login and download a signed object. |
| PostgreSQL | Use `sslmode=verify-full` with trusted roots. Exercise SSLRequest and direct TLS where supported, then run `SELECT 42`. |
| Redis and Bolt | Authenticate over verified TLS. Expect `PONG` and a `RETURN 42` result over `bolt+s`. |
| Kafka | Fetch SSL metadata on both client ports. Ensure advertised names and ports match the public certificate endpoint. |
| Spark Connect | Negotiate HTTP/2 and execute `SELECT 42` from a verifying gRPC client. |

## Limits of the checks

The [cluster guide](../deploy/tls/README.md#private-kubernetes-routes) covers server-side dry runs. They cannot demonstrate scheduling, persistent volume binding, network policy enforcement or external DNS. Require a real rollout and allowed and denied client probes before opening cluster access. The local brokers and Mailpit cannot verify production social app credentials or SMTP delivery. Repeat the enrollment, recovery and revocation cases in a separate staging realm.
