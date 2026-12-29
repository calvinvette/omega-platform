# Operating the integrated Omega development environment

Use the eight revisions pinned in the [development release](../../releases/README.md). For a new installation follow [deployment](../DEPLOYMENT.md) first. The connected deployment uses Keycloak. The isolated registration trial runs with disposable tokens. Supply private configuration and certificates on the host.

## Which service should I open?

Use the fully qualified name on the installation's certificate in place of `omega.example.org`. Open the same name on the LAN and VPN so that redirects, certificate checks and the OpenID issuer agree.

| Task | Development URL | Access |
| --- | --- | --- |
| Review the registered pipeline, saved views and inbox | `https://omega.example.org:3000/` | Sign in with Omega in HostUI |
| Manage a profile, authenticator or linked accounts | `https://omega.example.org:8443/realms/omega/account/` | Keycloak account console |
| Review CI evidence or request verification | `https://omega.example.org:8445/` | Sign in with Omega in Factory Access |
| Work on the HostUI frontend | `https://omega.example.org:5184/` | Optional containerized Vite preview on a trusted development network |

The Identity edge also serves port 8444. It redirects to the configured Stack TLS port or proxies to the private Stack gateway on installations without a separate Stack edge. Use the registered HostUI origin for login. The standalone preview has no production sign-in callback.

## Optional developer model access

