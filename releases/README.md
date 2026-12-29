# Platform development release 2026.12-dev.4

The [compatibility manifest](compatibility.json) records the ten submodule commits for this parent, the Node version used for checks, the supported protocol major and the only approved solution package. The package digest covers the canonical UTF-8 JSON descriptor returned by the pipeline. Git revisions identify the implementation and web code. Container tags alone do not identify a release. State level 1 is the initial gateway SQLite schema. PostgreSQL level 0 means this release adds no schema migration to the existing Stack database.

## Review and integration order

1. Merge the shared DevContainer first. Its pinned source is an input to the other development builds.
2. Review Identity's optional device and introspection clients, followed by the LLM Router. The gateway can also use independently issued service keys.
3. The CLI, Core, Court Research, Factory, HostUI, Message Analysis and Stack changes can merge in parallel once the shared build is available.
4. Merge the Platform last, after checking all ten pins, the [development environment](../DEVELOPER_QUICKSTART.md) and the [integrated tests](../docs/TESTING_PLAN.md). Preserve the reviewed commits with merge commits. The rollback audit requires the previous Platform release in the branch history. If a component commit is rewritten, regenerate any affected consumer definitions and refresh the parent pins, documentation and release audit before merging.

The model gateway is an optional, separately managed deployment. The existing Stack approval is unchanged. These source changes do not activate Identity clients, grant access, install secrets or opt into cloud routing.

## Reproduce the checks

Use a full-history recursive clone, Python 3.12, Node 26.15.1 and a container engine. Start at the parent root. Keep the component checkouts at the published pins. The audit checks the committed manifest and pins, the Git index, the checked-out revisions, local component changes, the prior parent and explicit approval. Use a clean recursive clone for release images so ignored local files cannot affect the build.

```sh
python3 -B releases/verify.py
make -C omega-identity test
python3 -B -m unittest discover -s tests/acceptance -v
python3 -B tests/acceptance/containers.py --engine podman
```

For Docker with BuildKit use `--engine docker`. The container test builds the PostgreSQL, pipeline and web images and runs them alongside Kafka on a unique network. It generates test credentials, publishes only the web service on a random loopback port and removes its own resources. It exercises digest rejection, role boundaries, PostGIS, lease registration, execution, Kafka delivery, duplicate replay, view persistence across gateway replacement and link revocation. It never reads the development `.env`.

```sh
cd omega-hostui
npm ci
npm run typecheck --workspace @omega/hostui-components
npm test
npm exec -- playwright install --with-deps chromium webkit
STACK_INTEROP=1 npm run test:e2e -- --browser=chromium --workers=2
STACK_INTEROP=1 npm run test:e2e -- --browser=webkit --workers=2
```

The browser tests start both Stack handlers with synthetic peers and a deterministic readiness probe. GitHub Actions runs the browser and container checks separately after the release audit. Each component also runs its own build on pull requests. No hosted workflow has deployment credentials or a merge step.

## Activate an existing development Stack

These commands cover package approval for a standalone Stack. For Keycloak, HTTPS, Factory and the optional preview, use the [connected deployment guide](../docs/DEPLOYMENT.md) and follow the [test plan](../docs/TESTING_PLAN.md). Keep the existing OIDC settings throughout an upgrade.

Back up the private `omega-stack/.env`, record the running web and pipeline image IDs and retain local rollback tags before rebuilding. The existing PostgreSQL and Kafka services must be healthy. For a new installation initialize the Stack according to its [instructions](../omega-stack/README.md) first. Review the exact digest and the [Stack operating notes](../omega-stack/deploy/HOSTUI.md) before approving it. Run from the parent root with the same engine and Compose project as the existing installation.

```sh
python3 -B -m releases.configure --approve sha256:88399e34e4c249997887d8e2af0509c36a90ff19162c7ae88b409ec73c34b747
cd omega-stack
./scripts/config-manager status
podman compose config --quiet
HOSTUI_SOURCE="$PWD/../omega-hostui" make docker-build SERVICES="web pipeline" CONTAINER_ENGINE=podman
podman compose run --rm --no-deps kafka-init
podman compose up -d --no-build --no-deps --force-recreate pipeline web
```

Provisioning creates missing credentials in the owner-only `.env` and keeps existing values. An incompatible approval or reused credential stops setup. Use a private editor to open the file. Keep `HOSTUI_RUNTIME_TOKEN` confined to the two services. Only the standalone trial accepts `HOSTUI_STACK_TOKEN` for the operator or `HOSTUI_VIEWER_TOKEN` for read-only access. With OIDC configured, sign in at the registered HTTPS origin. Shared user tokens are disabled even if the identity configuration is invalid. Use loopback, a secure tunnel or trusted TLS for authenticated access. Keep credentials out of URLs, issue reports, build logs and browser storage.

For a standalone trial on the default loopback port, open `http://127.0.0.1:3000/` and choose **Solutions**. Connect as the operator, wait for discovery and select **Check pipeline**. Expect **Pipeline ready**. In **Pipeline monitor** opt into alerts and replay the fictional R1 alert twice. Expect one received item. An earlier receipt survives opt-out, so a repeat replay verifies deduplication only. Use the disposable test for fresh delivery evidence. Save a view, restart only `web`, reconnect and verify the view and inbox. The viewer must have no pipeline action or error details. The standalone Vite preview on port 5184 is independent of this installation.

## Recovery and later releases

The rollback block points to parent `a0810e1` (2026.12-dev.3). A separate recursive checkout of `rollback.platform` restores the previous eight component pins and the same Stack package approval. `removeGitlinks` lists `omega-devcontainer` and `omega-llm-router`, which are absent from that checkout. Run the release audit there before switching any service. Preserve local workspace volumes and private settings independently.

A Git rollback leaves Keycloak users, provider settings and grants in the database. Take a [verified backup](https://github.com/calvinvette/omega-identity/blob/f9eb9ef89796502aafa7cf0c4d264a52ba6121ae/docs/BACKUP-RESTORE.md) before changing the realm. The previous reconciler does not manage the new model clients. If the gateway was activated, stop it before rolling back, review grants and active sessions, disable the two model clients when decommissioning and revoke outstanding service keys separately. Preserve the gateway policy and consistent quota database. Verify sign-in and role isolation after recovery.

Before changing code or state, preserve the `hostui-state` volume and a consistent SQLite backup. For a standalone two-service rollback, restore the saved private configuration and the two retained image tags, then recreate only `pipeline` and `web` with `--no-deps --no-build`. Verify the previous readiness response. For a connected rollback also restore the matching client configuration, gateway routes and certificates. Recheck grants, sign-in and UUID ownership before reopening access. Keep existing Kafka topics and data volumes. Roll back schema changes separately after reviewing their compatibility.

For a subsequent activation, including a return to a prior registered package, use a higher `HOSTUI_GENERATION`. Review new package bytes and credentials independently. Publish component commits, update the pins and manifest together, and require review and the paired checks before a human authorizes merge. This baseline covers development with fictional data. Real provider and SMTP setup is a separate [Identity installation](https://github.com/calvinvette/omega-identity/blob/f9eb9ef89796502aafa7cf0c4d264a52ba6121ae/docs/INSTALLATION.md). Multi-workspace policy, production notification channels and native store releases remain separate work.
