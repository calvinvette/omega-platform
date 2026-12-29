# Working on Omega Platform

## Checkpoint a recursive workspace

- Preserve unrelated files and private deployment state. Give detached submodule work a branch before publishing. Publish each component first, check its remote revision, then stage the parent gitlinks and `releases/compatibility.json` together. Record prior approvals and any submodules absent from the rollback target.
- Verify a fresh full-history recursive clone with `python3 -B releases/verify.py` and the [test plan](docs/TESTING_PLAN.md). Check the staged documentation links, Mermaid sources and matching PNGs. Exercise images from a restrictive checkout so non-root containers can read the packaged code without loosening permissions on secrets.

## Shared development environment

- Change the toolchain, editor setup and agent launchers in `omega-devcontainer`. Publish that reviewed revision first, then use `scripts/render.py` from that project to regenerate the managed pair for each consumer. Review drift before `--replace` and run `python3 -B tests/acceptance/test_devcontainer.py -v` at the Platform root.
- Keep Node 26 aligned with the release manifest. Use a separate volume per workspace. Keep private skills, provider keys and user profiles out of the image, source tree and CI. Use only synthetic prompts and disposable accounts in automated checks.
- Route the bundled terminal clients through `omega-llm-router`. Cloud access requires explicit enablement and a separate grant. A local failure must never silently send prompts to a cloud service. Verify the actual response stream in addition to model discovery.

## Working on Omega Platform containers

- Run platform services in containers. Preserve each project's engine, data volumes and private service network. Stack can use a Podman machine while Factory and Identity use native rootless Podman. Check the selected engine before changing a running installation.
- Require TLS for every externally published protocol. Keep plaintext listeners on loopback or the private service network. Preserve service DNS, existing credentials and internal clients. Never expose a second plaintext port as a workaround.
- Use the installation's `TLS_HOST` and its externally managed full chain and key. Defaults are `/etc/ssl/certs/<fqdn>.crt` and `/etc/ssl/certs/<fqdn>.key`. Support `TLS_CERT_FILE` and `TLS_KEY_FILE`. Each host uses its own certificate name and private key. Never copy a key between hosts, into a build context or image, into Git, or into logs. Mount just the two files read-only in the terminating container. Use a mounted `kubernetes.io/tls` Secret on Kubernetes.
- For a new port, update `deploy/tls/manage.py`, its tests, the cluster service mapping, application public URLs and the deployment guide together. Use the protocol's TLS negotiation, including ALPN for gRPC and SSLRequest for PostgreSQL. Set advertised broker addresses to the certificate name. Check reverse-proxy forwarding, redirects, cookie scope, origin checks and WebSockets.
- Validate the chain, hostname, expiration and matching key before cutover. After renewal recreate file-bound TLS containers to pick up atomic file replacements. Test with a verifying client from each intended network, reject plaintext, exercise an authenticated application operation and recheck internal health. Never bypass verification to make a test pass.
- Keep identity and permissions separate from transport. Validate the issuer, client, audience, active session and grants on the server. Use the issuer and UUID for ownership. Keep secrets out of browser state, fixtures and diagnostics.
