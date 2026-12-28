# Omega Identity

A single Keycloak realm owns human identity and role assignments in a dedicated PostgreSQL database. Its OpenID Connect issuer and immutable user UUID (`iss`, `sub`) identify a person across applications. A username, email address or provider handle may change without changing access. Each linked external identity belongs to one local user. Operators grant or remove access by UUID.

## User journeys

- Register locally with an email address, verify it and enroll a time-based code in Google Authenticator or a compatible app. Enforce the second factor on subsequent sign-ins, including broker sign-ins. Support recovery by an authenticated operator.
- Register through Google, GitHub or LinkedIn. Require proof of email ownership. An existing email alone never authorizes a merge. Link additional providers after signing in through Account security → Linked accounts. A linked login must recover the same UUID, roles and saved data.
- Sign in to the Stack solution from HostUI and open Factory in the same browser with single sign-on. Show the current identity, permissions, profile and sign-out controls. Deny unassigned accounts by default. Use separate Stack and Factory grants. Keep non-interactive runtime and deployment credentials separate from users.
- Offer meaningful read and restricted operator actions against the installed Factory tools through a server-enforced interface. Preserve native maintenance access and existing internal integrations. Document the exact boundary of SSO for each tool and avoid silently promoting a user to a shared administrator.

## Deployment and acceptance

Run in rootless Podman behind HTTPS. Publish only the intended web interfaces. Keep bootstrap credentials, client secrets, mail, keys and database storage private. The development installation uses separate test issuers for the three social services and a local mail sink. Production settings must disable test access, use verified SMTP and require real provider credentials. The [public Identity submodule](https://github.com/calvinvette/omega-identity) uses the Platform MIT license and copyright. Pin its implementation alongside its clients in the [development manifest](../../releases/compatibility.json). Require review before promoting a checkpoint.

See the [Platform operations guide](../operations/platform.md) for the project role matrix, certificate rules and container restart checks.

Exercise positive and negative paths in containers and a browser. Check mail verification, enrollment, local and broker sign-in, collision handling, linking, grants, audience isolation, expiry or revocation, sign-out, restart persistence and existing service health. Keep the Stack and Factory data services independent. Allow both projects to operate with Identity disabled.
