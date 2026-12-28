# External TLS for Omega containers

The [Podman manager](manage.py) runs one [Go relay](main.go) per selected project. Stack, Factory and the optional HostUI preview retain compatible private connections. Identity manages its own HTTPS edge. The [port catalog](../../docs/operations/platform.md#external-tls-and-internal-connectivity) lists supported clients and the [deployment guide](../../docs/DEPLOYMENT.md) covers installation order.

## Trust and exposure

- Configure a fully qualified `TLS_HOST` for each machine. Clients on LAN and VPN use the same name on that machine. The default chain is `/etc/ssl/certs/<fqdn>.crt` with the leaf first. The default matching key is `/etc/ssl/certs/<fqdn>.key`. Override with absolute `TLS_CERT_FILE` and `TLS_KEY_FILE` paths. Keep keys outside build contexts and source control. Use mode `0600` or a restricted operator group with `0640`.
- Use a trusted full chain for server authentication. Install private CA roots on all clients and the deployment host if applicable. Pass the same host and certificate settings to Identity. Never copy one host's key to its peer.
- Bind application ports on `127.0.0.1`. The native rootless relay reaches the backend through a `pasta` loopback mapping. It mounts only the two certificate files read-only, drops capabilities and has a read-only root filesystem. Keep the database and service networks private.
- Select the addresses and firewall rules before publishing. The default selects all active global-scope IPv4 addresses. Use repeated `--bind` options on `up`, `reload` and `verify` for specific interfaces. Recreate listeners when addresses change. TLS protects transport. Restrict administrative tools, brokers, MLflow and Spark to authorized networks and use each service's own access controls.

## Run or renew on Linux Podman

From the parent root, set the real host and start private services first. `build` creates `localhost/omega-platform-tls:local` from the [Containerfile](Containerfile). `--project` selects `stack`, `factory`, `hostui` or `all`. The default `all` expects Stack and Factory and skips an absent optional Vite container. For a single installation pass the project on every routing command. The default Podman connection supplies Stack port mappings. Add `--native-stack` to use native Linux Podman for Stack too.

```sh
export TLS_HOST=omega.example.org
python3 -B deploy/tls/manage.py build
python3 -B deploy/tls/manage.py preview --host "$TLS_HOST"
python3 -B deploy/tls/manage.py up --host "$TLS_HOST"
python3 -B deploy/tls/manage.py verify --host "$TLS_HOST"
```

1. `preview` preflights external trust, hostname and server use with OpenSSL. It validates the mounted pair in an isolated container, then checks temporary loopback listeners at backend port plus 20000. It removes the temporary containers on exit. Resolve a bad chain, permissions error or port collision before touching live listeners.
2. `up` and `reload` replace selected relay containers. A file replaced by an atomic rename needs a new mount. For renewal, run `preview`, then `make -C omega-identity tls-reload` when Identity is installed, then `reload` and `verify` using the original options. Check ports 8443–8445 separately. Keep the previous valid files until all checks succeed.
3. `verify` compares the served leaf with the installed certificate on every selected route while verifying trust and hostname. PostgreSQL uses SSLRequest. Spark Connect must negotiate HTTP/2. Follow with the [client checks](../../docs/TESTING_PLAN.md#transport-checks) and confirm that plaintext is rejected. A TLS handshake alone cannot prove backend health.
4. For maintenance use `python3 -B deploy/tls/manage.py stop --project stack` or the appropriate project. This leaves the private services and volumes intact. If a replacement fails, restore the last valid pair, preview again and recreate the affected edge. Recheck both client operations and internal health before reopening access.

## Private Kubernetes routes

[The renderer](kubernetes.py) consumes a JSON Service list and emits a Deployment, ClusterIP Service and ingress NetworkPolicy. It neither reads key data nor applies resources. Use an approved relay image pinned by its real registry digest and an existing [Kubernetes TLS Secret](https://kubernetes.io/docs/concepts/configuration/secret/#tls-secrets) in the selected namespace. Preflight the certificate chain, DNS name, server purpose, validity and key match before importing it through the deployment's private secret process. The pod mounts `tls.crt` and `tls.key` read-only and runs as UID 65532.

Set `NS`, `TLS_HOST`, `TLS_SECRET` and `TLS_IMAGE` in the operator shell. `TLS_IMAGE` must have the form `registry/path@sha256:<64 lowercase hex digits>`. Review the intended cluster context before running a server dry run.

```sh
set -o pipefail
kubectl get services -n "$NS" -o json |
  python3 -B deploy/tls/kubernetes.py --project stack --namespace "$NS" \
    --host "$TLS_HOST" --secret "$TLS_SECRET" --image "$TLS_IMAGE" \
    --route web:3000:3000 --route postgres:5432:5432 |
  kubectl apply --dry-run=server -f -
```

Each `--route` is `service:backend-port:tls-port`. Use supported TCP ClusterIP services in that namespace without external IPs. Listener ports must be 1024–65535 and each backend and listener must be unique. Factory examples include `gitlab:80:8929`, `jenkins:8080:8180`, `nexus:8081:8181`, `plane:80:8183` and `factory-mlflow:5000:15000`. Render `argocd-server:8080:8182` separately in its own namespace. Keep the cluster's internal Kafka listeners private. They advertise cluster addresses and cannot serve as public TLS listeners.

The policy selects clients in the same namespace with `omega-tls-client=stack` or `omega-tls-client=factory` as appropriate. Restrict who may assign labels. Check the combined policy set since [Kubernetes allows traffic granted by any applicable NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/#the-two-sorts-of-pod-isolation). Confirm CNI enforcement, DNS and backend reachability. The TCP readiness probe checks the first listener only. Before exposing a route, exercise every protocol from an allowed client and verify rejection from an unlabelled client. Keep the Service private until an operator has approved network access. Roll the Deployment after changing its certificate and verify the new leaf on all routes.
