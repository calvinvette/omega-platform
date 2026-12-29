# Developer quickstart

Start with a clean recursive checkout. You can verify the package, build HostUI and exercise the solution without a production account, a live Factory or access to private certificates.

## Use the shared DevContainer

Follow the [DevContainer quickstart](../DEVELOPER_QUICKSTART.md) for VS Code or terminal setup with Podman or Docker. Open the Platform root to work on all ten repositories together. Each independent clone has a `.devcontainer` definition. Node 26 via nvm, Python 3.13 and uv, build tools, tmux, Vim, Neovim and language servers are included. Docker and Podman operations in this guide run on the host.

Use `omega-ai login` or an operator-issued key through `omega-ai setup`, then `omega-ai models` to check permissions. The terminal launchers for Copilot, Codex, Claude Code, OpenCode and Pi use the selected router alias. Use [Gortex and Hindsight Local Memory](../DEVELOPER_QUICKSTART.md#use-gortex-and-hindsight-local-memory) locally or enable both tools for a session with `OMEGA_MCP=1`. Private skills are optional through `omega-skills`. See the [image guide](https://github.com/calvinvette/omega-devcontainer/blob/e955738ce2f5fa21df2b38bc9f498fbb68c29e6e/docs/QUICKSTART-DEVELOPER.md) and [gateway guide](https://github.com/calvinvette/omega-llm-router/blob/160ccb375dfd42f7eaf65f7930e5a4aceb986d3b/docs/QUICKSTART-DEVELOPER.md) for configuration and troubleshooting.

## Check the pins

Use Git with full parent history, Python 3.12 or newer, Node 26.15.1 with npm, Make, OpenSSL and Go 1.24 or newer with a C compiler. The integration test also needs Podman or Docker and enough storage to build the Stack images.

```sh
git clone --recurse-submodules --branch feat/platform-identity https://github.com/calvinvette/omega-platform.git
cd omega-platform
git submodule status --recursive
python3 -B releases/verify.py
python3 -B -m unittest discover -s tests/acceptance -v
make -C omega-identity test
(cd deploy/tls && python3 -B -m unittest && go test -race ./... && go vet ./...)
```

Expect eight revisions and the approved `omega-stack` digest. A leading `-` in submodule status indicates missing content. A `+` means a different commit is checked out. Preserve any local work before updating a submodule. Use a separate clean clone for a release audit. A shallow parent may lack the rollback commit.

## Work on the browser

```sh
cd omega-hostui
node --version
npm ci
npm run typecheck --workspace @omega/hostui-components
npm test
npm run build
npm exec -- vite --host 127.0.0.1 --port 15184 --strictPort
```

Check the Node version before installing dependencies. Open `http://127.0.0.1:15184/` for a local development session with synthetic examples. This leaves port 5184 available for the container. Stop the local process with Ctrl+C. For testing against a synthetic Stack the Playwright suite starts its own handlers. Follow the [test plan](TESTING_PLAN.md) and run browser suites sequentially if sharing one checkout. The [containerized preview](DEPLOYMENT.md#optional-hostui-preview) uses a trusted HTTPS hostname.

## Exercise registration without a permanent installation

From the Platform root, run the following with a working container engine.

```sh
python3 -B tests/acceptance/containers.py --engine podman
```

Use `--engine docker` for Docker with BuildKit. The test generates private credentials, starts an isolated network, publishes a random loopback port, checks the registered action and Kafka inbox, replaces the gateway and removes the test resources. It does not change the credentials of an existing installation.

## Choose a change

- For a component change, create a branch inside that repository from the pinned commit. The [code atlas](CODE_ATLAS.md) maps owners and cross-project flows. Each submodule has its own developer guide in `docs/QUICKSTART-DEVELOPER.md`.
- Use [development deployment](DEPLOYMENT.md) for synthetic users and local mail. For real accounts, follow the [Identity installation runbook](https://github.com/calvinvette/omega-identity/blob/015e2565d3f7587fa5ed2103904cb4d9813b5661/docs/INSTALLATION.md) and [role guide](operations/platform.md#create-one-identity-and-grant-access). Keep credentials outside the checkout.
- Before publication, run the relevant component checks. Update the component atlas, release pins and rollback evidence. Review the [checkpoint rules](../AGENTS.md).

If a build cannot find the web sources, check that `omega-hostui` and `omega-stack` are siblings at the recorded revisions. If the gateway reports no actions, inspect the role, lease, generation and package digest. If TLS verification fails, check the certificate name, system trust, DNS and the selected host address. Avoid bypassing certificate checks.