The [gateway](../DEPLOYMENT.md#optional-llm-router) is a separate service. Its own TLS listener uses port 8446 by default and is excluded from the standard Stack and Factory relay lifecycle. Keep its policy, external certificate paths, private credentials and persistent SQLite state with the deployment owner. Recreate it after certificate rotation. Grant `llm-local` to verified UUIDs only after approval. `llm-cloud` permits enabled cloud routes and requires separate approval. Neither role follows from a Stack or Factory operator grant. Revoke outstanding service keys independently when withdrawing access.

## Create one identity and grant access

1. Register with an email address or choose a provider. The development installation uses three isolated test providers and a local mailbox. Use synthetic identities. Production requires real Google, GitHub and LinkedIn applications, authenticated SMTP and a separate deployment.
2. Verify the email address, enroll a time-based code with Google Authenticator or a compatible app and finish the prompts. An operator can read development mail through the authenticated mailbox on `127.0.0.1:8025` on the server. Keep the mailbox and Keycloak administration on loopback.
3. Open **Account security → Linked accounts** while signed in and authenticate to each additional provider. A matching email alone cannot merge accounts. All linked sign-ins keep the same issuer and UUID. The [Identity specification](../specs/omega-identity.md) defines this ownership boundary.
4. Sign out of Omega and sign back in with each linked provider separately. At the Omega **One-time code** prompt, the primary email identifies the shared account. Use its Omega authenticator code, even if the provider has already requested its own second factor.
5. Have an operator confirm the same UUID after each login and grant the minimum project roles. Sign in again after a role change. A new account starts without project access.

| Realm role | Authorized work |
| --- | --- |
| `stack-viewer` | View permitted Stack information without running the pipeline |
| `stack-operator` | Use the registered Stack solution, including **Check pipeline** |
| `factory-viewer` | Read the six checks for the Factory demonstration project |
| `factory-operator` | Read checks and request a verification build for the current trusted revision |

Run role administration from `omega-identity` on the deployment host. Select the intended private settings file first. For a production installation following the [runbook](https://github.com/calvinvette/omega-identity/blob/015e2565d3f7587fa5ed2103904cb4d9813b5661/docs/INSTALLATION.md), use `export OMEGA_IDENTITY_CONFIG="$HOME/.config/omega-identity-production/settings.json"` in a dedicated shell. Confirm the mode, host and project before making changes. Keep the output of `make users` private.

```sh
make users
read -r -p 'Verified primary Omega UUID? ' USER_ID
python3 -B -m deploy.accounts show "${USER_ID:?A verified UUID is required}"
```

Review the linked providers and existing grants. The following examples grant viewer access to both applications and then revoke the Factory viewer grant. Run only the intended action.

```sh
python3 -B -m deploy.accounts grant "$USER_ID" stack-viewer factory-viewer
python3 -B -m deploy.accounts revoke "$USER_ID" factory-viewer
```

HostUI and Factory use separate browser clients, authorization codes with PKCE and separate API audiences. Both servers check the active session and permissions. A Factory verification can start the designated Jenkins job. It cannot deploy with Argo CD, merge a change or grant native administrator access. GitLab, Jenkins, Nexus, Argo CD, Plane and MLflow retain their own maintenance accounts. Treat direct tool URLs as maintenance endpoints. Limit access to operators and monitor the read-only accounts used to collect evidence. Guest visibility on the Plane demo project applies to every guest added to that project.

## Keep analysis and development separate

Stack owns the analysis data plane. Factory owns the development toolchain. Each runs its own MLflow 3.19.0 and PostgreSQL storage. Use the tracking URI, database, artifacts and agent memory for the correct environment. Never silently switch Factory clients to Stack if a service is down. Identity has a third, dedicated database. Back up each database and its corresponding persistent volumes as a set.

Factory connects a GitLab revision to a Jenkins verification job. Review the build and evidence in Nexus, the Plane work item, the MLflow run and the Argo CD application state. Deployment remains a separate operator decision. Keep production inputs and credentials out of the demonstration project.

## External TLS and internal connectivity

The Linux Podman deployment publishes TLS on the intended host addresses. Internal clients continue to use private service DNS and compatible protocols. Bind the host-side plaintext backends to loopback. Restrict the network with firewall or VPN policy before publishing ports. Encryption alone grants no project role and some native development services rely on network isolation.

| Published service | Example ports | Verified client transport |
| --- | --- | --- |
| HostUI, Identity, Factory Access and optional preview | 3000, 8443–8445, 5184 | HTTPS and secure WebSockets where needed |
| GitLab, Jenkins, Nexus, Argo CD, Plane, Factory MLflow | 8929, 8180, 8181, 8182, 8183, 15000 | HTTPS |
| Stack MLflow, Neo4j Browser, lakeFS, pipeline | 5000, 7474, 8000, 8001 | HTTPS |
| Spark master and worker, Delta Sharing, Airflow, Unity Catalog, OpenSharing | 8081, 8082, 8085, 8088, 8089, 8090 | HTTPS |
| Object API and console | 9000, 9001 | HTTPS, including signed file URLs |
| PostgreSQL | 5432 | `sslmode=verify-full` and the correct CA roots |
| Redis | 6379 | `rediss://` with certificate checks |
| Kafka client listeners | 9092, 19092 | `security.protocol=SSL` with hostname verification and matching advertised names |
| Neo4j Bolt | 7687 | `bolt+s://` |
| Spark Connect | 15002 | TLS with HTTP/2 and a verifying gRPC client |

Use the deployed port mapping when it differs from this example. Do not expose unclassified ports. Keep Kubernetes Services private by default. If publishing through a cluster gateway, mount the matching `kubernetes.io/tls` Secret read-only and test each protocol with its real client. An HTTP ingress alone cannot negotiate every data protocol in this table.

## Renew certificates and restart safely

Set `TLS_HOST` to the public DNS name. The default certificate chain and key are `/etc/ssl/certs/<fqdn>.crt` and `/etc/ssl/certs/<fqdn>.key`. Set `TLS_CERT_FILE` and `TLS_KEY_FILE` for alternate absolute paths. Keep each host's key on that host, readable by the service operator only or a restricted group. Mount only the required files read-only. Keep keys outside repositories and build contexts.

For an existing installation, first validate the replacement pair on the host. A renewal that replaces files atomically requires new file mounts. From the parent root, with the original interface selection and engines, run the following commands.

```sh
export TLS_HOST=omega.example.org
python3 -B deploy/tls/manage.py preview --host "$TLS_HOST"
make -C omega-identity tls-reload
python3 -B deploy/tls/manage.py reload --host "$TLS_HOST"
python3 -B deploy/tls/manage.py verify --host "$TLS_HOST"
```

Pass `--native-stack` to the TLS helper when Stack runs in native Linux Podman. Without it, Stack uses the configured Podman connection and the TLS containers, Factory and Identity run in native rootless Podman. Use repeatable `--bind` arguments to select specific external IPv4 interfaces. By default the helper selects every active global-scope IPv4 address. Identity has a separate HTTPS edge. Check the issuer discovery document and both application origins after renewing it.

For a planned full restart, finish active builds, take backups, record image IDs, engine connections, volumes and enabled projects, then stop public gateways, the preview and the applications. Stop Identity after its clients. Use project-scoped stops that preserve volumes. Verify listeners have closed on each engine. Start Identity, Stack and Factory, restore the optional preview and then start the TLS gateways against healthy loopback backends. Keep the last working images, configuration and valid certificate pair available for rollback.

Before reopening access, verify the following on each intended network.

- Check the served leaf against the installed certificate, the trust chain, DNS name and expiry. Reject plaintext. Exercise a real operation over each data protocol and confirm internal health.
- Sign in to HostUI, run **Check pipeline**, open a saved view and verify an inbox receipt. Repeat through a linked provider. Confirm a second user cannot read the first user's state.
- Open Factory Access in the same browser and inspect all six checks. Verify viewer restrictions, cross-application token rejection and session revocation. Only trigger a verification build when a new CI run is intended.
- Compare volumes and active container names with the pre-restart inventory. Investigate missing storage before initializing or migrating anything.

See the [TLS relay runbook](../../deploy/tls/README.md) for certificate preflight and Kubernetes routes. Follow the [container contribution rules](../../AGENTS.md) when adding services or ports.
