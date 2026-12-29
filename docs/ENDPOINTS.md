# Platform endpoint directory

Use the certificate DNS name for every public connection. The parent [TLS relay](../deploy/tls/README.md) handles transport. Applications own request validation, sessions and authorization. The [port table](operations/platform.md#external-tls-and-internal-connectivity) includes non-HTTP protocols. The [role matrix](operations/platform.md#create-one-identity-and-grant-access) distinguishes project permissions.

## Identity and profile

The Identity Caddy edge routes HTTPS on port 8443 to Keycloak. Use the issuer `https://<fqdn>:8443/realms/omega`. Browser clients use the advertised endpoints with their registered redirects and PKCE. The issuer and subject identify the account. See [Identity endpoints](https://github.com/calvinvette/omega-identity/blob/f9eb9ef89796502aafa7cf0c4d264a52ba6121ae/docs/ENDPOINTS.md).

| Request | Access and result |
| --- | --- |
| `GET /realms/omega/.well-known/openid-configuration` | Public JSON metadata. Verify the returned issuer matches the configured origin. |
| `GET /realms/omega/account/` | Sign in to view the profile and configure authenticators. |
| `GET /realms/omega/account/account-security/linked-accounts` | Sign in and authenticate with the selected provider to add a link. A matching email is insufficient. |

On a connected installation port 8444 redirects to the registered Stack origin. Port 8445 serves Factory Access. Administration and development mail stay on loopback. Keep test provider accounts and privileged operations out of public clients.

## Optional model gateway

The [router API](https://github.com/calvinvette/omega-llm-router/blob/7158efc8c5b7225ba84fcf2237d8ca8f81dc6a40/docs/ENDPOINTS.md) handles its own HTTPS on the operator's selected address, normally port 8446. Only the health probe is public. Send an approved access token or service key. Inference requires an authorized alias and a compatible API. A missing credential returns 401, an unavailable alias returns 403 and quota denial returns 429.

| Request | Purpose |
| --- | --- |
| `GET /healthz` | Check the process without contacting a provider |
| `GET /v1/models` | List authorized model aliases, APIs and output limits |
| `POST /v1/responses` | Send Responses input and optional tools |
| `POST /v1/chat/completions` | Send chat messages |
| `POST /v1/messages` | Send Messages input |

The [workspace client](../DEVELOPER_QUICKSTART.md) starts a temporary process-local bridge. Never publish its port. The operator CLI handles key issue and revocation outside HTTP.

## HostUI and Stack

The web gateway on port 3000 serves `omega-hostui` and the handlers in `omega-stack/deploy/tools/`. For the full API, see [HostUI requests](https://github.com/calvinvette/omega-hostui/blob/56f3eff00afdcd5a7d42926dd53628f1e4897244/docs/ENDPOINTS.md) and [Stack listeners and handlers](https://github.com/calvinvette/omega-stack/blob/024c3bf94b895fec2732f608c5f77afe0c3c9868/docs/ENDPOINTS.md).

| Request | Access and result |
| --- | --- |
| `GET /health` | Gateway health. Also use the pipeline health path on port 8001 when diagnosing readiness. |
| `GET /api/identity` | Public client settings and trusted links. A standalone trial can return 404. |
| `GET /v1/workspaces/stack/solutions` | Stack bearer token. Returns permitted entries, revision and permissions. |
| `GET /api/solutions/omega-stack/pipeline.readiness` | Stack operator. Returns a readiness result. A missing or unavailable runtime can prevent execution. Check the lease and digest on 503. |
| `GET /v1/workspaces/demo/views` | Returns views visible to the subject. Use `POST` with a view definition to save a query with the required grant. |
| `GET /v1/workspaces/demo/notifications` | Returns the trial inbox. Authorized `POST` updates `enabled` or requests replay of `ev-45`. |

Registration, renewals and unloads use private machine credentials. Never send them to the browser. Port 5184 is reserved for the isolated HostUI development preview.

## Factory Access

`omega-factory/deploy/identity/server.py` handles the following routes on the private service behind port 8445. Use the Factory audience. See [Factory endpoints](https://github.com/calvinvette/omega-factory/blob/d1b52fe2b6a6c4e40ba64b641b848feb853c6831/docs/ENDPOINTS.md) for native maintenance interfaces.

| Request | Access and result |
| --- | --- |
| `GET /health` and `GET /api/config` | Readiness and public client settings respectively. |
| `GET /api/me` | Authenticated subject, username, role and permissions. |
| `GET /api/evidence` | Factory reader. Current revision, build and six sanitized checks. Allow for the five-second cache. |
| `POST /api/verify` | Operator at the registered origin. Send only `{"revision":"<40-character current commit>"}` as JSON, at most 256 bytes. HTTP 202 acknowledges queueing. Match the revision to a newer completed build before accepting evidence. |

Factory returns 400 for invalid input, 401 or 403 for authentication or grant errors, 409 for a changed revision, 429 for a rapid repeat and potentially 503 for an unavailable dependency. A verification request cannot sync Argo CD. Native tools have their own access controls.
