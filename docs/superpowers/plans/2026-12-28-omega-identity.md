# Omega Identity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal** — Provide local and federated sign-in, second factors, profile linking and UUID-based permissions across HostUI, Stack and Factory.

**Architecture** — Keycloak owns accounts, authenticators, external links and roles. TLS protects the issuer and browser clients. Each application validates tokens for its own audience and maps the UUID to its own data and allowed operations. An independent development deployment captures verification mail and runs three isolated OpenID Connect brokers.

**Tech stack** — Podman, PostgreSQL, Keycloak, Caddy, Mailpit, Python, React, Node 26 and Playwright.

**Spec** — [Omega Identity](../../specs/omega-identity.md)

## Global constraints

Keep the submodule, branches, credentials and deployment local. Run on the existing native Linux Podman engine alongside Factory. Keep Stack in its existing VM. Preserve independent data stores, existing service credentials and persistent volumes. Use exact browser origins and callbacks, authorization code with PKCE and default-deny role mappings. Store credentials outside Git. Use only test providers and mail here.

## Review focus

Check that email collisions cannot silently link users, every fresh login requires OTP, a token for another client cannot grant access, two users with one role own separate data, and legacy machine credentials cannot be acquired from a browser. Review restart safety and whether every advertised operation has a live test.

### Task 1: Deploy the issuer

- [ ] In `omega-identity/tests/test_config.py` specify the private configuration, TLS and port rules. Run `python3 -m unittest discover -s tests` and confirm missing configuration fails.
- [ ] Add `deploy/config.py`, `deploy/local.py`, `compose.yml`, `deploy/native.conf`, `deploy/Caddyfile` and `Makefile`. `make up` must start PostgreSQL, Keycloak, the HTTPS edge and development-only mail. `make stop` preserves volumes.
- [ ] Check the tests, container health and HTTPS discovery. Commit the local deployment and operator notes.

### Task 2: Provision accounts and roles

- [ ] Specify client isolation, broker settings, OTP and test versus production separation in `tests/test_realm.py`. Verify a failing test.
- [ ] Add `deploy/realm.py` and `deploy/admin.py` for repeatable configuration, provider setup and UUID grants. Document live credentials and redirects in `omega-identity/README.md`.
- [ ] Run `make test`, `make up` twice and check user, client and role persistence. Commit the realm configuration.

### Task 3: Enforce Stack permissions

- [ ] Reproduce denial and ownership cases with `omega-stack/tests/test_identity.py`. Include forged, expired, cross-client and unassigned tokens.
- [ ] Implement the validator in `omega-stack/deploy/tools/identity.py`. Integrate `status.py`, `workspace.py` and related persistence code. Separate ownership from permission lookup. Expose only public client settings.
- [ ] Test the legacy and OIDC paths. Rebuild and replace only the necessary services. Verify health, registration and role-specific responses. Commit Stack changes.

### Task 4: Expose sign-in in HostUI

- [ ] Test discovery, cancellation, permissions, logout and token lifetime under `omega-hostui/src/registry`. Verify the failing tests with Node 26.
- [ ] Add the OIDC client and profile controls to `Session.tsx`, `StackSolution.tsx` and `client.ts`, using the trusted server configuration. Keep credentials out of durable browser storage.
- [ ] Run HostUI checks and build the integrated Stack web bundle. Test local login, email, OTP, linking, two distinct subjects and logout with Playwright. Commit HostUI changes.

### Task 5: Authorize Factory tools

- [ ] Write `omega-factory/tests/test_identity.py` for role checks and constrained tool access. Confirm failure before adding the adapter.
- [ ] Add `omega-factory/deploy/identity/` and operator configuration for a separate OIDC client, server-side authorization, real GitLab, Jenkins, Argo CD, Nexus, Plane and MLflow operations, profile access and sign-out. Keep internal service access independent.
- [ ] Run Factory quality checks and `make verify`. Confirm single sign-on from HostUI and cross-role denial in a browser. Commit Factory integration and operator documentation.

### Task 6: Verify and pin the local environment

- [ ] Add reproducible live acceptance in `omega-identity/tests/` for mail, collision, linking, UUID, repeated login, role removal, sign-out and persistence. Confirm failures against deliberately missing grants and incomplete configuration.
- [ ] Run the acceptance suite, restart Identity, verify the original data and recheck both existing stacks. Resolve regressions, review credential handling and document each endpoint and recovery path.
- [ ] Register `omega-identity` in `.gitmodules`, update `README.md` and validate local submodule checkout and platform acceptance. Review the combined changes. Commit only intended local pins. Leave all remotes unchanged.
