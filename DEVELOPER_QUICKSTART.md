# Start developing on Omega Platform

Open the Platform root in the [shared DevContainer](https://github.com/calvinvette/omega-devcontainer/blob/e955738ce2f5fa21df2b38bc9f498fbb68c29e6e/docs/QUICKSTART-DEVELOPER.md) to work across repositories. Each project also supports a standalone clone. The [Platform development guide](docs/QUICKSTART-DEVELOPER.md) covers native builds, HostUI and the registered Stack solution.

## Get the pinned workspace

Install Git and Docker or rootless Podman on the host. Use a full-history clone so the release audit can check the rollback commit. For an integration review, select the PR branch before initializing submodules. After merge, use the default branch.

```sh
git clone https://github.com/calvinvette/omega-platform.git
cd omega-platform
# For a PR review, switch to the review branch here before updating submodules.
git submodule update --init --recursive
```

In VS Code, install Dev Containers on the host and choose **Dev Containers: Reopen in Container**. For Podman set the extension's Docker path to `podman` and launch VS Code with `PODMAN_USERNS=keep-id`. The terminal alternative uses host Node 26 and the Dev Container CLI.

```sh
npm install --global @devcontainers/cli@0.93.0
export PODMAN_USERNS=keep-id
devcontainer up --docker-path podman --workspace-folder .
devcontainer exec --docker-path podman --workspace-folder . bash
```

For Docker, omit `--docker-path podman` and `PODMAN_USERNS`. The first build downloads the pinned source and toolchain. No private repository or model service is required to start editing.

## Check the environment

Run inside the workspace. Node 26 is managed by nvm. Python 3.13, uv, compilers, Make, Git, tar, tmux, Vim, Neovim and language servers are included.

```sh
node --version
uv venv --python /usr/bin/python3 /tmp/omega-sandbox
python3 -B releases/verify.py
python3 -B tests/acceptance/test_devcontainer.py -v
tmux new -s omega
```

Use `nvim` or `vim`. Try `gd` for a definition, `:checkhealth vim.lsp` in Neovim or `:LspStatus` in Vim. Preferences, editor data, the optional skills checkout and the router profile persist in a per-workspace volume under `~/.omega`. Run `omega-skills` only after configuring authorized Git access to the private skills repository. It preserves an existing `~/.agents`.

Run container builds and deployment checks on the host. The development definition does not mount an engine socket. Avoid reusing a host virtual environment inside a container with a different interpreter path.

## Use Gortex and Hindsight Local Memory

Rebuild an existing DevContainer to install the local tools. The Platform workspace shares one private volume across its submodules. Opening a separate standalone checkout creates a separate workspace. The host's Gortex daemon and memory files stay on the host.

```sh
gortex version
agent-mem init
agent-mem ingest --text 'Run the release audit from the Platform root.'
agent-mem search --query 'release'
```

Review repository tracking before adding a new Gortex root. In VS Code use **MCP: List Servers** to review `gortex` and `hindsight`. After setting up the router, run `OMEGA_MCP=1 codex` inside the container to enable both for one terminal session. Substitute `copilot`, `claude`, `opencode` or `pi` as needed. Keep secrets out of notes. Tools run locally, but their results can become part of the prompt sent to your selected model. See [indexing, storage and client setup](https://github.com/calvinvette/omega-devcontainer/blob/e955738ce2f5fa21df2b38bc9f498fbb68c29e6e/docs/QUICKSTART-DEVELOPER.md#local-code-search-and-memory).

## Connect an approved model

Ask the operator for the reachable HTTPS router address, Identity issuer and permitted alias. For a new installation, follow [router deployment](docs/DEPLOYMENT.md#optional-llm-router) first. The example uses a local route that supports all five CLIs. The values can be exported on the host before opening the workspace or in the container before login.

```sh
export OMEGA_LLM_URL=https://router.example.test:8446
export OMEGA_LLM_ISSUER=https://identity.example.test:8443/realms/omega
export OMEGA_LLM_MODEL=qwen3.6-35b-a3b
export OMEGA_LLM_CONTEXT=32768
omega-ai login
omega-ai models
printf 'Reply with READY\n' | omega-ai ask
```

Use your own browser to approve the device code. For a scoped service key use `omega-ai setup` and its hidden prompt. Keep provider credentials on the gateway. Container loopback refers to the container itself, so use a trusted DNS name reachable from the container.

Run `copilot`, `codex`, `claude`, `opencode` or `pi` in the shell. In either editor use `:Omega codex` or substitute another CLI. Use `omega-ai select` with a compatible alias and `omega-ai logout` to end local access. Vendor editor extensions have their own authentication and network paths. The bundled terminal launchers are the routed clients.

Cloud routing stays off unless an operator explicitly enables it and grants `llm-cloud`. Local inference needs `llm-local`. Stack and Factory operator roles give no model access. See [protocol compatibility](https://github.com/calvinvette/omega-devcontainer/blob/e955738ce2f5fa21df2b38bc9f498fbb68c29e6e/docs/QUICKSTART-DEVELOPER.md#authorize-terminal-agents) and the [verification plan](docs/TESTING_PLAN.md).
