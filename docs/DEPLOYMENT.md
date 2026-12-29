# Deploy the integrated development workspace

Run commands from the Platform root in the [verified recursive checkout](QUICKSTART-DEVELOPER.md). For account enrollment, grants, ports and restart checks use [Platform operations](operations/platform.md). For an isolated registration test use the [test plan](TESTING_PLAN.md).

## Choose the installation

| Environment | What to use |
| --- | --- |
| Disposable integration | `tests/acceptance/containers.py` with Podman or Docker. Random loopback address, synthetic data and temporary credentials. |
| Persistent development | Rootless Linux Podman for Identity, Factory and the external TLS listeners. The tested setup runs Stack on a separate Podman machine. A native Stack is also supported. |
| Kubernetes evaluation | Stack and Factory render their own resources. Use private Services, approved images and the [TLS renderer](../deploy/tls/README.md#private-kubernetes-routes). Validate against the intended cluster. |
| Staging or production | Provision separately with a new issuer, database, provider credentials, SMTP, approved images, network controls and a tested recovery plan. This checkpoint does not promote or deploy to either target. |

## Prepare the host

1. Choose one DNS name per installation. It must resolve to the intended interfaces from clients and from the application containers. Restrict access to trusted clients before starting services. Keep the admin, development mailbox and plaintext application ports on loopback.
2. Supply the external PEM chain and key for that name. The [relay runbook](../deploy/tls/README.md) describes file locations, permissions and interface selection. Install the issuing CA in all relevant trust stores. Use each machine's own pair.
3. Record engine connections, running image IDs and volume names before updates. Back up the private configuration, Identity database, gateway SQLite state, Factory and Stack databases, Kafka state and corresponding artifacts consistently. Keep a rollback copy outside the checkout. Never initialize new storage in place of a missing mount.
4. Verify `python3 -B releases/verify.py` before generating settings. Retain the image IDs produced by the component builds. The [compatibility manifest](../releases/compatibility.json) pins sources and package approval. Deployment images and credentials are supplied separately.

```sh
export TLS_HOST=omega.example.org
python3 -B deploy/tls/manage.py build
```

Replace the example name throughout. Use native Linux Podman with `pasta`, a compatible Compose provider, OpenSSL and the prerequisites in the project guides. Commands below assume a new development installation. On an existing host preserve completed bootstrap steps and private settings.

## Start Identity

The commands below create a development realm with local Google, GitHub and LinkedIn test providers and Mailpit. For real accounts, use the [Identity installation runbook](https://github.com/calvinvette/omega-identity/blob/f9eb9ef89796502aafa7cf0c4d264a52ba6121ae/docs/INSTALLATION.md) instead. It covers external certificates, provider callbacks, Gmail SMTP and application connections. `make init` creates development settings even when the directory name contains `production`.

```sh
make -C omega-identity init HOST="$TLS_HOST"
```

In the generated private settings, set `stack_tls_port` to `3000` for the standard Stack edge. Confirm the issuer, hostname and development profile before proceeding. Preserve `~/.config/omega-identity/settings.json` and the adjacent operator credential. `OMEGA_IDENTITY_CONFIG` selects a separate settings file. Do not commit any of them.

```sh
make -C omega-identity up
curl --fail --silent --show-error "https://${TLS_HOST}:8443/realms/omega/.well-known/openid-configuration" >/dev/null
```

Keep production and development databases, credentials and volumes separate. A different public issuer changes the identity key. Review migration and take a [verified backup](https://github.com/calvinvette/omega-identity/blob/f9eb9ef89796502aafa7cf0c4d264a52ba6121ae/docs/BACKUP-RESTORE.md) before changing an existing realm.

## Prepare the two applications privately

- Follow [Stack deployment](https://github.com/calvinvette/omega-stack/blob/024c3bf94b895fec2732f608c5f77afe0c3c9868/docs/DEPLOYMENT.md). Set `STACK_BIND_ADDRESS=127.0.0.1`. Use the certificate name for both advertised Kafka hosts, the MLflow allowlist and external sharing URLs. Retain private broker addresses. Provision the reviewed Stack digest as described in [release activation](../releases/README.md#activate-an-existing-development-stack). Build both the pipeline and the gateway using the pinned HostUI sibling. Start the private Stack with `make -C omega-stack dev` on a fresh host. Confirm initialization jobs and service health.
- Follow [Factory deployment](https://github.com/calvinvette/omega-factory/blob/d1b52fe2b6a6c4e40ba64b641b848feb853c6831/docs/DEPLOYMENT.md). Keep `BIND_HOST=127.0.0.1`, select the same `PUBLIC_HOST` and configure HTTPS URLs. On a fresh installation run `make -C omega-factory dev` with the Factory prerequisites installed. Factory owns its PostgreSQL, MLflow, CI credentials and repositories. Never point it at Stack data. Native tool accounts remain separate from the Factory Access portal.

## Install client credentials and open the routes

The following connects the development clients after both private installations are healthy. Select the actual Stack connection and web container name. Run the connection commands as the deployment operator so secrets travel directly to the intended private state.

```sh
make -C omega-identity reconcile
(cd omega-identity && python3 -B -m deploy.connect stack)
podman restart omega-stack-web-1
(cd omega-identity && python3 -B -m deploy.connect factory)
make -C omega-factory access-up
python3 -B deploy/tls/manage.py preview --host "$TLS_HOST"
python3 -B deploy/tls/manage.py up --host "$TLS_HOST"
python3 -B deploy/tls/manage.py verify --host "$TLS_HOST"
```

For native Stack add `--native-stack` to TLS routing commands. Add `--bind` for each selected IPv4 address on publication and verification to narrow the default interface set. Identity has a separate HTTPS edge. `deploy.connect stack` stores private settings on the web state volume. `deploy.connect factory` writes `~/.config/omega-factory/identity.json`. Factory Access receives runtime credentials through a Podman secret. Only browser-safe configuration is exposed. Do not remove OIDC settings to troubleshoot a failed login.

Follow [account setup](operations/platform.md#create-one-identity-and-grant-access) with synthetic users and minimum roles. Check the issuer, sign in at port 3000, then open Factory Access on 8445 in the same browser. Run `make -C omega-factory verify` and the [connected tests](TESTING_PLAN.md#connected-installation) before admitting users. Limit native endpoints to trusted networks even with TLS.

## Optional LLM Router

The development image works without model access. The router runs independently of Stack and Factory. Follow the [private policy and local setup](https://github.com/calvinvette/omega-llm-router/blob/7158efc8c5b7225ba84fcf2237d8ca8f81dc6a40/docs/QUICKSTART-DEVELOPER.md) and [router deployment guide](https://github.com/calvinvette/omega-llm-router/blob/7158efc8c5b7225ba84fcf2237d8ca8f81dc6a40/docs/DEPLOYMENT.md) on the intended gateway host. Its own HTTPS listener defaults to loopback port 8446. Use an externally managed full chain and matching key for a reachable interface. Recreate the gateway when its certificate files rotate. Keep raw model listeners private.

For interactive users, select and back up the intended realm and follow the [Identity client setup](https://github.com/calvinvette/omega-identity/blob/f9eb9ef89796502aafa7cf0c4d264a52ba6121ae/docs/DEPLOYMENT.md#optional-model-access). The opt-in reconciliation provisions the public device client and private introspection credential. Verify the UUID before granting `llm-local`. Cloud models additionally require an explicit gateway policy and their own `llm-cloud` grant. Preserve the router's SQLite state across replacements. Verify a real completion and an unauthorized request after deployment. Use the [developer login steps](../DEVELOPER_QUICKSTART.md#connect-an-approved-model) from a separate client.

## Optional HostUI preview

The web gateway already serves the registered app. For frontend development, build the Platform TLS image as above and run the following. Use the same interface restrictions on the preview edge as on the other edges.

```sh
python3 -B omega-hostui/deploy/dev.py build
python3 -B omega-hostui/deploy/dev.py up --host "$TLS_HOST"
python3 -B deploy/tls/manage.py up --project hostui --host "$TLS_HOST"
python3 -B deploy/tls/manage.py verify --project hostui --host "$TLS_HOST"
```

The preview uses read-only source mounts and HTTPS on port 5184. It has no registered production callback. Stop its relay with `python3 -B deploy/tls/manage.py stop --project hostui` and its backend with `python3 -B omega-hostui/deploy/dev.py stop`.

## Restart or recover

Follow the [restart checklist](operations/platform.md#renew-certificates-and-restart-safely). Stop inbound traffic, finish writes, preserve storage, then stop applications before their issuer. On restart bring up Identity, private services and client integrations before opening application listeners. For existing images use the component startup instructions. Reuse the original project names and configurations. Check volume inventories, roles, receipts and application readiness.

For rollback, follow [release recovery](../releases/README.md#recovery-and-later-releases). Keep a previous valid certificate pair and matching images available. Restore database snapshots with compatible application versions when necessary. Recheck trust, session revocation, role isolation and the package approval before re-enabling access.
