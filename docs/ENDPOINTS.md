# Platform endpoint directory

Use the certificate DNS name for every public connection. The parent [TLS relay](../deploy/tls/README.md) handles transport. Applications own request validation, sessions and authorization. The [port table](operations/platform.md#external-tls-and-internal-connectivity) includes non-HTTP protocols. The [role matrix](operations/platform.md#create-one-identity-and-grant-access) distinguishes project permissions.

## Identity and profile

The Identity Caddy edge routes HTTPS on port 8443 to Keycloak. Use the issuer `https://<fqdn>:8443/realms/omega`. Browser clients use the advertised endpoints with their registered redirects and PKCE. The issuer and subject identify the account. See [Identity endpoints](https://github.com/calvinvette/omega-identity/blob/037e0433a177283c3c6169b1566099c11b1c2553/docs/ENDPOINTS.md).

| Request | Access and result |
| --- | --- |
| `GET /realms/omega/.well-known/openid-configuration` | Public JSON metadata. Verify the returned issuer matches the configured origin. |
| `GET /realms/omega/account/` | Sign in to view the profile and configure authenticators. |
| `GET /realms/omega/account/account-security/linked-accounts` | Sign in and authenticate with the selected provider to add a link. A matching email is insufficient. |

On a connected installation port 8444 redirects to the registered Stack origin. Port 8445 serves Factory Access. Administration and development mail stay on loopback. Keep test provider accounts and privileged operations out of public clients.

## HostUI and Stack

The web gateway on port 3000 serves `omega-hostui` and the handlers in `omega-stack/deploy/tools/`. For the full API, see [HostUI requests](https://github.com/calvinvette/omega-hostui/blob/cfb5fbd0b3a37be9ce4d9876c457e346542532cb/docs/ENDPOINTS.md) and [Stack listeners and handlers](https://github.com/calvinvette/omega-stack/blob/9def80840ed9b15eed023ea94fd92511f1fe1cca/docs/ENDPOINTS.md).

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

`omega-factory/deploy/identity/server.py` handles the following routes on the private service behind port 8445. Use the Factory audience. See [Factory endpoints](https://github.com/calvinvette/omega-factory/blob/8371f7a2011a205e092a150cfbba66b5bc03aefe/docs/ENDPOINTS.md) for native maintenance interfaces.

| Request | Access and result |
| --- | --- |
| `GET /health` and `GET /api/config` | Readiness and public client settings respectively. |
| `GET /api/me` | Authenticated subject, username, role and permissions. |
| `GET /api/evidence` | Factory reader. Current revision, build and six sanitized checks. Allow for the five-second cache. |
| `POST /api/verify` | Operator at the registered origin. Send only `{"revision":"<40-character current commit>"}` as JSON, at most 256 bytes. HTTP 202 acknowledges queueing. Match the revision to a newer completed build before accepting evidence. |

Factory returns 400 for invalid input, 401 or 403 for authentication or grant errors, 409 for a changed revision, 429 for a rapid repeat and potentially 503 for an unavailable dependency. A verification request cannot sync Argo CD. Native tools have their own access controls.
